"""Judge calibration engine and Cohen's kappa agreement statistics.

Implements pure mathematical calculation of Cohen's kappa, stratified dev/held-out splitting,
and sampling of benchmark items for human annotation.
"""

from __future__ import annotations

import csv
import random
import re
from pathlib import Path
from typing import Any

from creditbench.models import CalibrationMetricStats, CalibrationReport, GoldenCase, PipelineTrace

_PROCEDURAL_PATTERNS = (
    r"^now\s+call\s+(function|record_assessment)",
    r"^call\s+record_assessment",
    r"^we\s+(need|have)\s+to\s+(assess|check|evaluate|review|produce)",
    r"^let'?s\s+(assess|check|evaluate|review|summarize|compute|calculate)",
    r"^let\s+us\s+(assess|check|evaluate|review|summarize|compute|calculate)",
    r"^we'?ll\s+(produce|return|output|call|recommend)",
    r"^we\s+will\s+(produce|return|output|call|recommend)",
    r"^summarize\s+(data|the\s+data|profile)",
    r"^steps\s*:?$",
    r"^check\s+(each|the)\s+(policy|rule|profile)",
    r"^produce\s+recommendation",
)
_PROCEDURAL_RE = re.compile("|".join(_PROCEDURAL_PATTERNS), re.IGNORECASE)


def split_reasoning_claims(reasoning: str) -> list[str]:
    """Split underwriting reasoning into factual claims without splitting decimal numbers.

    Drops procedural/meta sentences (e.g. "Now call function", "We need to assess")
    and short or header-only fragments.
    """
    if not reasoning.strip():
        return []

    raw_parts = re.split(r"\n+|(?<=[.!?])\s+", reasoning.strip())
    claims: list[str] = []
    for part in raw_parts:
        cleaned = re.sub(r"^[-*•]+\s*", "", part.strip()).strip()
        cleaned = cleaned.rstrip(".").strip()
        if len(cleaned) <= 15:
            continue
        if cleaned.endswith(":"):
            continue
        if _PROCEDURAL_RE.search(cleaned):
            continue
        claims.append(cleaned)
    return claims


def compute_cohens_kappa(
    human_labels: list[int | bool],
    judge_labels: list[int | bool],
) -> tuple[float, float, dict[str, dict[str, int]]]:
    """Compute Cohen's kappa coefficient (κ) and confusion matrix between two binary annotators.

    Formula:
        κ = (p_o - p_e) / (1 - p_e)

    Args:
        human_labels: Ground truth binary ratings from human auditor (1=positive, 0=negative).
        judge_labels: Binary ratings emitted by LLM judge.

    Returns:
        A tuple of (kappa, percent_agreement, confusion_matrix).
    """
    n = len(human_labels)
    if n == 0 or len(judge_labels) != n:
        return 0.0, 0.0, {"1": {"1": 0, "0": 0}, "0": {"1": 0, "0": 0}}

    h = [1 if x else 0 for x in human_labels]
    j = [1 if x else 0 for x in judge_labels]

    cm: dict[str, dict[str, int]] = {
        "1": {"1": 0, "0": 0},
        "0": {"1": 0, "0": 0},
    }

    agree_count = 0
    for human_val, judge_val in zip(h, j, strict=True):
        cm[str(human_val)][str(judge_val)] += 1
        if human_val == judge_val:
            agree_count += 1

    p_o = agree_count / n

    # Marginal probabilities
    p_human_1 = sum(h) / n
    p_human_0 = 1.0 - p_human_1
    p_judge_1 = sum(j) / n
    p_judge_0 = 1.0 - p_judge_1

    p_e = (p_human_1 * p_judge_1) + (p_human_0 * p_judge_0)
    kappa = (1.0 if p_o >= 1.0 else 0.0) if p_e >= 1.0 else (p_o - p_e) / (1.0 - p_e)
    return round(kappa, 4), round(p_o, 4), cm


def _format_profile_summary(t: PipelineTrace) -> str:
    """Format extracted profile and application details for judge/annotator context."""
    ext = t.extracted
    app = t.application
    income_str = f"₹{ext.monthly_income:,}/mo" if ext.monthly_income is not None else "N/A"
    oblig_str = (
        f"₹{ext.monthly_obligations:,}/mo" if ext.monthly_obligations is not None else "N/A"
    )
    bal_str = (
        f"₹{ext.average_bank_balance:,}" if ext.average_bank_balance is not None else "N/A"
    )
    return (
        f"Applicant: {app.applicant_name} | Amount: ₹{app.amount_requested:,} | "
        f"Tenure: {app.tenure_months}m | Purpose: {app.purpose} | "
        f"Employment: {ext.employment_type or 'N/A'} | "
        f"Income: {income_str} | "
        f"Obligations: {oblig_str} | "
        f"Avg Balance: {bal_str} | "
        f"Bounces: {ext.bounced_payments if ext.bounced_payments is not None else 'N/A'} | "
        f"Credit Score: {ext.credit_score or 'N/A'}"
    )


