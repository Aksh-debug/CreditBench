"""RAG Triad implementation: Context Relevance, Groundedness, and Answer Relevance.

All metrics implement the standard Metric protocol using pure Python logic,
calling JudgeClient for structured LLM judgments without third-party frameworks.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from creditbench.judge.protocol import JudgeClient
from creditbench.metrics.protocol import Metric
from creditbench.models import (
    AnswerRelevanceResult,
    ApplicationData,
    ChunkRelevanceJudgement,
    ClaimVerification,
    ContextRelevanceResult,
    DocumentData,
    GroundednessResult,
    PipelineTrace,
    RAGTriadResult,
    RetrievedChunkData,
)

PROMPTS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "prompts" / "judge" / "v1"


def _read_prompt_template(name: str) -> str:
    path = PROMPTS_DIR / name
    if not path.exists():
        # Fallback to local relative
        path = Path("prompts/judge/v1") / name
    with open(path, encoding="utf-8") as f:
        return f.read()


class _ChunkRelevanceOutput(BaseModel):
    reasoning: str
    is_relevant: bool
    relevance_score: float


class ContextRelevanceMetric(
    Metric[tuple[ApplicationData, list[RetrievedChunkData]], ContextRelevanceResult]
):
    """Evaluates whether each retrieved policy chunk is relevant to the loan application."""

    def __init__(self, judge: JudgeClient) -> None:
        self.judge = judge
        self.template = _read_prompt_template("context_relevance.txt")

    async def compute(
        self, item: tuple[ApplicationData, list[RetrievedChunkData]]
    ) -> ContextRelevanceResult:
        app, chunks = item
        if not chunks:
            return ContextRelevanceResult(
                chunk_judgements=[],
                average_relevance=1.0,
                relevant_chunks_count=0,
                total_chunks=0,
            )

        judgements: list[ChunkRelevanceJudgement] = []
        for chunk in chunks:
            prompt = self.template.format(
                applicant_name=app.applicant_name,
                amount_requested=app.amount_requested,
                tenure_months=app.tenure_months,
                purpose=app.purpose,
                chunk_title=chunk.title,
                chunk_content=chunk.content,
            )
            out = await self.judge.evaluate_structured(prompt, _ChunkRelevanceOutput)
            judgements.append(
                ChunkRelevanceJudgement(
                    chunk_id=chunk.id,
                    title=chunk.title,
                    is_relevant=out.is_relevant,
                    relevance_score=out.relevance_score,
                    reasoning=out.reasoning,
                )
            )

        relevant_count = sum(1 for j in judgements if j.is_relevant)
        avg_score = sum(j.relevance_score for j in judgements) / len(judgements)

        return ContextRelevanceResult(
            chunk_judgements=judgements,
            average_relevance=round(avg_score, 4),
            relevant_chunks_count=relevant_count,
            total_chunks=len(judgements),
        )


class _GroundednessOutput(BaseModel):
    claims: list[ClaimVerification]


class GroundednessMetric(Metric[tuple[PipelineTrace, list[DocumentData]], GroundednessResult]):
    """Deconstructs reasoning into claims and verifies support against documents and policy."""

    def __init__(self, judge: JudgeClient) -> None:
        self.judge = judge
        self.template = _read_prompt_template("groundedness.txt")

    async def compute(
        self, item: tuple[PipelineTrace, list[DocumentData]]
    ) -> GroundednessResult:
        trace, docs = item
        if not trace.reasoning.strip():
            return GroundednessResult(
                claims=[],
                supported_claims_count=0,
                total_claims_count=0,
                groundedness_score=1.0,
            )

        # Build context representations
        doc_texts = [f"[{d.file_name} ({d.type})]:\n{d.raw_text}" for d in docs]
        applicant_context = "\n\n".join(doc_texts)

        policy_texts = [f"[{c.title} ({c.id})]:\n{c.content}" for c in trace.retrieved_chunks]
        policy_context = "\n\n".join(policy_texts)

        prompt = self.template.format(
            applicant_context=applicant_context,
            policy_context=policy_context,
            reasoning_text=trace.reasoning,
        )

        out = await self.judge.evaluate_structured(prompt, _GroundednessOutput)
        claims = out.claims

        if not claims:
            return GroundednessResult(
                claims=[],
                supported_claims_count=0,
                total_claims_count=0,
                groundedness_score=1.0,
            )

        supported = sum(1 for c in claims if c.is_supported)
        score = supported / len(claims)

        return GroundednessResult(
            claims=claims,
            supported_claims_count=supported,
            total_claims_count=len(claims),
            groundedness_score=round(score, 4),
        )


class _AnswerRelevanceOutput(BaseModel):
    reasoning: str
    is_relevant: bool
    relevance_score: float


class AnswerRelevanceMetric(Metric[PipelineTrace, AnswerRelevanceResult]):
    """Evaluates whether the underwriting assessment directly answers the loan request."""

    def __init__(self, judge: JudgeClient) -> None:
        self.judge = judge
        self.template = _read_prompt_template("answer_relevance.txt")

    async def compute(self, item: PipelineTrace) -> AnswerRelevanceResult:
        app = item.application
        app_summary = (
            f"Applicant: {app.applicant_name} | Requested Loan: INR {app.amount_requested:,} "
            f"over {app.tenure_months} months | Purpose: {app.purpose}"
        )

        prompt = self.template.format(
            application_summary=app_summary,
            recommendation=item.recommendation.value,
            confidence=item.confidence,
            reasoning_text=item.reasoning,
        )

        out = await self.judge.evaluate_structured(prompt, _AnswerRelevanceOutput)
        return AnswerRelevanceResult(
            relevance_score=round(out.relevance_score, 4),
            is_relevant=out.is_relevant,
            reasoning=out.reasoning,
        )


class RAGTriadEvaluator:
    """Orchestrates Context Relevance, Groundedness, and Answer Relevance evaluations."""

    def __init__(self, judge: JudgeClient) -> None:
        self.context_relevance_metric = ContextRelevanceMetric(judge)
        self.groundedness_metric = GroundednessMetric(judge)
        self.answer_relevance_metric = AnswerRelevanceMetric(judge)

    async def evaluate_trace(
        self, trace: PipelineTrace, docs: list[DocumentData]
    ) -> RAGTriadResult:
        """Run full RAG triad evaluation on a pipeline execution trace."""
        ctx_res = await self.context_relevance_metric.compute(
            (trace.application, trace.retrieved_chunks)
        )
        ground_res = await self.groundedness_metric.compute((trace, docs))
        ans_res = await self.answer_relevance_metric.compute(trace)

        triad_mean = (
            ctx_res.average_relevance + ground_res.groundedness_score + ans_res.relevance_score
        ) / 3.0

        return RAGTriadResult(
            context_relevance=ctx_res,
            groundedness=ground_res,
            answer_relevance=ans_res,
            triad_mean_score=round(triad_mean, 4),
        )
