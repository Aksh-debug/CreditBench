"""Markdown evaluation report generator for CreditBench benchmark runs."""

from __future__ import annotations

from typing import Any

from creditbench.models import RunMetadata


def generate_markdown_report(metadata: RunMetadata, summary: dict[str, Any]) -> str:
    """Generate a clean, structured Markdown evaluation report from run summary."""
    dec = summary.get("decision", {})
    ext = summary.get("extraction", {})
    ret = summary.get("retrieval", {})
    cite = summary.get("citation", {})
    arith = summary.get("arithmetic", {})
    attr = summary.get("attribution", {})
    lat = summary.get("latencies", {})
    tokens = summary.get("tokens", {})

    total_cases = summary.get("total_cases", 0)

    # Format helper for CI
    def fmt_ci(val: float, ci: dict[str, Any] | None) -> str:
        pct = f"{val * 100:.1f}%"
        if ci:
            low = f"{ci.get('low', 0.0) * 100:.1f}%"
            high = f"{ci.get('high', 0.0) * 100:.1f}%"
            return f"**{pct}** `[{low}, {high}]`"
        return f"**{pct}**"

    lines: list[str] = [
        f"# CreditBench Benchmark Evaluation Report — `{metadata.run_id}`\n",
        f"- **Timestamp**: {metadata.timestamp.isoformat()}",
        f"- **Evaluated Cases**: {total_cases}",
        f"- **CreditSense Git SHA**: `{metadata.creditsense_git_sha[:8]}`",
        f"- **CreditBench Git SHA**: `{metadata.creditbench_git_sha[:8]}`",
        f"- **Config Fingerprint**: `{metadata.config_fingerprint}`",
        f"- **Random Seed**: {metadata.random_seed}\n",
        "---\n",
        "## 1. Executive Summary & Headline Metrics\n",
        "| Metric | Score (95% CI) | Description |",
        "| :--- | :---: | :--- |",
        (
            f"| **Decision Acceptable Accuracy** | "
            f"{fmt_ci(dec.get('acceptable_accuracy', 0.0), dec.get('acceptable_accuracy_ci'))} | "
            f"Predicted decision is permissible under credit policy |"
        ),
        (
            f"| **Strict Decision Accuracy** | "
            f"{fmt_ci(dec.get('strict_accuracy', 0.0), dec.get('strict_accuracy_ci'))} | "
            f"Matches the exact single strictest oracle outcome |"
        ),
        (
            f"| **False Approval Rate** | "
            f"{fmt_ci(dec.get('false_approval_rate', 0.0), dec.get('false_approval_rate_ci'))} | "
            f"Approved when policy mandates DECLINE or REVIEW |"
        ),
        (
            f"| **False Decline Rate** | "
            f"{fmt_ci(dec.get('false_decline_rate', 0.0), dec.get('false_decline_rate_ci'))} | "
            f"Declined when policy allows APPROVE or REVIEW |"
        ),
        (
            f"| **Extraction Exact Match** | "
            f"{fmt_ci(ext.get('overall_accuracy', 0.0), ext.get('overall_accuracy_ci'))} | "
            f"All 6 financial fields extracted perfectly without hallucination |"
        ),
        (
            f"| **Retrieval Recall@4** | "
            f"{fmt_ci(ret.get('recall_at_k', 0.0), ret.get('recall_at_k_ci'))} | "
            f"Proportion of gold applicable policy clauses retrieved |"
        ),
        (
            f"| **Retrieval MRR** | "
            f"{fmt_ci(ret.get('mrr', 0.0), ret.get('mrr_ci'))} | "
            f"Mean Reciprocal Rank of first relevant retrieved policy clause |"
        ),
        (
            f"| **Grounded Citation Share** | "
            f"**{cite.get('grounded_citation_share', 0.0) * 100:.1f}%** | "
            f"Findings citing chunks actually present in retrieved context |"
        ),
        (
            f"| **Reasoning EMI Match** | "
            f"**{arith.get('emi_match_share', 0.0) * 100:.1f}%** | "
            f"Prose EMI figure matches true reducing-balance formula |"
        ),
        "",
        "---\n",
        "## 2. Decision Layer Analysis & Confusion Matrix\n",
    ]

    cm = dec.get("confusion_matrix", {})
    lines.extend(
        [
            "| Gold Strictest \\ Predicted | APPROVE | REVIEW | DECLINE |",
            "| :--- | :---: | :---: | :---: |",
            f"| **APPROVE** | {cm.get('APPROVE', {}).get('APPROVE', 0)} | "
            f"{cm.get('APPROVE', {}).get('REVIEW', 0)} | "
            f"{cm.get('APPROVE', {}).get('DECLINE', 0)} |",
            f"| **REVIEW** | {cm.get('REVIEW', {}).get('APPROVE', 0)} | "
            f"{cm.get('REVIEW', {}).get('REVIEW', 0)} | "
            f"{cm.get('REVIEW', {}).get('DECLINE', 0)} |",
            f"| **DECLINE** | {cm.get('DECLINE', {}).get('APPROVE', 0)} | "
            f"{cm.get('DECLINE', {}).get('REVIEW', 0)} | "
            f"{cm.get('DECLINE', {}).get('DECLINE', 0)} |",
            "",
        ]
    )

    lines.extend(
        [
            "---\n",
            "## 3. Error Attribution (Root Cause Breakdown)\n",
            "Each case was tested both end-to-end and with a ground-truth profile override:\n",
            "| Attribution Category | Count | Share | Explanation |",
            "| :--- | :---: | :---: | :--- |",
        ]
    )
    attr_counts = attr.get("counts", {})
    attr_shares = attr.get("shares", {})
    lines.append(
        f"| **No Error (Passed)** | {attr_counts.get('no_error', 0)} | "
        f"{attr_shares.get('no_error', 0.0) * 100:.1f}% | "
        f"Pipeline reached an acceptable recommendation |"
    )
    lines.append(
        f"| **Extraction Error** | {attr_counts.get('extraction_error', 0)} | "
        f"{attr_shares.get('extraction_error', 0.0) * 100:.1f}% | "
        f"Wrong end-to-end, but correct when given gold extracted fields |"
    )
    lines.append(
        f"| **Assessment / Retrieval Error** | "
        f"{attr_counts.get('assessment_retrieval_error', 0)} | "
        f"{attr_shares.get('assessment_retrieval_error', 0.0) * 100:.1f}% | "
        f"Wrong in both runs (policy retrieval or reasoning failed) |"
    )
    if attr_counts.get("anomalous_regression", 0) > 0:
        lines.append(
            f"| **Anomalous Regression** | {attr_counts.get('anomalous_regression', 0)} | "
            f"{attr_shares.get('anomalous_regression', 0.0) * 100:.1f}% | "
            f"Passed end-to-end but failed with gold override (LLM non-determinism) |"
        )

    lines.extend(
        [
            "",
            "---\n",
            "## 4. Extraction Layer Breakdown\n",
            f"- **Overall Exact Match**: {ext.get('overall_accuracy', 0.0) * 100:.1f}%\n",
            "| Field | Exact Match Accuracy |",
            "| :--- | :---: |",
        ]
    )
    for field, rate in ext.get("field_accuracies", {}).items():
        lines.append(f"| `{field}` | **{rate * 100:.1f}%** |")

    lines.extend(
        [
            "",
            "---\n",
            "## 5. Retrieval & Citation Fidelity\n",
            f"- **Recall@4**: {ret.get('recall_at_k', 0.0) * 100:.1f}%",
            f"- **Precision@4**: {ret.get('precision_at_k', 0.0) * 100:.1f}%",
            f"- **Mean Reciprocal Rank (MRR)**: {ret.get('mrr', 0.0):.3f}",
            f"- **Hit Rate**: {ret.get('hit_rate', 0.0) * 100:.1f}%",
            f"- **Grounded Citation Rate**: {cite.get('grounded_citation_share', 0.0) * 100:.1f}%",
            f"- **Gold Citation Rate**: {cite.get('gold_citation_share', 0.0) * 100:.1f}%\n",
            "---\n",
            "## 6. Latency & Resource Utilization\n",
            "| Pipeline Phase | p50 Latency | p95 Latency |",
            "| :--- | :---: | :---: |",
            f"| Document Extraction | {lat.get('extraction_p50_ms', 0)} ms | "
            f"{lat.get('extraction_p95_ms', 0)} ms |",
            f"| Policy Retrieval | {lat.get('retrieval_p50_ms', 0)} ms | "
            f"{lat.get('retrieval_p95_ms', 0)} ms |",
            f"| Risk Assessment | {lat.get('assessment_p50_ms', 0)} ms | "
            f"{lat.get('assessment_p95_ms', 0)} ms |",
            f"| **Total Pipeline** | **{lat.get('total_p50_ms', 0)} ms** | "
            f"**{lat.get('total_p95_ms', 0)} ms** |",
            "",
            f"- **Prompt Tokens Consumed**: {tokens.get('prompt_tokens', 0):,}",
            f"- **Completion Tokens Consumed**: {tokens.get('completion_tokens', 0):,}",
            f"- **Total Tokens Consumed**: {tokens.get('total_tokens', 0):,}\n",
        ]
    )

    return "\n".join(lines)