def sample_for_human_annotation(
    cases: list[GoldenCase],
    traces: list[PipelineTrace],
    sample_size: int = 99,
    seed: int = 42,
) -> list[dict[str, Any]]:
    """Sample ~99 diverse evaluation items (33 per metric) across the RAG triad."""
    _ = cases
    rand = random.Random(seed)
    items: list[dict[str, Any]] = []

    paired = list(traces)
    if not paired:
        return []

    per_category = max(1, sample_size // 3)

    # 1. Context Relevance: applicant profile + retrieved clause text
    chunk_items = []
    for t in paired:
        profile_ctx = _format_profile_summary(t)
        for chunk in t.retrieved_chunks:
            chunk_items.append(
                {
                    "metric": "context_relevance",
                    "question": "Is this clause relevant to deciding this application?",
                    "context": profile_ctx,
                    "subject": f"[{chunk.id}] {chunk.title}: {chunk.content}",
                    "label_guide": "1 = yes, 0 = no",
                }
            )
    if chunk_items:
        items.extend(rand.sample(chunk_items, min(per_category, len(chunk_items))))

    # 2. Groundedness: full claim + all retrieved clause texts + extracted profile
    claim_items = []
    for t in paired:
        profile_ctx = _format_profile_summary(t)
        clauses_ctx = "\n".join(
            f"- [{c.id}] {c.title}: {c.content}" for c in t.retrieved_chunks
        )
        full_ctx = f"{profile_ctx}\n\nRetrieved Policy Clauses:\n{clauses_ctx}"
        sentences = split_reasoning_claims(t.reasoning)
        for s in sentences:
            claim_items.append(
                {
                    "metric": "groundedness",
                    "question": "Is this claim supported by the policy text and profile shown?",
                    "context": full_ctx,
                    "subject": s,
                    "label_guide": "1 = yes, 0 = no",
                }
            )
    if claim_items:
        items.extend(rand.sample(claim_items, min(per_category, len(claim_items))))

    # 3. Answer Relevance: application summary + final recommendation + findings
    ans_items = []
    for t in paired:
        app = t.application
        app_ctx = (
            f"Applicant: {app.applicant_name} | Requested: ₹{app.amount_requested:,} | "
            f"Tenure: {app.tenure_months}m | Purpose: {app.purpose}"
        )
        findings_str = "; ".join(
            f"[{f.severity.value}] {f.label}: {f.detail}" for f in t.findings
        )
        ans_items.append(
            {
                "metric": "answer_relevance",
                "question": "Does this answer address the loan decision asked for?",
                "context": app_ctx,
                "subject": f"Recommendation: {t.recommendation.value}\nFindings: {findings_str}",
                "label_guide": "1 = yes, 0 = no",
            }
        )
    if ans_items:
        items.extend(rand.sample(ans_items, min(per_category, len(ans_items))))

    for idx, item in enumerate(items, 1):
        item["item_id"] = f"ITEM-{idx:03d}"

    return items


def export_annotation_sheet_csv(items: list[dict[str, Any]], path: Path) -> None:
    """Write annotation items to a CSV file (no human_label column unless provided)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if items and ("human_label" in items[0] or "applicant" in items[0]):
        fields = [
            "item_id",
            "metric",
            "applicant",
            "loan_request",
            "subject_title",
            "subject_content",
            "human_label",
            "human_notes",
        ]
    else:
        fields = [
            "item_id",
            "metric",
            "question",
            "context",
            "subject",
            "label_guide",
        ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for item in items:
            writer.writerow({k: item.get(k, "") for k in fields})


def load_annotation_sheet_csv(path: Path) -> list[dict[str, Any]]:
    """Load human annotation items from a CSV file."""
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def evaluate_split_calibration(
    labeled_items: list[dict[str, Any]],
    judge_predictions: dict[str, int],
    dev_ratio: float = 0.5,
    seed: int = 42,
) -> CalibrationReport:
    """Split labeled items into dev and heldout halves and compute Cohen's kappa per metric."""
    rand = random.Random(seed)

    # Group by metric
    by_metric: dict[str, list[dict[str, Any]]] = {}
    for item in labeled_items:
        metric = item.get("metric", "unknown")
        by_metric.setdefault(metric, []).append(item)

    dev_items: list[dict[str, Any]] = []
    heldout_items: list[dict[str, Any]] = []

    for _m, m_items in by_metric.items():
        shuffled = list(m_items)
        rand.shuffle(shuffled)
        split_idx = int(len(shuffled) * dev_ratio)
        dev_items.extend(shuffled[:split_idx])
        heldout_items.extend(shuffled[split_idx:])

    def _calc_stats(subset: list[dict[str, Any]]) -> dict[str, CalibrationMetricStats]:
        stats_map: dict[str, CalibrationMetricStats] = {}
        subset_by_m: dict[str, list[dict[str, Any]]] = {}
        for it in subset:
            subset_by_m.setdefault(it["metric"], []).append(it)

        for m_name, items_list in subset_by_m.items():
            h_labels = []
            j_labels = []
            for it in items_list:
                item_id = it.get("item_id", "")
                raw_h = str(it.get("label", it.get("human_label", ""))).strip()
                if raw_h in ("1", "true", "TRUE", "yes", "YES"):
                    h_val = 1
                elif raw_h in ("0", "false", "FALSE", "no", "NO"):
                    h_val = 0
                else:
                    continue  # Unlabeled item

                if item_id not in judge_predictions:
                    raise ValueError(f"Missing judge prediction for item '{item_id}'")
                j_val = judge_predictions[item_id]
                h_labels.append(h_val)
                j_labels.append(j_val)

            kappa, p_agree, cm = compute_cohens_kappa(h_labels, j_labels)
            pos_count = sum(h_labels)
            neg_count = len(h_labels) - pos_count
            stats_map[m_name] = CalibrationMetricStats(
                cohens_kappa=kappa,
                percent_agreement=p_agree,
                sample_size=len(h_labels),
                confusion_matrix=cm,
                positive_count=pos_count,
                negative_count=neg_count,
                kappa_reliable=neg_count >= 5,
            )
        return stats_map

    dev_stats = _calc_stats(dev_items)
    heldout_stats = _calc_stats(heldout_items)
    overall_stats = _calc_stats(labeled_items)

    return CalibrationReport(
        dev_stats=dev_stats,
        heldout_stats=heldout_stats,
        overall_stats=overall_stats,
    )
