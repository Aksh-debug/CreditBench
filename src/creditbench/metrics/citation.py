"""Citation fidelity and relevance metrics.

Measures whether findings cite genuine retrieved context chunks (hallucination check)
and whether cited policies match gold applicable policy clauses.
"""

from __future__ import annotations

from creditbench.models import CitationEvalResult, FindingData, RetrievedChunkData


def evaluate_citations(
    findings: list[FindingData],
    retrieved_chunks: list[RetrievedChunkData],
    gold_clause_ids: list[str],
) -> CitationEvalResult:
    """Evaluate citation grounding and gold-clause alignment of assessment findings.

    Args:
        findings: List of FindingData items emitted in the assessment step.
        retrieved_chunks: The chunks actually retrieved during the RAG phase.
        gold_clause_ids: Applicable gold clause IDs per the oracle.

    Returns:
        Structured CitationEvalResult.
    """
    total = len(findings)
    if total == 0:
        return CitationEvalResult(
            total_findings=0,
            grounded_count=0,
            gold_count=0,
            grounded_rate=1.0,
            gold_rate=1.0,
        )

    # Build reference sets
    retrieved_refs = set()
    for chunk in retrieved_chunks:
        retrieved_refs.add(chunk.id.strip().upper())
        if chunk.title:
            retrieved_refs.add(chunk.title.strip().upper())

    gold_refs = {gid.strip().upper() for gid in gold_clause_ids if gid.strip()}

    grounded_count = 0
    gold_count = 0

    for f in findings:
        ref = (f.policy_ref or "").strip().upper()
        if not ref:
            continue

        # Check if ref matches any retrieved chunk id or title
        matching_chunks = [
            c
            for c in retrieved_chunks
            if ref in c.id.strip().upper()
            or c.id.strip().upper() in ref
            or (c.title and (ref in c.title.strip().upper() or c.title.strip().upper() in ref))
        ]
        is_grounded = len(matching_chunks) > 0
        if is_grounded:
            grounded_count += 1

        # Check if ref matches gold clause directly or via the retrieved chunk it references
        direct_gold = any(ref in g or g in ref for g in gold_refs)
        chunk_gold = any(c.id.strip().upper() in gold_refs for c in matching_chunks)
        if direct_gold or chunk_gold:
            gold_count += 1

    return CitationEvalResult(
        total_findings=total,
        grounded_count=grounded_count,
        gold_count=gold_count,
        grounded_rate=round(grounded_count / total, 4),
        gold_rate=round(gold_count / total, 4),
    )
