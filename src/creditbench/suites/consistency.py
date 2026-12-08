"""Consistency behavioural testing suite (Noise Floor).

Evaluates LLM output stability by executing identical cases repeatedly across N trials.
Computes decision flip rates and extracted field variance to establish the empirical noise floor.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable
from typing import Any

import structlog

from creditbench.datasets.sampling import stratified_sample
from creditbench.exceptions import SUTDailyLimitError, SUTUnreachableCircuitError
from creditbench.models import (
    ConsistencyCaseResult,
    ConsistencySuiteResult,
    GoldenCase,
    PipelineInput,
    PipelineTrace,
    Recommendation,
)
from creditbench.runner.evaluator import _is_infra_error
from creditbench.sut.protocol import SystemUnderTest

logger = structlog.get_logger(__name__)


def _std_dev(values: list[float] | list[int]) -> float:
    """Compute sample standard deviation."""
    n = len(values)
    if n <= 1:
        return 0.0
    mean_val = sum(values) / n
    variance = sum((x - mean_val) ** 2 for x in values) / (n - 1)
    return round(math.sqrt(variance), 4)


class ConsistencySuiteRunner:
    """Runs repeated execution trials to establish the consistency noise floor."""

    def __init__(
        self,
        sut: SystemUnderTest,
        cases: list[GoldenCase],
        trials: int = 5,
    ) -> None:
        self.sut = sut
        self.cases = cases
        self.trials = trials
        self.collected_traces: list[PipelineTrace] = []
        self.errors: list[dict[str, Any]] = []

    async def evaluate_case_with_traces(
        self, case: GoldenCase
    ) -> tuple[ConsistencyCaseResult, list[PipelineTrace]]:
        """Run a single case across N trials and return (result, traces)."""
        input_data = PipelineInput(
            application=case.application,
            documents=case.documents,
        )

        recs: list[Recommendation] = []
        confs: list[int] = []
        incomes: list[int] = []
        traces: list[PipelineTrace] = []

        for _ in range(self.trials):
            trace: PipelineTrace = await self.sut.run_pipeline(input_data, use_cache=False)
            traces.append(trace)
            recs.append(trace.recommendation)
            confs.append(trace.confidence)
            incomes.append(trace.extracted.monthly_income or 0)

        counts = Counter(recs)
        modal_rec, _ = counts.most_common(1)[0]
        is_consistent = len(counts) == 1

        conf_std = _std_dev(confs)
        income_std = _std_dev(incomes)

        res = ConsistencyCaseResult(
            case_id=case.case_id,
            recommendations=recs,
            is_consistent=is_consistent,
            modal_recommendation=modal_rec,
            confidence_std=conf_std,
            extracted_income_std=income_std,
        )
        return res, traces

    async def evaluate_case(self, case: GoldenCase) -> ConsistencyCaseResult:
        """Run a single case across N trials under identical inputs."""
        res, _ = await self.evaluate_case_with_traces(case)
        return res

    async def run(
        self,
        limit: int | None = 50,
        completed_units: dict[str, tuple[dict[str, Any], list[PipelineTrace]]] | None = None,
        on_unit_complete: Callable[[str, dict[str, Any], list[PipelineTrace]], None] | None = None,
        on_unit_error: Callable[[dict[str, Any]], None] | None = None,
    ) -> ConsistencySuiteResult:
        """Execute the consistency suite over a subset of golden cases."""
        target_cases = (
            stratified_sample(self.cases, limit) if limit is not None else list(self.cases)
        )
        total = len(target_cases)
        logger.info("running_consistency_suite", cases=total, trials=self.trials)

        self.collected_traces = []
        self.errors = []
        case_results: list[ConsistencyCaseResult] = []
        consecutive_infra = 0

        for i, c in enumerate(target_cases, 1):
            if completed_units and c.case_id in completed_units:
                data, prev_traces = completed_units[c.case_id]
                case_results.append(ConsistencyCaseResult.model_validate(data))
                self.collected_traces.extend(prev_traces)
                continue

            if i % 10 == 0 or i == total:
                logger.info("consistency_progress", current=i, total=total)
            try:
                res, unit_traces = await self.evaluate_case_with_traces(c)
                consecutive_infra = 0
                case_results.append(res)
                self.collected_traces.extend(unit_traces)
                if on_unit_complete is not None:
                    on_unit_complete(c.case_id, res.model_dump(mode="json"), unit_traces)
            except SUTDailyLimitError:
                raise
            except Exception as exc:
                err_dict = {
                    "case_id": c.case_id,
                    "error_type": type(exc).__name__,
                    "message": str(exc),
                }
                self.errors.append(err_dict)
                if on_unit_error is not None:
                    on_unit_error(err_dict)
                if _is_infra_error(exc):
                    consecutive_infra += 1
                    if consecutive_infra >= 3:
                        raise SUTUnreachableCircuitError(
                            f"3 consecutive consistency cases failed (last: {exc})",
                            last_error=str(exc),
                        ) from exc
                else:
                    consecutive_infra = 0

        evaluated_n = max(1, len(case_results))
        consistent_count = sum(1 for r in case_results if r.is_consistent)
        flip_rate = round(1.0 - (consistent_count / evaluated_n), 4)

        total_pairs = 0
        disagree_pairs = 0
        for r in case_results:
            recs = r.recommendations
            k = len(recs)
            for idx_a in range(k):
                for idx_b in range(idx_a + 1, k):
                    total_pairs += 1
                    if recs[idx_a] != recs[idx_b]:
                        disagree_pairs += 1
        pairwise_flip_rate = round(disagree_pairs / total_pairs, 4) if total_pairs > 0 else 0.0

        avg_conf_std = round(sum(r.confidence_std for r in case_results) / evaluated_n, 4)
        avg_income_std = round(sum(r.extracted_income_std for r in case_results) / evaluated_n, 4)

        field_variances = {
            "monthly_income_std": avg_income_std,
        }

        return ConsistencySuiteResult(
            total_cases=len(case_results),
            flip_rate=flip_rate,
            pairwise_flip_rate=pairwise_flip_rate,
            total_pairs=total_pairs,
            consistent_cases_count=consistent_count,
            field_variances=field_variances,
            average_confidence_std=avg_conf_std,
            trials=self.trials,
            total_trials=len(case_results) * self.trials,
        )
