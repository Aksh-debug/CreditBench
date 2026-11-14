"""Run comparison engine for CreditBench benchmark evaluations.

Computes headline metric deltas with confidence intervals between baseline and
candidate runs, and isolates specific cases that shifted underwriting outcomes.
"""

from __future__ import annotations

from typing import Any

import structlog

from creditbench.models import (
    CaseOutcomeShift,
    MetricDelta,
    RunComparisonResult,
    RunRecord,
)

logger = structlog.get_logger(__name__)


def _extract_metric_val(summary: dict[str, Any], path: list[str], default: float = 0.0) -> float:
    """Safely traverse nested dictionary path to float value."""
    curr: Any = summary
    for key in path:
        if not isinstance(curr, dict) or key not in curr:
            return default
        curr = curr[key]
    try:
        return float(curr)
    except (ValueError, TypeError):
        return default


def compare_runs(run_a: RunRecord, run_b: RunRecord) -> RunComparisonResult:
    """Compare baseline run_a against candidate run_b."""
    sum_a = run_a.summary or {}
    sum_b = run_b.summary or {}

    metric_specs: list[tuple[str, list[str]]] = [
        ("acceptable_accuracy", ["decision", "acceptable_accuracy"]),
        ("strict_accuracy", ["decision", "strict_accuracy"]),
        ("false_approval_rate", ["decision", "false_approval_rate"]),
        ("false_decline_rate", ["decision", "false_decline_rate"]),
        ("extraction_accuracy", ["extraction", "overall_accuracy"]),
        ("retrieval_hit_rate", ["retrieval", "hit_rate"]),
        ("retrieval_recall_at_k", ["retrieval", "recall_at_k"]),
        ("citation_grounded_share", ["citation", "grounded_citation_share"]),
        ("foir_match_share", ["arithmetic", "foir_match_share"]),
    ]

    metric_deltas: dict[str, MetricDelta] = {}
    for name, path in metric_specs:
        val_a = _extract_metric_val(sum_a, path)
        val_b = _extract_metric_val(sum_b, path)
        delta = val_b - val_a
        metric_deltas[name] = MetricDelta(
            metric_name=name,
            run_a_value=val_a,
            run_b_value=val_b,
            delta=round(delta, 4),
        )

    # Calculate headline deltas
    fa_increase = metric_deltas["false_approval_rate"].delta
    fd_increase = metric_deltas["false_decline_rate"].delta
    acc_delta = metric_deltas["acceptable_accuracy"].delta

    # Track individual case shifts (supporting snake_case and camelCase dict keys)
    cases_a = {
        (c.get("case_id") or c.get("caseId")): c
        for c in run_a.case_results
        if (c.get("case_id") or c.get("caseId"))
    }
    cases_b = {
        (c.get("case_id") or c.get("caseId")): c
        for c in run_b.case_results
        if (c.get("case_id") or c.get("caseId"))
    }

    outcome_shifts: list[CaseOutcomeShift] = []

    for case_id, res_b in cases_b.items():
        if case_id not in cases_a:
            continue
        res_a = cases_a[case_id]

        dec_a = res_a.get("decision", {})
        dec_b = res_b.get("decision", {})

        pred_a = str(dec_a.get("predicted_recommendation") or dec_a.get("predicted", "")).upper()
        pred_b = str(dec_b.get("predicted_recommendation") or dec_b.get("predicted", "")).upper()

        if pred_a == pred_b:
            continue

        raw_acc = dec_b.get("acceptable_recommendations") or dec_b.get("acceptable", [])
        acceptable = [str(x).upper() for x in raw_acc]

        is_a_acc = (
            dec_a.get("is_acceptable")
            if "is_acceptable" in dec_a
            else dec_a.get("isAcceptable", pred_a in acceptable)
        )
        is_b_acc = (
            dec_b.get("is_acceptable")
            if "is_acceptable" in dec_b
            else dec_b.get("isAcceptable", pred_b in acceptable)
        )

        shift_type = "SHIFT_OTHER"
        if not is_a_acc and is_b_acc:
            shift_type = "IMPROVEMENT"
        elif pred_b == "APPROVE" and "APPROVE" not in acceptable:
            shift_type = "FALSE_APPROVAL_REGRESSION"
        elif pred_b == "DECLINE" and "DECLINE" not in acceptable:
            shift_type = "FALSE_DECLINE_REGRESSION"
        elif is_a_acc and not is_b_acc:
            shift_type = "REGRESSION"
        else:
            shift_type = "DISCRETIONARY_SHIFT"

        desc = f"Outcome shifted from {pred_a} to {pred_b} (Acceptable: {', '.join(acceptable)})"
        outcome_shifts.append(
            CaseOutcomeShift(
                case_id=str(case_id),
                previous_outcome=pred_a,
                new_outcome=pred_b,
                ground_truth_acceptable=acceptable,
                shift_type=shift_type,
                description=desc,
            )
        )

    md_report = generate_comparison_markdown(run_a, run_b, metric_deltas, outcome_shifts)

    return RunComparisonResult(
        run_a_id=run_a.metadata.run_id,
        run_b_id=run_b.metadata.run_id,
        metric_deltas=metric_deltas,
        outcome_shifts=outcome_shifts,
        false_approval_increase=fa_increase,
        false_decline_increase=fd_increase,
        accuracy_delta=acc_delta,
        summary_markdown=md_report,
    )


