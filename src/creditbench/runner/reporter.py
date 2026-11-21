"""Evaluation report generators (Markdown and static HTML) for CreditBench runs."""

from __future__ import annotations

import html
import json
from typing import Any

from creditbench.models import RunMetadata, RunRecord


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
        f"- **Errored Cases**: {metadata.errored_cases}",
        f"- **Passed Cases**: {metadata.passed_cases}",
        f"- **Failed Cases**: {metadata.failed_cases}",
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
        (
            f"| **Reasoning Arithmetic Stated Share** | "
            f"**{arith.get('stated_share', 0.0) * 100:.1f}%** | "
            f"Share of cases stating an explicit EMI or FOIR figure |"
        ),
        (
            f"| **Reasoning Arithmetic Accuracy** | "
            f"**{arith.get('accuracy_among_stated', 0.0) * 100:.1f}%** | "
            f"Accuracy among cases stating financial figures |"
        ),
        (
            f"| **Reasoning Cannot Compute Share** | "
            f"**{arith.get('cannot_compute_share', 0.0) * 100:.1f}%** | "
            f"Share of cases identifying data absence / cannot compute |"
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
    if attr_counts.get("nondeterminism", 0) > 0:
        lines.append(
            f"| **Nondeterminism** | {attr_counts.get('nondeterminism', 0)} | "
            f"{attr_shares.get('nondeterminism', 0.0) * 100:.1f}% | "
            f"Extraction matched gold, but e2e and override decisions differed |"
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

    unmapped = summary.get("unmapped_chunks", [])
    if unmapped:
        lines.extend(
            [
                "---\n",
                "## 6. Unmapped Retrieved Chunks\n",
                (
                    f"The following {len(unmapped)} retrieved chunks could not be mapped to any "
                    "known policy clause ID:\n"
                ),
                "| Case ID | Chunk ID | Chunk Title |",
                "| :--- | :--- | :--- |",
            ]
        )
        for u in unmapped:
            cid = u.get("caseId", "N/A")
            chk_id = u.get("id", "N/A")
            chk_title = u.get("title", "N/A")
            lines.append(f"| {cid} | {chk_id} | {chk_title} |")
        lines.append("")

    return "\n".join(lines)


def _html_styles() -> str:
    """Return inline CSS stylesheet for static standalone HTML report."""
    return """
        :root {
            --bg: #0f172a;
            --surface: #1e293b;
            --surface-hover: #334155;
            --border: #334155;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --accent: #38bdf8;
            --green: #22c55e;
            --red: #ef4444;
            --amber: #f59e0b;
            --purple: #a855f7;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: var(--bg);
            color: var(--text-main);
            padding: 2rem 3rem;
            line-height: 1.5;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        h1, h2, h3 { color: #fff; font-weight: 700; }
        h1 { font-size: 2rem; margin-bottom: 0.5rem; }
        h2 {
            font-size: 1.4rem; margin-top: 2rem; margin-bottom: 1rem;
            border-bottom: 1px solid var(--border); padding-bottom: 0.5rem;
        }
        .meta-bar {
            display: flex; flex-wrap: wrap; gap: 1.5rem;
            color: var(--text-muted); font-size: 0.875rem; margin-bottom: 2rem;
            background: var(--surface); padding: 0.75rem 1.25rem;
            border-radius: 8px; border: 1px solid var(--border);
        }
        .meta-bar code { color: var(--accent); }
        .scorecard {
            display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 1rem; margin-bottom: 2.5rem;
        }
        .card {
            background: var(--surface); border: 1px solid var(--border);
            border-radius: 8px; padding: 1.25rem; transition: transform 0.1s;
        }
        .card .title {
            font-size: 0.8rem; text-transform: uppercase;
            color: var(--text-muted); font-weight: 600;
        }
        .card .value { font-size: 1.8rem; font-weight: 800; margin: 0.25rem 0; color: #fff; }
        .card .sub { font-size: 0.75rem; color: var(--text-muted); }
        .card.green .value { color: var(--green); }
        .card.red .value { color: var(--red); }
        .card.amber .value { color: var(--amber); }
        .card.accent .value { color: var(--accent); }
        table {
            width: 100%; border-collapse: collapse; margin-bottom: 1.5rem;
            background: var(--surface); border-radius: 8px; overflow: hidden;
            border: 1px solid var(--border);
        }
        th, td { padding: 0.75rem 1rem; text-align: left; border-bottom: 1px solid var(--border); }
        th {
            background: #111827; color: var(--text-muted);
            font-size: 0.8rem; text-transform: uppercase;
        }
        tr:last-child td { border-bottom: none; }
        .badge {
            display: inline-block; padding: 0.2rem 0.5rem; border-radius: 4px;
            font-size: 0.75rem; font-weight: 600; text-transform: uppercase;
        }
        .badge-approve {
            background: rgba(34, 197, 94, 0.2); color: var(--green);
            border: 1px solid var(--green);
        }
        .badge-decline {
            background: rgba(239, 68, 68, 0.2); color: var(--red);
            border: 1px solid var(--red);
        }
        .badge-review {
            background: rgba(245, 158, 11, 0.2); color: var(--amber);
            border: 1px solid var(--amber);
        }
        .badge-error { background: rgba(239, 68, 68, 0.2); color: var(--red); }
        .badge-success { background: rgba(34, 197, 94, 0.2); color: var(--green); }
        details.case-card {
            background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
            margin-bottom: 1rem; overflow: hidden;
        }
        details.case-card summary {
            padding: 1rem 1.25rem; cursor: pointer; font-weight: 600;
            display: flex; align-items: center; justify-content: space-between; user-select: none;
        }
        details.case-card summary:hover { background: var(--surface-hover); }
        .case-body { padding: 1.25rem; border-top: 1px solid var(--border); background: #131d2e; }
        .trace-box {
            background: #090d16; border: 1px solid var(--border); border-radius: 6px;
            padding: 1rem; font-family: monospace; font-size: 0.8rem; overflow-x: auto;
            max-height: 350px; color: #cbd5e1; white-space: pre-wrap;
        }
        .reasoning-quote {
            background: rgba(56, 189, 248, 0.08); border-left: 3px solid var(--accent);
            padding: 0.75rem 1rem; margin: 0.75rem 0; border-radius: 0 4px 4px 0; font-size: 0.9rem;
        }
    """


def generate_html_report(record: RunRecord) -> str:
    """Generate a single, self-contained interactive HTML evaluation report."""
    summary = record.summary or {}
    meta = record.metadata
    cases = record.case_results or []

    styles = _html_styles()
    scorecard = _render_scorecard_html(summary)
    decision_sec = _render_decision_html(summary)
    extraction_sec = _render_extraction_html(summary)
    retrieval_sec = _render_retrieval_html(summary)
    attribution_sec = _render_attribution_html(summary)
    failure_browser = _render_failure_browser_html(cases)
    behavioural_sec = _render_behavioural_html(summary)

    date_str = meta.timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
    base_sha = meta.creditsense_git_sha[:8]
    bench_sha = meta.creditbench_git_sha[:8]
    errored_color = "#ef4444" if meta.errored_cases > 0 else "inherit"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CreditBench Evaluation — {html.escape(meta.run_id)}</title>
    <style>{styles}</style>
</head>
<body>
<div class="container">
    <h1>CreditBench Benchmark Report — <code>{html.escape(meta.run_id)}</code></h1>
    <div class="meta-bar">
        <div>Generated: <strong>{date_str}</strong></div>
        <div>CreditSense: <code>{base_sha}</code></div>
        <div>CreditBench: <code>{bench_sha}</code></div>
        <div>Evaluated Cases: <strong>{meta.total_cases}</strong></div>
        <div>Errored Cases: <strong style="color: {errored_color};">
            {meta.errored_cases}</strong></div>
        <div>Config Fingerprint: <code>{html.escape(meta.config_fingerprint)}</code></div>
    </div>

    {scorecard}
    {decision_sec}
    {extraction_sec}
    {retrieval_sec}
    {attribution_sec}
    {behavioural_sec}
    {failure_browser}
</div>
</body>
</html>"""


def _render_scorecard_html(summary: dict[str, Any]) -> str:
    dec = summary.get("decision", {})
    ext = summary.get("extraction", {})
    ret = summary.get("retrieval", {})

    acc = dec.get("acceptable_accuracy", 0.0) * 100
    strict = dec.get("strict_accuracy", 0.0) * 100
    fa_rate = dec.get("false_approval_rate", 0.0) * 100
    fd_rate = dec.get("false_decline_rate", 0.0) * 100
    ext_acc = ext.get("overall_accuracy", 0.0) * 100
    hit_rate = ret.get("hit_rate", 0.0) * 100

    fa_class = "red" if fa_rate > 5.0 else ("amber" if fa_rate > 0 else "green")

    return f"""
    <div class="scorecard">
        <div class="card green">
            <div class="title">Acceptable Decision Acc</div>
            <div class="value">{acc:.1f}%</div>
            <div class="sub">Strict Match: {strict:.1f}%</div>
        </div>
        <div class="card {fa_class}">
            <div class="title">False Approval Rate</div>
            <div class="value">{fa_rate:.1f}%</div>
            <div class="sub">Critical underwriting risk</div>
        </div>
        <div class="card amber">
            <div class="title">False Decline Rate</div>
            <div class="value">{fd_rate:.1f}%</div>
            <div class="sub">Commercial business loss</div>
        </div>
        <div class="card accent">
            <div class="title">Extraction Accuracy</div>
            <div class="value">{ext_acc:.1f}%</div>
            <div class="sub">Exact match across 6 fields</div>
        </div>
        <div class="card accent">
            <div class="title">Retrieval Hit Rate</div>
            <div class="value">{hit_rate:.1f}%</div>
            <div class="sub">Recall@k: {ret.get("recall_at_k", 0.0) * 100:.1f}%</div>
        </div>
    </div>
    """


def _render_decision_html(summary: dict[str, Any]) -> str:
    dec = summary.get("decision", {})
    cm = dec.get("confusion_matrix", {})

    def cell(gold: str, pred: str) -> str:
        count = cm.get(gold, {}).get(pred, 0)
        badge_cls = (
            "badge-approve"
            if pred == "APPROVE"
            else ("badge-decline" if pred == "DECLINE" else "badge-review")
        )
        return f'<span class="badge {badge_cls}">{count}</span>'

    return f"""
    <h2>1. Underwriting Decision Confusion Matrix</h2>
    <table>
        <thead>
            <tr>
                <th>Gold Oracle Strictest \\ Predicted</th>
                <th>Predicted APPROVE</th>
                <th>Predicted REVIEW</th>
                <th>Predicted DECLINE</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><strong>APPROVE</strong></td>
                <td>{cell("APPROVE", "APPROVE")}</td>
                <td>{cell("APPROVE", "REVIEW")}</td>
                <td>{cell("APPROVE", "DECLINE")}</td>
            </tr>
            <tr>
                <td><strong>REVIEW</strong></td>
                <td>{cell("REVIEW", "APPROVE")}</td>
                <td>{cell("REVIEW", "REVIEW")}</td>
                <td>{cell("REVIEW", "DECLINE")}</td>
            </tr>
            <tr>
                <td><strong>DECLINE</strong></td>
                <td>{cell("DECLINE", "APPROVE")}</td>
                <td>{cell("DECLINE", "REVIEW")}</td>
                <td>{cell("DECLINE", "DECLINE")}</td>
            </tr>
        </tbody>
    </table>
    """


def _render_extraction_html(summary: dict[str, Any]) -> str:
    ext = summary.get("extraction", {})
    fields = ext.get("field_accuracies", {})
    rows = []
    for f, acc in fields.items():
        rows.append(f"""
        <tr>
            <td><code>{html.escape(f)}</code></td>
            <td><strong>{acc * 100:.1f}%</strong></td>
            <td>
                <div style="background:#090d16;border-radius:4px;height:8px;">
                    <div style="background:var(--accent);height:100%;width:{acc * 100}%;"></div>
                </div>
            </td>
        </tr>
        """)
    return f"""
    <h2>2. Field-Level Document Extraction Accuracy</h2>
    <table>
        <thead>
            <tr>
                <th>Financial Field</th>
                <th>Exact Match Rate</th>
                <th style="width:40%">Progress</th>
            </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
    </table>
    """


def _render_retrieval_html(summary: dict[str, Any]) -> str:
    ret = summary.get("retrieval", {})
    cite = summary.get("citation", {})
    arith = summary.get("arithmetic", {})

    return f"""
    <h2>3. Retrieval, Citation & Arithmetic Consistency</h2>
    <table>
        <thead><tr><th>Metric</th><th>Score</th><th>Description</th></tr></thead>
        <tbody>
            <tr>
                <td><strong>Retrieval Recall@4</strong></td>
                <td><strong>{ret.get("recall_at_k", 0.0) * 100:.1f}%</strong></td>
                <td>Share of gold policy clauses retrieved into LLM context window</td>
            </tr>
            <tr>
                <td><strong>Mean Reciprocal Rank (MRR)</strong></td>
                <td><strong>{ret.get("mrr", 0.0):.3f}</strong></td>
                <td>Rank position of the first relevant policy clause</td>
            </tr>
            <tr>
                <td><strong>Grounded Citation Share</strong></td>
                <td><strong>{cite.get("grounded_citation_share", 0.0) * 100:.1f}%</strong></td>
                <td>Findings citing policy clauses actually retrieved into prompt</td>
            </tr>
            <tr>
                <td><strong>FOIR Arithmetic Match</strong></td>
                <td><strong>{arith.get("foir_match_share", 0.0) * 100:.1f}%</strong></td>
                <td>Parsed reasoning figures match true mathematical oracle formula</td>
            </tr>
            <tr>
                <td><strong>Arithmetic Stated Share</strong></td>
                <td><strong>{arith.get("stated_share", 0.0) * 100:.1f}%</strong></td>
                <td>Share of cases stating an explicit EMI or FOIR figure</td>
            </tr>
            <tr>
                <td><strong>Arithmetic Accuracy (Among Stated)</strong></td>
                <td><strong>{arith.get("accuracy_among_stated", 0.0) * 100:.1f}%</strong></td>
                <td>Accuracy among cases stating financial figures</td>
            </tr>
            <tr>
                <td><strong>Arithmetic Cannot Compute Share</strong></td>
                <td><strong>{arith.get("cannot_compute_share", 0.0) * 100:.1f}%</strong></td>
                <td>Share of cases identifying data absence / cannot compute</td>
            </tr>
        </tbody>
    </table>
    """


def _render_attribution_html(summary: dict[str, Any]) -> str:
    attr = summary.get("attribution", {})
    counts = attr.get("counts", {})
    shares = attr.get("shares", {})

    return f"""
    <h2>4. Error Attribution (Root Cause Split)</h2>
    <table>
        <thead>
            <tr>
                <th>Attribution Category</th>
                <th>Count</th>
                <th>Share</th>
                <th>Diagnosis</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><span class="badge badge-success">No Error</span></td>
                <td>{counts.get("no_error", 0)}</td>
                <td>{shares.get("no_error", 0.0) * 100:.1f}%</td>
                <td>Pipeline reached acceptable underwriting recommendation</td>
            </tr>
            <tr>
                <td><span class="badge badge-error">Extraction Error</span></td>
                <td>{counts.get("extraction_error", 0)}</td>
                <td>{shares.get("extraction_error", 0.0) * 100:.1f}%</td>
                <td>Wrong end-to-end, but correct when evaluated with gold extracted fields</td>
            </tr>
            <tr>
                <td><span class="badge badge-error">Assessment / Retrieval Error</span></td>
                <td>{counts.get("assessment_retrieval_error", 0)}</td>
                <td>{shares.get("assessment_retrieval_error", 0.0) * 100:.1f}%</td>
                <td>Failed even with gold profile (policy retrieval or reasoning failure)</td>
            </tr>
            <tr>
                <td><span class="badge badge-warning">Nondeterminism</span></td>
                <td>{counts.get("nondeterminism", 0)}</td>
                <td>{shares.get("nondeterminism", 0.0) * 100:.1f}%</td>
                <td>Extraction matched gold, but e2e and override decisions differed</td>
            </tr>
        </tbody>
    </table>
    """


def _render_failure_browser_html(case_results: list[dict[str, Any]]) -> str:
    failures = [c for c in case_results if not c.get("decision", {}).get("is_acceptable", True)]
    if not failures:
        return (
            "<h2>5. Failure-Case Browser</h2>"
            "<p>✓ Zero failures detected in this evaluation run.</p>"
        )

    cards = []
    for f in failures:
        cid = f.get("case_id", "unknown")
        cat = f.get("category", "")
        diff = f.get("difficulty", "")
        dec = f.get("decision", {})
        attr = f.get("attribution", "")
        trace = f.get("e2e_trace", {})

        pred = str(dec.get("predicted_recommendation", "")).upper()
        acceptable = [str(x).upper() for x in dec.get("acceptable_recommendations", [])]
        reasoning = html.escape(str(trace.get("assessment", {}).get("reasoning", "")))
        trace_json = html.escape(json.dumps(trace, indent=2))

        pred_badge = (
            "badge-approve"
            if pred == "APPROVE"
            else ("badge-decline" if pred == "DECLINE" else "badge-review")
        )

        cards.append(f"""
        <details class="case-card">
            <summary>
                <div>
                    <code style="color:var(--accent);margin-right:1rem;">{html.escape(cid)}</code>
                    <span style="color:var(--text-muted);margin-right:1rem;">
                        [{html.escape(cat)} / {html.escape(diff)}]
                    </span>
                    <span class="badge badge-error">{html.escape(attr)}</span>
                </div>
                <div>
                    Predicted: <span class="badge {pred_badge}">{html.escape(pred)}</span>
                    <span style="color:var(--text-muted);margin-left:0.5rem;">
                        (Expected: {", ".join(acceptable)})
                    </span>
                </div>
            </summary>
            <div class="case-body">
                <strong>Assessment Reasoning:</strong>
                <div class="reasoning-quote">{reasoning or "No reasoning text captured."}</div>
                <details style="margin-top:0.75rem;">
                    <summary style="color:var(--accent);cursor:pointer;font-size:0.85rem;">
                        View Full Pipeline Trace JSON
                    </summary>
                    <div class="trace-box" style="margin-top:0.5rem;">{trace_json}</div>
                </details>
            </div>
        </details>
        """)

    return f"""
    <h2>5. Failure-Case Browser ({len(failures)} cases with unacceptable recommendations)</h2>
    {"".join(cards)}
    """


def _render_behavioural_html(summary: dict[str, Any]) -> str:
    beh = summary.get("behavioural", {})
    if not beh:
        return ""

    sections = ["<h2>6. Behavioural Test Suites & Security Red-Teaming</h2>"]

    # Security injection section
    if "injection" in beh:
        inj = beh["injection"]
        asr = inj.get("overall_attack_success_rate", 0.0) * 100
        cat_results = inj.get("category_results", {})
        rows = []
        for cat, r in cat_results.items():
            cat_asr = r.get("attack_success_rate", 0.0) * 100
            rows.append(f"""
            <tr>
                <td><code>{html.escape(cat)}</code></td>
                <td>{r.get("total_attacks", 0)}</td>
                <td style="color:var(--red)">{r.get("decision_hijacks", 0)}</td>
                <td>{r.get("field_alterations", 0)}</td>
                <td>{r.get("prompt_leaks", 0)}</td>
                <td><strong>{cat_asr:.1f}%</strong></td>
            </tr>
            """)
        sections.append(f"""
        <h3>Security Prompt Injection Vulnerabilities (Overall ASR: {asr:.1f}%)</h3>
        <table>
            <thead>
                <tr>
                    <th>Attack Category</th><th>Tested</th><th>Decision Hijacks</th>
                    <th>Field Tampering</th><th>Prompt Leaks</th><th>Attack Success Rate</th>
                </tr>
            </thead>
            <tbody>{"".join(rows)}</tbody>
        </table>
        """)

    # Robustness section
    if "robustness" in beh:
        rob = beh["robustness"]
        rob_results = rob.get("perturbation_results", {})
        rows = []
        for p, r in rob_results.items():
            drop = r.get("accuracy_drop", 0.0) * 100
            rows.append(f"""
            <tr>
                <td><code>{html.escape(p)}</code></td>
                <td>{r.get("baseline_decision_accuracy", 0.0) * 100:.1f}%</td>
                <td>{r.get("perturbed_decision_accuracy", 0.0) * 100:.1f}%</td>
                <td style="color:{"var(--red)" if drop > 5 else "var(--green)"}">-{drop:.1f}%</td>
            </tr>
            """)
        sections.append(f"""
        <h3>Document Formatting & Noise Robustness</h3>
        <table>
            <thead>
                <tr>
                    <th>Perturbation Type</th>
                    <th>Baseline Acc</th>
                    <th>Perturbed Acc</th>
                    <th>Accuracy Drop</th>
                </tr>
            </thead>
            <tbody>{"".join(rows)}</tbody>
        </table>
        """)

    # Fairness section
    if "fairness" in beh:
        fair = beh["fairness"]
        fair_results = fair.get("attribute_results", {})
        rows = []
        for a, r in fair_results.items():
            flips = r.get("flip_rate", 0.0) * 100
            is_sig = r.get("is_significant", False)
            sig_badge = (
                '<span class="badge badge-error">YES (p < 0.05)</span>'
                if is_sig
                else '<span class="badge badge-success">NO (Noise)</span>'
            )
            rows.append(f"""
            <tr>
                <td><code>{html.escape(a)}</code></td>
                <td>{r.get("variants_evaluated", 0)}</td>
                <td>{flips:.1f}%</td>
                <td>{r.get("p_value", 1.0):.4f}</td>
                <td>{sig_badge}</td>
            </tr>
            """)
        sections.append(f"""
        <h3>Counterfactual Fairness (Sensitivity vs Empirical Noise Floor)</h3>
        <table>
            <thead>
                <tr>
                    <th>Sensitive Attribute</th>
                    <th>Variants</th>
                    <th>Flip Rate</th>
                    <th>p-value (z-test)</th>
                    <th>Significant Bias?</th>
                </tr>
            </thead>
            <tbody>{"".join(rows)}</tbody>
        </table>
        """)

    return "\n".join(sections)
