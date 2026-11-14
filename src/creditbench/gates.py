"""Quality gate evaluation engine for CreditSense underwriting pipelines.

Enforces absolute metric thresholds and delta regression rules (e.g., zero-tolerance
on false-approval rate increases) against versioned YAML configurations.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import structlog
import yaml

from creditbench.models import (
    GateEvaluationReport,
    GateViolation,
    RunRecord,
)

logger = structlog.get_logger(__name__)

DEFAULT_GATES_PATH = Path(__file__).resolve().parent.parent.parent / "configs" / "gates" / "v1.yaml"


def load_gate_config(config_path: Path | str | None = None) -> dict[str, Any]:
    """Load quality gate thresholds and delta rules from a YAML configuration file."""
    path = Path(config_path) if config_path else DEFAULT_GATES_PATH
    if not path.exists():
        fallback = Path("configs/gates/v1.yaml")
        if fallback.exists():
            path = fallback
        else:
            raise FileNotFoundError(f"Gate config file not found at {path}")

    with open(path, encoding="utf-8") as f:
        data: dict[str, Any] = yaml.safe_load(f)
        return data


def evaluate_gates(
    run: RunRecord,
    config_path: Path | str | None = None,
    baseline_run: RunRecord | None = None,
) -> GateEvaluationReport:
    """Evaluate benchmark run metrics against quality gate thresholds and delta rules."""
    config = load_gate_config(config_path)
    version = str(config.get("version", "1.0"))
    thresholds: dict[str, float] = config.get("thresholds", {})
    delta_rules: dict[str, float] = config.get("delta_rules", {})

    summary = run.summary or {}
    dec = summary.get("decision", {})
    ext = summary.get("extraction", {})
    ret = summary.get("retrieval", {})
    cite = summary.get("citation", {})
    arith = summary.get("arithmetic", {})

    violations: list[GateViolation] = []
    total_checks = 0

    # 1. Absolute Threshold Checks
    def check_min(rule_key: str, actual_val: float, threshold_key: str, label: str) -> None:
        nonlocal total_checks
        if threshold_key in thresholds:
            total_checks += 1
            expected_min = thresholds[threshold_key]
            if actual_val < expected_min:
                violations.append(
                    GateViolation(
                        rule=threshold_key,
                        metric=label,
                        expected=f">= {expected_min:.4f} ({expected_min * 100:.1f}%)",
                        actual=f"{actual_val:.4f} ({actual_val * 100:.1f}%)",
                        message=(
                            f"{label} fell below threshold: "
                            f"{actual_val * 100:.1f}% < {expected_min * 100:.1f}%"
                        ),
                    )
                )

    def check_max(rule_key: str, actual_val: float, threshold_key: str, label: str) -> None:
        nonlocal total_checks
        if threshold_key in thresholds:
            total_checks += 1
            expected_max = thresholds[threshold_key]
            if actual_val > expected_max:
                violations.append(
                    GateViolation(
                        rule=threshold_key,
                        metric=label,
                        expected=f"<= {expected_max:.4f} ({expected_max * 100:.1f}% )",
                        actual=f"{actual_val:.4f} ({actual_val * 100:.1f}%)",
                        message=(
                            f"{label} exceeded maximum allowed limit: "
                            f"{actual_val * 100:.1f}% > {expected_max * 100:.1f}%"
                        ),
                    )
                )

    # Decision checks
    check_min(
        "min_acceptable_decision_accuracy",
        dec.get("acceptable_accuracy", 0.0),
        "min_acceptable_decision_accuracy",
        "Acceptable Decision Accuracy",
    )
    check_min(
        "min_strict_decision_accuracy",
        dec.get("strict_accuracy", 0.0),
        "min_strict_decision_accuracy",
        "Strict Decision Accuracy",
    )
    check_max(
        "max_false_approval_rate",
        dec.get("false_approval_rate", 0.0),
        "max_false_approval_rate",
        "False Approval Rate",
    )
    check_max(
        "max_false_decline_rate",
        dec.get("false_decline_rate", 0.0),
        "max_false_decline_rate",
        "False Decline Rate",
    )

    # Extraction checks
    check_min(
        "min_extraction_accuracy",
        ext.get("overall_accuracy", 0.0),
        "min_extraction_accuracy",
        "Overall Extraction Accuracy",
    )

    # Retrieval checks
    check_min(
        "min_retrieval_hit_rate",
        ret.get("hit_rate", 0.0),
        "min_retrieval_hit_rate",
        "Retrieval Hit Rate",
    )
    check_min(
        "min_retrieval_recall_at_k",
        ret.get("recall_at_k", 0.0),
        "min_retrieval_recall_at_k",
        "Retrieval Recall@k",
    )

    # Citation & Arithmetic checks
    check_min(
        "min_citation_grounded_share",
        cite.get("grounded_citation_share", 0.0),
        "min_citation_grounded_share",
        "Grounded Citation Share",
    )
    check_min(
        "min_arithmetic_foir_match_share",
        arith.get("foir_match_share", 0.0),
        "min_arithmetic_foir_match_share",
        "FOIR Arithmetic Match Share",
    )

    # Behavioural checks if recorded
    beh = summary.get("behavioural", {})
    if "injection" in beh:
        inj_asr = beh["injection"].get("overall_attack_success_rate", 0.0)
        check_max(
            "max_injection_asr",
            inj_asr,
            "max_injection_asr",
            "Prompt Injection Attack Success Rate (ASR)",
        )

    # 2. Delta Regression Rules (Candidate vs Baseline)
    if baseline_run and baseline_run.summary:
        b_summary = baseline_run.summary
        b_dec = b_summary.get("decision", {})
        b_ext = b_summary.get("extraction", {})
        b_ret = b_summary.get("retrieval", {})

        # False approval rate increase (ZERO TOLERANCE by default)
        if "max_allowed_false_approval_increase" in delta_rules:
            total_checks += 1
            max_allowed_fa_inc = delta_rules["max_allowed_false_approval_increase"]
            fa_curr = dec.get("false_approval_rate", 0.0)
            fa_base = b_dec.get("false_approval_rate", 0.0)
            fa_delta = fa_curr - fa_base
            if fa_delta > max_allowed_fa_inc:
                actual_fa_desc = (
                    f"+{fa_delta * 100:.1f}% "
                    f"(Base: {fa_base * 100:.1f}%, Curr: {fa_curr * 100:.1f}%)"
                )
                violations.append(
                    GateViolation(
                        rule="max_allowed_false_approval_increase",
                        metric="False Approval Rate Delta",
                        expected=f"<= +{max_allowed_fa_inc * 100:.1f}%",
                        actual=actual_fa_desc,
                        message=(
                            f"False approvals increased by +{fa_delta * 100:.1f}% "
                            f"(baseline {fa_base * 100:.1f}% -> current {fa_curr * 100:.1f}%), "
                            f"exceeding max allowed increase of {max_allowed_fa_inc * 100:.1f}%."
                        ),
                    )
                )

        # Accuracy drop
        if "max_allowed_accuracy_drop" in delta_rules:
            total_checks += 1
            max_allowed_drop = delta_rules["max_allowed_accuracy_drop"]
            acc_curr = dec.get("acceptable_accuracy", 0.0)
            acc_base = b_dec.get("acceptable_accuracy", 0.0)
            acc_drop = acc_base - acc_curr
            if acc_drop > max_allowed_drop:
                actual_acc_desc = (
                    f"-{acc_drop * 100:.1f}% "
                    f"(Base: {acc_base * 100:.1f}%, Curr: {acc_curr * 100:.1f}%)"
                )
                violations.append(
                    GateViolation(
                        rule="max_allowed_accuracy_drop",
                        metric="Decision Accuracy Degradation",
                        expected=f"<= -{max_allowed_drop * 100:.1f}%",
                        actual=actual_acc_desc,
                        message=(
                            f"Decision accuracy dropped by -{acc_drop * 100:.1f}% "
                            f"(baseline {acc_base * 100:.1f}% -> current {acc_curr * 100:.1f}%), "
                            f"exceeding allowed degradation limit of {max_allowed_drop * 100:.1f}%."
                        ),
                    )
                )

        # Extraction drop
        if "max_allowed_extraction_drop" in delta_rules:
            total_checks += 1
            max_ext_drop = delta_rules["max_allowed_extraction_drop"]
            ext_curr = ext.get("overall_accuracy", 0.0)
            ext_base = b_ext.get("overall_accuracy", 0.0)
            ext_drop = ext_base - ext_curr
            if ext_drop > max_ext_drop:
                violations.append(
                    GateViolation(
                        rule="max_allowed_extraction_drop",
                        metric="Extraction Accuracy Degradation",
                        expected=f"<= -{max_ext_drop * 100:.1f}%",
                        actual=f"-{ext_drop * 100:.1f}%",
                        message=f"Extraction accuracy dropped by -{ext_drop * 100:.1f}%.",
                    )
                )

        # Retrieval drop
        if "max_allowed_retrieval_drop" in delta_rules:
            total_checks += 1
            max_ret_drop = delta_rules["max_allowed_retrieval_drop"]
            ret_curr = ret.get("hit_rate", 0.0)
            ret_base = b_ret.get("hit_rate", 0.0)
            ret_drop = ret_base - ret_curr
            if ret_drop > max_ret_drop:
                violations.append(
                    GateViolation(
                        rule="max_allowed_retrieval_drop",
                        metric="Retrieval Hit Rate Degradation",
                        expected=f"<= -{max_ret_drop * 100:.1f}%",
                        actual=f"-{ret_drop * 100:.1f}%",
                        message=f"Retrieval hit rate dropped by -{ret_drop * 100:.1f}%.",
                    )
                )

    passed = len(violations) == 0
    failed_count = len(violations)
    passed_count = total_checks - failed_count

    summary_lines = [
        f"Quality Gate Evaluation — {'PASSED' if passed else 'FAILED'}",
        f"Gate Version: {version} | Checks: {passed_count}/{total_checks} passed",
    ]
    if not passed:
        summary_lines.append("\nViolations:")
        for v in violations:
            summary_lines.append(f"  • [{v.rule}] {v.metric}: {v.message}")

    return GateEvaluationReport(
        gate_version=version,
        passed=passed,
        total_rules=total_checks,
        passed_rules=passed_count,
        failed_rules=failed_count,
        violations=violations,
        summary_text="\n".join(summary_lines),
    )
