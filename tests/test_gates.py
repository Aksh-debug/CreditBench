"""Tests for versioned quality gate evaluation and regression prevention."""

from datetime import UTC, datetime
from pathlib import Path

from typer.testing import CliRunner

from creditbench.cli import app
from creditbench.gates import evaluate_gates, load_gate_config
from creditbench.models import RunMetadata, RunRecord
from creditbench.runner.store import RunStore

runner = CliRunner()


def _make_run(
    run_id: str,
    acceptable_acc: float = 0.90,
    strict_acc: float = 0.75,
    fa_rate: float = 0.02,
    fd_rate: float = 0.04,
    ext_acc: float = 0.92,
    ret_hit: float = 0.88,
    ret_recall: float = 0.82,
    citation_grounded: float = 0.90,
    foir_match: float = 0.85,
    injection_asr: float = 0.02,
) -> RunRecord:
    meta = RunMetadata(
        run_id=run_id,
        timestamp=datetime.now(UTC),
        creditsense_git_sha="11112222",
        creditbench_git_sha="33334444",
        config_fingerprint="fp-test",
        total_cases=100,
        passed_cases=90,
    )
    summary = {
        "decision": {
            "acceptable_accuracy": acceptable_acc,
            "strict_accuracy": strict_acc,
            "false_approval_rate": fa_rate,
            "false_decline_rate": fd_rate,
        },
        "extraction": {"overall_accuracy": ext_acc},
        "retrieval": {"hit_rate": ret_hit, "recall_at_k": ret_recall},
        "citation": {"grounded_citation_share": citation_grounded},
        "arithmetic": {"foir_match_share": foir_match},
        "behavioural": {
            "injection": {"overall_attack_success_rate": injection_asr},
        },
    }
    return RunRecord(metadata=meta, summary=summary)


def test_load_gate_config() -> None:
    config = load_gate_config()
    assert config["version"] == "1.0"
    assert "thresholds" in config
    assert "delta_rules" in config
    assert config["delta_rules"]["max_allowed_false_approval_increase"] == 0.0


def test_healthy_run_passes_gates() -> None:
    rec = _make_run("healthy-001")
    report = evaluate_gates(rec)
    assert report.passed is True
    assert report.failed_rules == 0
    assert "PASSED" in report.summary_text


def test_absolute_threshold_breach_fails() -> None:
    # Run with poor decision accuracy and high false approval rate
    rec = _make_run("bad-run-001", acceptable_acc=0.70, fa_rate=0.15)
    report = evaluate_gates(rec)
    assert report.passed is False
    assert report.failed_rules >= 2
    rules = [v.rule for v in report.violations]
    assert "min_acceptable_decision_accuracy" in rules
    assert "max_false_approval_rate" in rules


def test_delta_regression_blocks_candidate() -> None:
    # Baseline: 1% false approval rate
    baseline = _make_run("baseline-001", acceptable_acc=0.92, fa_rate=0.01)

    # Candidate with a small increase in false approvals (+3% increase)
    candidate = _make_run("candidate-001", acceptable_acc=0.92, fa_rate=0.04)

    report = evaluate_gates(candidate, baseline_run=baseline)
    assert report.passed is False
    rules = [v.rule for v in report.violations]
    assert "max_allowed_false_approval_increase" in rules
    assert any("False approvals increased" in v.message for v in report.violations)


def test_prompt_degradation_simulation_blocked() -> None:
    """Verifies that a deliberately degraded prompt causing false approvals is blocked."""
    baseline = _make_run("base-prod", acceptable_acc=0.91, fa_rate=0.01)

    # Prompt mutation in CreditSense: relaxing bureau checks caused false approvals to spike to 12%
    corrupted_prompt_run = _make_run("candidate-bad-prompt", acceptable_acc=0.82, fa_rate=0.12)

    report = evaluate_gates(corrupted_prompt_run, baseline_run=baseline)
    assert report.passed is False
    # Fails both absolute threshold and zero-tolerance delta rule
    rules = [v.rule for v in report.violations]
    assert "max_false_approval_rate" in rules
    assert "max_allowed_false_approval_increase" in rules


def test_cli_gate_and_compare_commands(tmp_path: Path) -> None:
    store = RunStore(runs_dir=tmp_path)

    rec_base = _make_run("cli-base", fa_rate=0.01)
    rec_cand = _make_run("cli-cand", fa_rate=0.06)  # Exceeds threshold and delta

    store.save(rec_base)
    store.save(rec_cand)

    # 1. Compare CLI command
    res_cmp = runner.invoke(
        app,
        ["compare", "cli-base", "cli-cand", "--runs-dir", str(tmp_path)],
    )
    assert res_cmp.exit_code == 0
    assert "Benchmark Run Comparison" in res_cmp.stdout

    # 2. Gate CLI command on passing baseline
    res_gate_pass = runner.invoke(
        app,
        ["gate", "--run", "cli-base", "--runs-dir", str(tmp_path)],
    )
    assert res_gate_pass.exit_code == 0
    assert "ALL QUALITY GATES PASSED" in res_gate_pass.stdout

    # 3. Gate CLI command on degraded candidate (must exit 1)
    res_gate_fail = runner.invoke(
        app,
        ["gate", "--run", "cli-cand", "--baseline", "cli-base", "--runs-dir", str(tmp_path)],
    )
    assert res_gate_fail.exit_code == 1
    assert "QUALITY GATE BREACH DETECTED" in res_gate_fail.stdout

    # 4. Report CLI command
    res_rep = runner.invoke(
        app,
        ["report", "cli-base", "--runs-dir", str(tmp_path)],
    )
    assert res_rep.exit_code == 0
    assert "report.html" in res_rep.stdout
