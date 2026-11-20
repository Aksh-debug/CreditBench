"""Citation fidelity and relevance metrics.

Measures whether findings cite genuine retrieved context chunks (hallucination check)
and whether cited policies match gold applicable policy clauses.
"""

from __future__ import annotations

from creditbench.models import CitationEvalResult, FindingData, RetrievedChunkData
from creditbench.policy import map_chunk_to_clause_id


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

    # Build reference sets with canonical clause IDs
    retrieved_refs = set()
    retrieved_clause_ids: set[str] = set()
    for chunk in retrieved_chunks:
        retrieved_refs.add(chunk.id.strip().upper())
        if chunk.title:
            retrieved_refs.add(chunk.title.strip().upper())
        cid = map_chunk_to_clause_id(chunk)
        if cid:
            retrieved_clause_ids.add(cid.upper())

    gold_refs = {gid.strip().upper() for gid in gold_clause_ids if gid.strip()}

    grounded_count = 0
    gold_count = 0

    for f in findings:
        raw_ref = (f.policy_ref or "").strip().upper()
        if not raw_ref:
            continue

        ref_cid = map_chunk_to_clause_id(raw_ref) or raw_ref

        # Check if ref matches any retrieved chunk id, title, or mapped clause ID
        is_grounded = (
            ref_cid in retrieved_clause_ids
            or any(
                raw_ref in c.id.strip().upper()
                or c.id.strip().upper() in raw_ref
                or (
                    c.title
                    and (
                        raw_ref in c.title.strip().upper()
                        or c.title.strip().upper() in raw_ref
                    )
                )
                for c in retrieved_chunks
            )
        )
        if is_grounded:
            grounded_count += 1

        # Check if ref matches gold clause directly, via mapped clause ID, or via retrieved chunk
        direct_gold = ref_cid in gold_refs or any(raw_ref in g or g in raw_ref for g in gold_refs)
        chunk_gold = any(
            (map_chunk_to_clause_id(c) or c.id).strip().upper() in gold_refs
            for c in retrieved_chunks
            if ref_cid == (map_chunk_to_clause_id(c) or c.id).strip().upper()
            or raw_ref in c.id.strip().upper()
            or (c.title and raw_ref in c.title.strip().upper())
        )
        if direct_gold or chunk_gold:
            gold_count += 1

    return CitationEvalResult(
        total_findings=total,
        grounded_count=grounded_count,
        gold_count=gold_count,
        grounded_rate=round(grounded_count / total, 4),
        gold_rate=round(gold_count / total, 4),
    )
