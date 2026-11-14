"""Continuous online evaluation engine scoring production traces with RAG triad."""

from __future__ import annotations

from typing import Any

import httpx
import structlog

from creditbench.judge.protocol import JudgeClient
from creditbench.judge.triad import RAGTriadEvaluator
from creditbench.models import (
    ApplicationData,
    ExtractedData,
    HumanAgreementMetrics,
    OnlineEvalReport,
    OnlineTraceScore,
    PipelineTrace,
    Recommendation,
    RetrievedChunkData,
    StepLatencies,
)
from creditbench.online.client import LangfuseClientProtocol, ProductionTrace
from creditbench.sut.protocol import SystemUnderTest

logger = structlog.get_logger(__name__)


class OnlineEvaluator:
    """Evaluates production underwriting traces using RAG triad and human agreement."""

    def __init__(
        self,
        langfuse_client: LangfuseClientProtocol,
        judge: JudgeClient,
        sut: SystemUnderTest | None = None,
        creditsense_url: str = "http://localhost:3000",
        eval_api_key: str = "test-eval-key-12345",
        write_scores: bool = True,
    ) -> None:
        self.langfuse_client = langfuse_client
        self.judge = judge
        self.sut = sut
        self.creditsense_url = creditsense_url
        self.eval_api_key = eval_api_key
        self.write_scores = write_scores
        self.triad_evaluator = RAGTriadEvaluator(self.judge)

    async def fetch_human_agreement_metrics(self) -> HumanAgreementMetrics | None:
        """Fetch production human underwriting decisions and agreement metrics from CreditSense."""
        url = f"{self.creditsense_url.rstrip('/')}/api/eval/decisions"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.get(
                    url,
                    headers={"x-api-key": self.eval_api_key},
                )
                if res.status_code == 200:
                    data: dict[str, Any] = res.json()
                    return HumanAgreementMetrics.model_validate(data)
                logger.warning(
                    "human_agreement_fetch_non_200", status=res.status_code, body=res.text
                )
                return None
        except Exception as e:
            logger.warning("human_agreement_fetch_failed", error=str(e))
            return None

    async def evaluate_trace(self, trace: ProductionTrace) -> OnlineTraceScore:
        """Score a single production trace across Context Relevance, Groundedness, and AR."""
        retrieved_chunks = [
            RetrievedChunkData(
                id=str(c.get("id", f"chunk-{i}")),
                title=str(c.get("title", "")),
                content=str(c.get("content", "")),
                distance=float(c.get("distance", 0.0)),
            )
            for i, c in enumerate(trace.retrieved_chunks)
        ]

        rec = (
            Recommendation.APPROVE
            if trace.recommendation.upper() == "APPROVE"
            else (
                Recommendation.DECLINE
                if trace.recommendation.upper() == "DECLINE"
                else Recommendation.REVIEW
            )
        )

        pipeline_trace = PipelineTrace(
            application=ApplicationData(
                applicant_name=str(trace.metadata.get("applicantMasked", "Applicant")),
                amount_requested=int(trace.metadata.get("amountRequested", 100000)),
                tenure_months=int(trace.metadata.get("tenureMonths", 12)),
                purpose=str(trace.metadata.get("purpose", trace.query)),
            ),
            extracted=ExtractedData(),
            retrieval_query=trace.query,
            retrieved_chunks=retrieved_chunks,
            reasoning=trace.reasoning,
            recommendation=rec,
            confidence=trace.confidence,
            findings=[],
            cited_policy_ids=[],
            model_used="production",
            latencies=StepLatencies(
                extraction_ms=0,
                retrieval_ms=0,
                assessment_ms=0,
                total_ms=0,
            ),
            config_fingerprint=str(trace.metadata.get("configFingerprint", "")),
        )

        triad_res = await self.triad_evaluator.evaluate_trace(pipeline_trace, docs=[])
        cr_mean = triad_res.context_relevance.average_relevance
        ground_score = triad_res.groundedness.groundedness_score
        ar_score = triad_res.answer_relevance.relevance_score
        triad_avg = triad_res.triad_mean_score

        # Post scores back to Langfuse if writing is enabled
        if self.write_scores:
            self.langfuse_client.submit_score(
                trace_id=trace.trace_id,
                name="context_relevance",
                value=cr_mean,
                comment=f"Context relevance across {len(retrieved_chunks)} chunks",
            )
            self.langfuse_client.submit_score(
                trace_id=trace.trace_id,
                name="groundedness",
                value=ground_score,
                comment=f"Groundedness score: {ground_score:.2f}",
            )
            self.langfuse_client.submit_score(
                trace_id=trace.trace_id,
                name="answer_relevance",
                value=ar_score,
                comment=f"Answer relevance score: {ar_score:.2f}",
            )
            self.langfuse_client.submit_score(
                trace_id=trace.trace_id,
                name="rag_triad_average",
                value=triad_avg,
                comment="Reference-free RAG triad composite average",
            )

        return OnlineTraceScore(
            trace_id=trace.trace_id,
            context_relevance=round(cr_mean, 4),
            groundedness=round(ground_score, 4),
            answer_relevance=round(ar_score, 4),
            triad_average=round(triad_avg, 4),
        )

    async def run(
        self,
        sample_size: int = 20,
        threshold: float = 0.70,
        lookback_hours: int = 24,
    ) -> OnlineEvalReport:
        """Sample production traces and compute rolling quality averages."""
        logger.info(
            "starting_online_eval",
            sample_size=sample_size,
            threshold=threshold,
            lookback=lookback_hours,
        )

        traces = self.langfuse_client.fetch_recent_traces(
            lookback_hours=lookback_hours, limit=sample_size
        )
        scores: list[OnlineTraceScore] = []

        for trace in traces:
            s = await self.evaluate_trace(trace)
            scores.append(s)

        n = len(scores)
        mean_cr = sum(s.context_relevance for s in scores) / n if n > 0 else 0.0
        mean_ground = sum(s.groundedness for s in scores) / n if n > 0 else 0.0
        mean_ar = sum(s.answer_relevance for s in scores) / n if n > 0 else 0.0
        rolling_triad = sum(s.triad_average for s in scores) / n if n > 0 else 0.0

        # Pull human agreement rate
        human_metrics = await self.fetch_human_agreement_metrics()
        human_agreement_rate = human_metrics.agreement_rate if human_metrics else None

        passed = rolling_triad >= threshold
        alert_msg = ""
        if not passed:
            alert_msg = (
                f"🚨 ONLINE EVALUATION QUALITY DROP: Rolling RAG Triad average {rolling_triad:.2f} "
                f"fell below threshold {threshold:.2f} across {n} sampled traces."
            )

        return OnlineEvalReport(
            sample_size=n,
            mean_context_relevance=round(mean_cr, 4),
            mean_groundedness=round(mean_ground, 4),
            mean_answer_relevance=round(mean_ar, 4),
            rolling_triad_average=round(rolling_triad, 4),
            human_agreement_rate=human_agreement_rate,
            threshold=threshold,
            passed=passed,
            trace_scores=scores,
            alert_message=alert_msg,
        )
