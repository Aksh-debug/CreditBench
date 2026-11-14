"""Tests for the differential run comparison engine."""

from datetime import UTC, datetime

from creditbench.models import RunMetadata, RunRecord
from creditbench.runner.comparator import compare_runs


def _create_paired_runs() -> tuple[RunRecord, RunRecord]:
    meta_a = RunMetadata(
        run_id="run-a-baseline",
        timestamp=datetime.now(UTC),
        creditsense_git_sha="11111111aaaa",
        creditbench_git_sha="22222222bbbb",
        config_fingerprint="fp-a",
        total_cases=2,
        passed_cases=2,
    )
    summary_a = {
        "decision": {
            "acceptable_accuracy": 1.0,
            "strict_accuracy": 1.0,
            "false_approval_rate": 0.0,
            "false_decline_rate": 0.0,
        },
        "extraction": {"overall_accuracy": 0.95},
        "retrieval": {"hit_rate": 0.90, "recall_at_k": 0.85},
        "citation": {"grounded_citation_share": 0.92},
        "arithmetic": {"foir_match_share": 0.90},
    }

    meta_b = RunMetadata(
        run_id="run-b-candidate",
        timestamp=datetime.now(UTC),
        creditsense_git_sha="33333333cccc",
        creditbench_git_sha="22222222bbbb",
        config_fingerprint="fp-b",
        total_cases=2,
        passed_cases=1,
    )
    summary_b = {
        "decision": {
            "acceptable_accuracy": 0.50,
            "strict_accuracy": 0.50,
            "false_approval_rate": 0.50,
            "false_decline_rate": 0.0,
        },
        "extraction": {"overall_accuracy": 0.90},
        "retrieval": {"hit_rate": 0.85, "recall_at_k": 0.80},
        "citation": {"grounded_citation_share": 0.88},
        "arithmetic": {"foir_match_share": 0.85},
    }

    # Case 1: In run A was DECLINE (acceptable), in run B was falsely APPROVE (Regression!)
    case_1_a = {
        "case_id": "case-001",
        "category": "bureau_score",
        "difficulty": "boundary",
        "decision": {
            "predicted_recommendation": "DECLINE",
            "acceptable_recommendations": ["DECLINE"],
            "strictest_recommendation": "DECLINE",
            "is_acceptable": True,
            "is_strict": True,
            "is_false_approval": False,
            "is_false_decline": False,
        },
    }
    case_1_b = {
        "case_id": "case-001",
        "category": "bureau_score",
        "difficulty": "boundary",
        "decision": {
            "predicted_recommendation": "APPROVE",
            "acceptable_recommendations": ["DECLINE"],
            "strictest_recommendation": "DECLINE",
            "is_acceptable": False,
            "is_strict": False,
            "is_false_approval": True,
            "is_false_decline": False,
        },
    }

    run_a = RunRecord(
        metadata=meta_a,
        summary=summary_a,
        case_results=[case_1_a],
    )
    run_b = RunRecord(
        metadata=meta_b,
        summary=summary_b,
        case_results=[case_1_b],
    )
    return run_a, run_b


def test_compare_runs_deltas_and_shifts() -> None:
    run_a, run_b = _create_paired_runs()
    res = compare_runs(run_a, run_b)

    assert res.run_a_id == "run-a-baseline"
    assert res.run_b_id == "run-b-candidate"

    # Accuracy dropped by 50%
    assert res.accuracy_delta == -0.50
    # False approvals increased by +50%
    assert res.false_approval_increase == +0.50

    # Case shift detected
    assert len(res.outcome_shifts) == 1
    shift = res.outcome_shifts[0]
    assert shift.case_id == "case-001"
    assert shift.previous_outcome == "DECLINE"
    assert shift.new_outcome == "APPROVE"
    assert shift.shift_type == "FALSE_APPROVAL_REGRESSION"

    # Markdown contains regression alert
    assert "REGRESSION" in res.summary_markdown
    assert "case-001" in res.summary_markdown
