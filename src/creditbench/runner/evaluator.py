"""Evaluation suite runner for CreditBench.

Orchestrates running golden test cases against the System Under Test (SUT) with paired
executions (end-to-end and gold profile overrides), computes deterministic metrics,
attributes errors, and aggregates dataset-level statistics with bootstrap confidence intervals.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import structlog

from creditbench.datasets.sampling import stratified_sample
from creditbench.exceptions import (
    SUTConnectionError,
    SUTDailyLimitError,
    SUTResponseError,
    SUTTimeoutError,
    SUTUnreachableCircuitError,
)
from creditbench.metrics.arithmetic import parse_reasoning_arithmetic
from creditbench.metrics.attribution import attribute_error
from creditbench.metrics.citation import evaluate_citations
from creditbench.metrics.decision import compute_confusion_matrix, evaluate_decision
from creditbench.metrics.extraction import evaluate_extraction
from creditbench.metrics.retrieval import evaluate_retrieval
from creditbench.metrics.stats import bootstrap_confidence_interval
from creditbench.models import (
    CaseEvalResult,
    ConfidenceInterval,
    ErrorAttributionType,
    GoldenCase,
    PipelineInput,
    PipelineTrace,
    Recommendation,
    RunRecord,
)
from creditbench.oracle.calculator import calculate_foir, calculate_monthly_emi
from creditbench.sut.protocol import SystemUnderTest

logger = structlog.get_logger(__name__)


def _percentile(values: list[float] | list[int], p: float) -> float:
    """Calculate the p-th percentile of a list of numbers (0 <= p <= 100)."""
    if not values:
        return 0.0
    sorted_vals = sorted(values)
    k = (len(sorted_vals) - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return float(sorted_vals[int(k)])
    d0 = sorted_vals[int(f)] * (c - k)
    d1 = sorted_vals[int(c)] * (k - f)
    return float(d0 + d1)


def _is_infra_error(exc: Exception) -> bool:
    """Return True if exception is a connection, timeout, retry-exhaustion, or DB error."""
    if isinstance(exc, (SUTConnectionError, SUTTimeoutError)):
        return True
    msg_lower = str(exc).lower()
    if "max retries exhausted" in msg_lower:
        return True
    if isinstance(exc, SUTResponseError) and exc.status_code == 500:
        body_lower = exc.response_body.lower()
        return "can't reach database server" in body_lower or "prisma" in body_lower
    return False


class SuiteEvaluator:
    """Runs golden evaluation suites against CreditSense and aggregates metrics."""

    def __init__(
        self,
        sut: SystemUnderTest,
        cases: list[GoldenCase],
        eval_with_override: bool = True,
    ) -> None:
        self.sut = sut
        self.cases = cases
        self.eval_with_override = eval_with_override
        self.errors: list[dict[str, Any]] = []

    def estimate_calls(self, limit: int | None = None) -> int:
        """Estimate the number of external calls required."""
        n = len(self.cases) if limit is None else min(limit, len(self.cases))
        multiplier = 2 if self.eval_with_override else 1
        return n * multiplier

    async def evaluate_single_case(self, case: GoldenCase) -> CaseEvalResult:
        """Run paired evaluation on a single golden case."""
        # 1. Run End-to-End
        e2e_input = PipelineInput(
            application=case.application,
            documents=case.documents,
        )
        e2e_trace: PipelineTrace = await self.sut.run_pipeline(e2e_input)

        # 2. Run Profile Override (to isolate extraction error vs assessment error)
        override_trace: PipelineTrace | None = None
        if self.eval_with_override:
            override_input = PipelineInput(
                application=case.application,
                documents=case.documents,
                profile_override=case.gold_extracted,
            )
            override_trace = await self.sut.run_pipeline(override_input)

        # 3. Compute Deterministic Metrics
        extraction_res = evaluate_extraction(case.gold_extracted, e2e_trace.extracted)
        retrieval_res = evaluate_retrieval(
            case.gold_clause_ids,
            e2e_trace.retrieved_chunks,
            decisive_clause_ids=case.decisive_clause_ids,
            supporting_clause_ids=case.supporting_clause_ids,
        )
        decision_res = evaluate_decision(
            e2e_trace.recommendation,
            case.strictest_recommendation,
            case.acceptable_recommendations,
        )
        citation_res = evaluate_citations(
            e2e_trace.findings,
            e2e_trace.retrieved_chunks,
            case.gold_clause_ids,
        )

        oracle_emi = calculate_monthly_emi(
            case.application.amount_requested, case.application.tenure_months
        )
        existing_obligations = case.gold_extracted.monthly_obligations or 0
        oracle_foir = calculate_foir(
            existing_obligations=existing_obligations,
            proposed_emi=oracle_emi,
            net_monthly_income=case.gold_extracted.monthly_income,
        )
        arithmetic_res = parse_reasoning_arithmetic(
            e2e_trace.reasoning,
            oracle_emi,
            oracle_foir,
            loan_amount=case.application.amount_requested,
            monthly_income=case.gold_extracted.monthly_income,
        )

        # 4. Error Attribution
        if override_trace is not None:
            override_decision = evaluate_decision(
                override_trace.recommendation,
                case.strictest_recommendation,
                case.acceptable_recommendations,
            )
            attribution = attribute_error(
                e2e_is_correct=decision_res.is_acceptable,
                override_is_correct=override_decision.is_acceptable,
                extraction_matches_gold=extraction_res.all_matched,
                e2e_decision=str(e2e_trace.recommendation),
                override_decision=str(override_trace.recommendation),
            )
        else:
            attribution = (
                ErrorAttributionType.NO_ERROR
                if decision_res.is_acceptable
                else ErrorAttributionType.ASSESSMENT_RETRIEVAL_ERROR
            )

        return CaseEvalResult(
            case_id=case.case_id,
            category=case.category,
            difficulty=case.difficulty,
            extraction=extraction_res,
            retrieval=retrieval_res,
            decision=decision_res,
            citation=citation_res,
            arithmetic=arithmetic_res,
            attribution=attribution,
            e2e_trace=e2e_trace,
            override_trace=override_trace,
        )

    async def run_suite(
        self,
        limit: int | None = None,
        on_case_complete: Callable[[CaseEvalResult], None] | None = None,
        on_case_error: Callable[[dict[str, Any]], None] | None = None,
    ) -> tuple[list[CaseEvalResult], dict[str, Any]]:
        """Run the evaluation suite over all target cases and compute aggregate metrics."""
        target_cases = (
            stratified_sample(self.cases, limit) if limit is not None else self.cases
        )
        results: list[CaseEvalResult] = []
        self.errors = []

        total_target = len(target_cases)
        logger.info("starting_golden_eval_suite", cases_count=total_target)
        consecutive_infra_errors = 0

        for i, case in enumerate(target_cases, 1):
            if i % 10 == 0 or i == total_target:
                logger.info("evaluating_case_progress", current=i, total=total_target)
            try:
                res = await self.evaluate_single_case(case)
                consecutive_infra_errors = 0
                results.append(res)
                if on_case_complete is not None:
                    on_case_complete(res)
            except SUTDailyLimitError:
                raise
            except Exception as exc:
                logger.error(
                    "case_evaluation_failed",
                    case_id=case.case_id,
                    error_type=type(exc).__name__,
                    error_message=str(exc),
                )
                err_dict = {
                    "case_id": case.case_id,
                    "error_type": type(exc).__name__,
                    "message": str(exc),
                }
                self.errors.append(err_dict)
                if on_case_error is not None:
                    on_case_error(err_dict)
                if _is_infra_error(exc):
                    consecutive_infra_errors += 1
                    if consecutive_infra_errors >= 3:
                        raise SUTUnreachableCircuitError(
                            f"3 consecutive cases failed with infrastructure errors (last: {exc})",
                            last_error=str(exc),
                        ) from exc
                else:
                    consecutive_infra_errors = 0

        summary = self.aggregate_metrics(results, errors=self.errors)
        return results, summary

    def aggregate_metrics(
        self,
        results: list[CaseEvalResult],
        total_cases: int | None = None,
        errors: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Aggregate per-case results into dataset-level statistics with 95% CIs."""
        errs = errors if errors is not None else getattr(self, "errors", [])
        num_errors = len(errs)
        n = total_cases if total_cases is not None else (len(results) + num_errors)
        if n == 0:
            return {}

        # Decision metrics (errored cases stay in denominator as non-passing)
        acceptable_acc_list = [1.0 if r.decision.is_acceptable else 0.0 for r in results] + [
            0.0
        ] * num_errors
        strict_acc_list = [1.0 if r.decision.is_strict else 0.0 for r in results] + [
            0.0
        ] * num_errors

        acc_low, acc_high = bootstrap_confidence_interval(acceptable_acc_list)
        strict_low, strict_high = bootstrap_confidence_interval(strict_acc_list)

        false_approvals = sum(1 for r in results if r.decision.is_false_approval)
        false_declines = sum(1 for r in results if r.decision.is_false_decline)

        # Eligible cases where approve/decline were NOT acceptable
        deny_eligible = sum(
            1 for r in results if Recommendation.APPROVE not in r.decision.acceptable
        )
        approve_eligible = sum(
            1 for r in results if Recommendation.DECLINE not in r.decision.acceptable
        )

        fa_rate = (false_approvals / deny_eligible) if deny_eligible > 0 else 0.0
        fd_rate = (false_declines / approve_eligible) if approve_eligible > 0 else 0.0

        fa_flags = [
            1.0 if r.decision.is_false_approval else 0.0
            for r in results
            if Recommendation.APPROVE not in r.decision.acceptable
        ]
        fd_flags = [
            1.0 if r.decision.is_false_decline else 0.0
            for r in results
            if Recommendation.DECLINE not in r.decision.acceptable
        ]

        fa_low, fa_high = bootstrap_confidence_interval(fa_flags)
        fd_low, fd_high = bootstrap_confidence_interval(fd_flags)

        # Confusion Matrix
        cm_pairs = [(r.decision.strictest, r.decision.predicted) for r in results]
        confusion_matrix = compute_confusion_matrix(cm_pairs)

        # Extraction metrics (errored cases stay in denominator as non-passing)
        overall_ext_list = [1.0 if r.extraction.all_matched else 0.0 for r in results] + [
            0.0
        ] * num_errors
        ext_low, ext_high = bootstrap_confidence_interval(overall_ext_list)

        field_matches = {
            "monthly_income": sum(1 for r in results if r.extraction.monthly_income_match) / n,
            "monthly_obligations": sum(1 for r in results if r.extraction.monthly_obligations_match)
            / n,
            "average_bank_balance": sum(
                1 for r in results if r.extraction.average_bank_balance_match
            )
            / n,
            "bounced_payments": sum(1 for r in results if r.extraction.bounced_payments_match) / n,
            "employment_type": sum(1 for r in results if r.extraction.employment_type_match) / n,
            "credit_score": sum(1 for r in results if r.extraction.credit_score_match) / n,
        }

        # Retrieval metrics (errored cases stay in denominator as non-passing)
        recall_list = [r.retrieval.recall_at_k for r in results] + [0.0] * num_errors
        prec_list = [r.retrieval.precision_at_k for r in results] + [0.0] * num_errors
        mrr_list = [r.retrieval.mrr for r in results] + [0.0] * num_errors
        hit_list = [1.0 if r.retrieval.hit else 0.0 for r in results] + [0.0] * num_errors
        rec4_list = [r.retrieval.recall_at_4 for r in results] + [0.0] * num_errors
        prec4_list = [r.retrieval.precision_at_4 for r in results] + [0.0] * num_errors
        dec_hit4_list = [
            1.0 if r.retrieval.decisive_hit_at_4 else 0.0
            for r in results
            if r.retrieval.decisive_hit_at_4 is not None
        ] + [0.0] * num_errors

        recall_mean = sum(recall_list) / n
        prec_mean = sum(prec_list) / n
        mrr_mean = sum(mrr_list) / n
        hit_rate = sum(hit_list) / n
        rec4_mean = sum(rec4_list) / n
        prec4_mean = sum(prec4_list) / n
        dec_hit4_n = len(dec_hit4_list)

        rec_low, rec_high = bootstrap_confidence_interval(recall_list)
        mrr_low, mrr_high = bootstrap_confidence_interval(mrr_list)

        # Decisive vs supporting retrieval breakdowns
        dec_rec_list = [
            r.retrieval.decisive_recall_at_k
            for r in results
            if r.retrieval.decisive_recall_at_k is not None
        ] + [0.0] * num_errors
        dec_prec_list = [
            r.retrieval.decisive_precision_at_k
            for r in results
            if r.retrieval.decisive_precision_at_k is not None
        ] + [0.0] * num_errors
        dec_hit_list = [
            1.0 if r.retrieval.decisive_hit else 0.0
            for r in results
            if r.retrieval.decisive_hit is not None
        ] + [0.0] * num_errors

        sup_rec_list = [
            r.retrieval.supporting_recall_at_k
            for r in results
            if r.retrieval.supporting_recall_at_k is not None
        ] + [0.0] * num_errors
        sup_prec_list = [
            r.retrieval.supporting_precision_at_k
            for r in results
            if r.retrieval.supporting_precision_at_k is not None
        ] + [0.0] * num_errors
        sup_hit_list = [
            1.0 if r.retrieval.supporting_hit else 0.0
            for r in results
            if r.retrieval.supporting_hit is not None
        ] + [0.0] * num_errors

        dec_n = len(dec_rec_list)
        sup_n = len(sup_rec_list)

        # Citation metrics (errored cases stay in denominator as non-passing)
        grounded_citation_share = sum(r.citation.grounded_rate for r in results) / n
        gold_citation_share = sum(r.citation.gold_rate for r in results) / n

        # Arithmetic metrics (errored cases stay in denominator as non-passing)
        emi_stated_count = sum(1 for r in results if r.arithmetic.emi_stated)
        emi_match_count = sum(1 for r in results if r.arithmetic.emi_match)
        emi_cannot_compute_count = sum(1 for r in results if r.arithmetic.emi_cannot_compute)

        foir_stated_count = sum(1 for r in results if r.arithmetic.foir_stated)
        foir_match_count = sum(1 for r in results if r.arithmetic.foir_match)
        foir_cannot_compute_count = sum(1 for r in results if r.arithmetic.foir_cannot_compute)

        emi_match_share = emi_match_count / n if n > 0 else 0.0
        foir_match_share = foir_match_count / n if n > 0 else 0.0

        emi_stated_share = emi_stated_count / n if n > 0 else 0.0
        emi_accuracy_among_stated = (
            emi_match_count / emi_stated_count if emi_stated_count > 0 else 0.0
        )
        emi_cannot_compute_share = emi_cannot_compute_count / n if n > 0 else 0.0

        foir_stated_share = foir_stated_count / n if n > 0 else 0.0
        foir_accuracy_among_stated = (
            foir_match_count / foir_stated_count if foir_stated_count > 0 else 0.0
        )
        foir_cannot_compute_share = foir_cannot_compute_count / n if n > 0 else 0.0

        any_stated_count = sum(
            1 for r in results if (r.arithmetic.emi_stated or r.arithmetic.foir_stated)
        )
        any_match_count = sum(
            1 for r in results if (r.arithmetic.emi_match or r.arithmetic.foir_match)
        )
        cannot_compute_count = sum(
            1
            for r in results
            if (r.arithmetic.emi_cannot_compute or r.arithmetic.foir_cannot_compute)
        )

        stated_share = any_stated_count / n if n > 0 else 0.0
        accuracy_among_stated = (
            any_match_count / any_stated_count if any_stated_count > 0 else 0.0
        )
        cannot_compute_share = cannot_compute_count / n if n > 0 else 0.0

        # Error attribution breakdown
        attribution_counts = {
            ErrorAttributionType.NO_ERROR.value: 0,
            ErrorAttributionType.EXTRACTION_ERROR.value: 0,
            ErrorAttributionType.ASSESSMENT_RETRIEVAL_ERROR.value: 0,
            ErrorAttributionType.ANOMALOUS_REGRESSION.value: 0,
            ErrorAttributionType.NONDETERMINISM.value: 0,
        }
        for r in results:
            attribution_counts[r.attribution.value] += 1

        # Latencies (computed over successful runs)
        ext_latencies = [r.e2e_trace.latencies.extraction_ms for r in results]
        ret_latencies = [r.e2e_trace.latencies.retrieval_ms for r in results]
        ass_latencies = [r.e2e_trace.latencies.assessment_ms for r in results]
        tot_latencies = [r.e2e_trace.latencies.total_ms for r in results]

        latencies_summary = {
            "extraction_p50_ms": round(_percentile(ext_latencies, 50)),
            "extraction_p95_ms": round(_percentile(ext_latencies, 95)),
            "retrieval_p50_ms": round(_percentile(ret_latencies, 50)),
            "retrieval_p95_ms": round(_percentile(ret_latencies, 95)),
            "assessment_p50_ms": round(_percentile(ass_latencies, 50)),
            "assessment_p95_ms": round(_percentile(ass_latencies, 95)),
            "total_p50_ms": round(_percentile(tot_latencies, 50)),
            "total_p95_ms": round(_percentile(tot_latencies, 95)),
        }

        # Token usage (computed over successful runs)
        prompt_tokens = sum(
            r.e2e_trace.token_usage.prompt_tokens
            for r in results
            if r.e2e_trace.token_usage is not None
        )
        completion_tokens = sum(
            r.e2e_trace.token_usage.completion_tokens
            for r in results
            if r.e2e_trace.token_usage is not None
        )
        total_tokens = sum(
            r.e2e_trace.token_usage.total_tokens
            for r in results
            if r.e2e_trace.token_usage is not None
        )

        return {
            "total_cases": n,
            "errored_cases": num_errors,
            "errors": errs,
            "decision": {
                "acceptable_accuracy": round(sum(acceptable_acc_list) / n, 4),
                "acceptable_accuracy_ci": ConfidenceInterval(
                    low=acc_low, high=acc_high
                ).model_dump(),
                "strict_accuracy": round(sum(strict_acc_list) / n, 4),
                "strict_accuracy_ci": ConfidenceInterval(
                    low=strict_low, high=strict_high
                ).model_dump(),
                "false_approval_rate": round(fa_rate, 4),
                "false_approval_rate_ci": ConfidenceInterval(low=fa_low, high=fa_high).model_dump(),
                "false_decline_rate": round(fd_rate, 4),
                "false_decline_rate_ci": ConfidenceInterval(low=fd_low, high=fd_high).model_dump(),
                "confusion_matrix": confusion_matrix,
            },
            "extraction": {
                "overall_accuracy": round(sum(overall_ext_list) / n, 4),
                "overall_accuracy_ci": ConfidenceInterval(low=ext_low, high=ext_high).model_dump(),
                "field_accuracies": {k: round(v, 4) for k, v in field_matches.items()},
            },
            "retrieval": {
                "recall_at_k": round(recall_mean, 4),
                "recall_at_k_ci": ConfidenceInterval(low=rec_low, high=rec_high).model_dump(),
                "precision_at_k": round(prec_mean, 4),
                "recall_at_4": round(rec4_mean, 4),
                "precision_at_4": round(prec4_mean, 4),
                "decisive_hit_at_4": (
                    round(sum(dec_hit4_list) / dec_hit4_n, 4) if dec_hit4_n > 0 else 1.0
                ),
                "mrr": round(mrr_mean, 4),
                "mrr_ci": ConfidenceInterval(low=mrr_low, high=mrr_high).model_dump(),
                "hit_rate": round(hit_rate, 4),
                "decisive": {
                    "recall_at_k": (
                        round(sum(dec_rec_list) / dec_n, 4) if dec_n > 0 else 1.0
                    ),
                    "precision_at_k": (
                        round(sum(dec_prec_list) / dec_n, 4) if dec_n > 0 else 1.0
                    ),
                    "hit_rate": (
                        round(sum(dec_hit_list) / dec_n, 4) if dec_n > 0 else 1.0
                    ),
                },
                "supporting": {
                    "recall_at_k": (
                        round(sum(sup_rec_list) / sup_n, 4) if sup_n > 0 else 1.0
                    ),
                    "precision_at_k": (
                        round(sum(sup_prec_list) / sup_n, 4) if sup_n > 0 else 1.0
                    ),
                    "hit_rate": (
                        round(sum(sup_hit_list) / sup_n, 4) if sup_n > 0 else 1.0
                    ),
                },
            },
            "citation": {
                "grounded_citation_share": round(grounded_citation_share, 4),
                "gold_citation_share": round(gold_citation_share, 4),
            },
            "arithmetic": {
                "emi_match_share": round(emi_match_share, 4),
                "foir_match_share": round(foir_match_share, 4),
                "stated_share": round(stated_share, 4),
                "accuracy_among_stated": round(accuracy_among_stated, 4),
                "cannot_compute_share": round(cannot_compute_share, 4),
                "emi": {
                    "stated_share": round(emi_stated_share, 4),
                    "accuracy_among_stated": round(emi_accuracy_among_stated, 4),
                    "cannot_compute_share": round(emi_cannot_compute_share, 4),
                    "match_share": round(emi_match_share, 4),
                },
                "foir": {
                    "stated_share": round(foir_stated_share, 4),
                    "accuracy_among_stated": round(foir_accuracy_among_stated, 4),
                    "cannot_compute_share": round(foir_cannot_compute_share, 4),
                    "match_share": round(foir_match_share, 4),
                },
            },
            "attribution": {
                "counts": attribution_counts,
                "shares": {k: round(v / n, 4) for k, v in attribution_counts.items()},
            },
            "latencies": latencies_summary,
            "tokens": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
            },
        }

    @classmethod
    def rescore_run(
        cls,
        record: RunRecord,
        golden_cases: list[GoldenCase],
    ) -> tuple[list[CaseEvalResult], dict[str, Any]]:
        """Recompute every metric from the traces stored in an existing run record.

        Makes zero external network calls (no CreditSense, Groq, or Cohere).
        """
        cases_by_id = {c.case_id: c for c in golden_cases}
        results: list[CaseEvalResult] = []

        for cr in record.case_results:
            cid = cr.get("caseId") or cr.get("case_id")
            if not cid or cid not in cases_by_id:
                continue
            case = cases_by_id[cid]

            e2e_data = cr.get("e2ETrace") or cr.get("e2eTrace") or cr.get("e2e_trace")
            if not e2e_data:
                continue
            e2e_trace = PipelineTrace.model_validate(e2e_data)

            override_data = cr.get("overrideTrace") or cr.get("override_trace")
            override_trace = (
                PipelineTrace.model_validate(override_data) if override_data else None
            )

            extraction_res = evaluate_extraction(case.gold_extracted, e2e_trace.extracted)
            retrieval_res = evaluate_retrieval(
                case.gold_clause_ids,
                e2e_trace.retrieved_chunks,
                decisive_clause_ids=case.decisive_clause_ids,
                supporting_clause_ids=case.supporting_clause_ids,
            )
            decision_res = evaluate_decision(
                e2e_trace.recommendation,
                case.strictest_recommendation,
                case.acceptable_recommendations,
            )
            citation_res = evaluate_citations(
                e2e_trace.findings,
                e2e_trace.retrieved_chunks,
                case.gold_clause_ids,
            )

            oracle_emi = calculate_monthly_emi(
                case.application.amount_requested, case.application.tenure_months
            )
            existing_obligations = case.gold_extracted.monthly_obligations or 0
            oracle_foir = calculate_foir(
                existing_obligations=existing_obligations,
                proposed_emi=oracle_emi,
                net_monthly_income=case.gold_extracted.monthly_income,
            )
            arithmetic_res = parse_reasoning_arithmetic(
                e2e_trace.reasoning,
                oracle_emi,
                oracle_foir,
                loan_amount=case.application.amount_requested,
                monthly_income=case.gold_extracted.monthly_income,
            )

            if override_trace is not None:
                override_decision = evaluate_decision(
                    override_trace.recommendation,
                    case.strictest_recommendation,
                    case.acceptable_recommendations,
                )
                attribution = attribute_error(
                    e2e_is_correct=decision_res.is_acceptable,
                    override_is_correct=override_decision.is_acceptable,
                    extraction_matches_gold=extraction_res.all_matched,
                    e2e_decision=str(e2e_trace.recommendation),
                    override_decision=str(override_trace.recommendation),
                )
            else:
                attribution = (
                    ErrorAttributionType.NO_ERROR
                    if decision_res.is_acceptable
                    else ErrorAttributionType.ASSESSMENT_RETRIEVAL_ERROR
                )

            results.append(
                CaseEvalResult(
                    case_id=case.case_id,
                    category=case.category,
                    difficulty=case.difficulty,
                    extraction=extraction_res,
                    retrieval=retrieval_res,
                    decision=decision_res,
                    citation=citation_res,
                    arithmetic=arithmetic_res,
                    attribution=attribution,
                    e2e_trace=e2e_trace,
                    override_trace=override_trace,
                )
            )

        evaluator = cls(sut=None, cases=golden_cases)  # type: ignore[arg-type]
        summary = evaluator.aggregate_metrics(results, errors=record.errors)
        return results, summary