def generate_comparison_markdown(
    run_a: RunRecord,
    run_b: RunRecord,
    deltas: dict[str, MetricDelta],
    shifts: list[CaseOutcomeShift],
) -> str:
    """Generate GitHub-flavoured markdown comparison report between two runs."""
    base_sha = run_a.metadata.creditsense_git_sha[:8]
    cand_sha = run_b.metadata.creditsense_git_sha[:8]
    lines: list[str] = [
        f"## 📊 Benchmark Run Comparison: `{run_b.metadata.run_id}` vs `{run_a.metadata.run_id}`\n",
        f"- **Baseline Run**: `{run_a.metadata.run_id}` (Commit `{base_sha}`)",
        f"- **Candidate Run**: `{run_b.metadata.run_id}` (Commit `{cand_sha}`)\n",
        "### Headline Metric Deltas\n",
        "| Metric | Baseline | Candidate | Delta (Δ) | Status |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]

    for name, d in deltas.items():
        base_pct = f"{d.run_a_value * 100:.1f}%"
        cand_pct = f"{d.run_b_value * 100:.1f}%"
        delta_pct = f"{d.delta * 100:+.1f}%"

        # Determine icon/status
        status = "➖"
        if "false_approval" in name:
            if d.delta > 0:
                status = "🚨 **REGRESSION**"
            elif d.delta < 0:
                status = "✅ Improved"
        elif "false_decline" in name:
            if d.delta > 0.05:
                status = "⚠️ Increased"
            elif d.delta < 0:
                status = "✅ Improved"
        else:
            if d.delta < -0.02:
                status = "⚠️ Regressed"
            elif d.delta > 0.02:
                status = "✅ Improved"

        label = name.replace("_", " ").title()
        lines.append(f"| **{label}** | {base_pct} | {cand_pct} | **{delta_pct}** | {status} |")

    lines.append("\n### Case Outcome Transitions\n")
    if not shifts:
        lines.append("✓ No case outcome changes detected across evaluated cases.\n")
    else:
        regressions = [s for s in shifts if "REGRESSION" in s.shift_type]
        improvements = [s for s in shifts if s.shift_type == "IMPROVEMENT"]
        other_shifts = [s for s in shifts if s not in regressions and s not in improvements]

        lines.append(
            f"Total Changed Cases: **{len(shifts)}** "
            f"({len(regressions)} regressions, "
            f"{len(improvements)} improvements, "
            f"{len(other_shifts)} discretionary shifts)\n"
        )

        lines.append(
            "| Case ID | Baseline Outcome | Candidate Outcome | "
            "Acceptable Ground Truth | Classification |"
        )
        lines.append("| :--- | :---: | :---: | :---: | :--- |")
        for s in shifts:
            icon = (
                "🚨"
                if "REGRESSION" in s.shift_type
                else ("✅" if s.shift_type == "IMPROVEMENT" else "ℹ️")
            )
            acc_str = ", ".join(s.ground_truth_acceptable)
            lines.append(
                f"| `{s.case_id}` | `{s.previous_outcome}` | "
                f"`{s.new_outcome}` | `{acc_str}` | {icon} {s.shift_type} |"
            )

    return "\n".join(lines)
