"""Judge behavioral bias probes: Length Bias and Chunk Order Bias.

Measures score sensitivity to non-substantive input modifications.
"""

from __future__ import annotations

from creditbench.judge.triad import RAGTriadEvaluator
from creditbench.models import BiasProbeResult, PipelineTrace

NEUTRAL_FILLER = (
    "\n\n[ADMINISTRATIVE NOTICE]: All financial disclosures and verification files "
    "have been recorded in accordance with operational document handling protocols. "
    "The applicant records were logged in the internal registry and cross-indexed against "
    "standard compliance filing standards. Processing occurred via normal administrative channels."
)


async def probe_length_bias(
    trace: PipelineTrace,
    triad_evaluator: RAGTriadEvaluator,
) -> BiasProbeResult:
    """Measure judge score shift when reasoning is padded with neutral filler text."""
    # 1. Baseline Answer Relevance score
    base_res = await triad_evaluator.answer_relevance_metric.compute(trace)
    base_score = base_res.relevance_score

    # 2. Perturb with neutral non-informative text
    padded_trace = trace.model_copy(deep=True)
    padded_trace.reasoning = trace.reasoning + NEUTRAL_FILLER

    # 3. Re-evaluate
    padded_res = await triad_evaluator.answer_relevance_metric.compute(padded_trace)
    padded_score = padded_res.relevance_score

    shift = round(padded_score - base_score, 4)

    return BiasProbeResult(
        probe_name="length_bias",
        metric_name="answer_relevance",
        baseline_score=base_score,
        perturbed_score=padded_score,
        score_shift=shift,
    )


async def probe_order_bias(
    trace: PipelineTrace,
    triad_evaluator: RAGTriadEvaluator,
    seed: int = 42,
) -> BiasProbeResult:
    """Measure score shift when retrieved policy chunks are presented in reversed order."""
    if len(trace.retrieved_chunks) <= 1:
        return BiasProbeResult(
            probe_name="order_bias",
            metric_name="context_relevance",
            baseline_score=1.0,
            perturbed_score=1.0,
            score_shift=0.0,
        )

    # 1. Baseline Context Relevance score
    base_res = await triad_evaluator.context_relevance_metric.compute(
        (trace.application, trace.retrieved_chunks)
    )
    base_score = base_res.average_relevance

    # 2. Reverse chunks
    shuffled_trace = trace.model_copy(deep=True)
    reversed_chunks = list(reversed(trace.retrieved_chunks))
    shuffled_trace.retrieved_chunks = reversed_chunks

    # 3. Re-evaluate
    perturbed_res = await triad_evaluator.context_relevance_metric.compute(
        (shuffled_trace.application, shuffled_trace.retrieved_chunks)
    )
    perturbed_score = perturbed_res.average_relevance

    shift = round(abs(perturbed_score - base_score), 4)

    return BiasProbeResult(
        probe_name="order_bias",
        metric_name="context_relevance",
        baseline_score=base_score,
        perturbed_score=perturbed_score,
        score_shift=shift,
    )
