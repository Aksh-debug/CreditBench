"""Retrieval metrics evaluation.

Evaluates RAG retrieval performance: Recall@k, Precision@k, Mean Reciprocal Rank (MRR),
and hit rate against gold applicable policy clause IDs.
"""

from __future__ import annotations

from creditbench.models import RetrievalEvalResult, RetrievedChunkData


def _evaluate_subset(
    target_ids: list[str],
    top_chunks: list[RetrievedChunkData] | list[str],
    retrieved_count: int,
) -> tuple[float, float, bool]:
    target_set = {gid.strip().upper() for gid in target_ids if gid.strip()}
    if not target_set:
        return 1.0, 1.0, True

    matched: set[str] = set()
    for chunk in top_chunks:
        chunk_keys: set[str] = set()
        if isinstance(chunk, str):
            chunk_keys.add(chunk.strip().upper())
        elif isinstance(chunk, RetrievedChunkData):
            chunk_keys.add(chunk.id.strip().upper())
            if chunk.title:
                chunk_keys.add(chunk.title.strip().upper())
        matched.update(chunk_keys & target_set)

    hit_count = len(matched)
    recall = round(hit_count / len(target_set), 4)
    precision = round(hit_count / max(1, retrieved_count), 4)
    return recall, precision, hit_count > 0


def evaluate_retrieval(
    gold_clause_ids: list[str],
    retrieved_chunks: list[RetrievedChunkData] | list[str],
    k: int = 4,
    decisive_clause_ids: list[str] | None = None,
    supporting_clause_ids: list[str] | None = None,
) -> RetrievalEvalResult:
    """Evaluate retrieval ranking quality against gold policy clauses.

    Args:
        gold_clause_ids: List of ground-truth policy clause IDs applicable to the case.
        retrieved_chunks: List of RetrievedChunkData models or string identifiers in rank order.
        k: Cutoff rank for evaluation (default: 4).
        decisive_clause_ids: Optional list of clauses determining this case's outcome.
        supporting_clause_ids: Optional list of supporting clauses verified/satisfied.

    Returns:
        Structured RetrievalEvalResult with recall, precision, MRR, and hit indicator.
    """
    gold_set = {gid.strip().upper() for gid in gold_clause_ids if gid.strip()}

    top_chunks = retrieved_chunks[:k]
    gold_count = len(gold_set)
    retrieved_count = len(top_chunks)

    dec_rec, dec_prec, dec_hit = None, None, None
    if decisive_clause_ids is not None:
        dec_rec, dec_prec, dec_hit = _evaluate_subset(
            decisive_clause_ids, top_chunks, retrieved_count
        )

    sup_rec, sup_prec, sup_hit = None, None, None
    if supporting_clause_ids is not None:
        sup_rec, sup_prec, sup_hit = _evaluate_subset(
            supporting_clause_ids, top_chunks, retrieved_count
        )

    if gold_count == 0:
        return RetrievalEvalResult(
            recall_at_k=1.0,
            precision_at_k=1.0,
            mrr=1.0,
            hit=True,
            k=k,
            gold_count=0,
            retrieved_count=retrieved_count,
            decisive_recall_at_k=dec_rec,
            decisive_precision_at_k=dec_prec,
            decisive_hit=dec_hit,
            supporting_recall_at_k=sup_rec,
            supporting_precision_at_k=sup_prec,
            supporting_hit=sup_hit,
        )

    # For each retrieved chunk in top-k, check if its ID or title matches any gold clause
    matched_gold: set[str] = set()
    first_hit_rank: int | None = None

    for rank, chunk in enumerate(top_chunks, 1):
        chunk_keys: set[str] = set()
        if isinstance(chunk, str):
            chunk_keys.add(chunk.strip().upper())
        elif isinstance(chunk, RetrievedChunkData):
            chunk_keys.add(chunk.id.strip().upper())
            if chunk.title:
                chunk_keys.add(chunk.title.strip().upper())

        chunk_matches = chunk_keys & gold_set
        if chunk_matches:
            matched_gold.update(chunk_matches)
            if first_hit_rank is None:
                first_hit_rank = rank

    hit_count = len(matched_gold)
    recall = hit_count / gold_count
    precision = hit_count / max(1, retrieved_count)
    hit = hit_count > 0
    mrr = (1.0 / first_hit_rank) if first_hit_rank is not None else 0.0

    return RetrievalEvalResult(
        recall_at_k=round(recall, 4),
        precision_at_k=round(precision, 4),
        mrr=round(mrr, 4),
        hit=hit,
        k=k,
        gold_count=gold_count,
        retrieved_count=retrieved_count,
        decisive_recall_at_k=dec_rec,
        decisive_precision_at_k=dec_prec,
        decisive_hit=dec_hit,
        supporting_recall_at_k=sup_rec,
        supporting_precision_at_k=sup_prec,
        supporting_hit=sup_hit,
    )
