"""Tests for Markdown and HTML evaluation report generation."""

from datetime import UTC, datetime

from creditbench.models import RunMetadata, RunRecord
from creditbench.runner.reporter import generate_html_report, generate_markdown_report


def _create_mock_run_record() -> RunRecord:
    meta = RunMetadata(
        run_id="test-run-001",
        timestamp=datetime.now(UTC),
        creditsense_git_sha="abcd1234ef5678",
        creditbench_git_sha="9876fedc543210",
        config_fingerprint="fp-test-1234",
        total_cases=2,
        passed_cases=1,
        failed_cases=1,
    )
    summary = {
        "total_cases": 2,
        "decision": {
            "acceptable_accuracy": 0.50,
            "strict_accuracy": 0.50,
            "false_approval_rate": 0.50,
            "false_decline_rate": 0.00,
            "confusion_matrix": {
                "APPROVE": {"APPROVE": 1, "REVIEW": 0, "DECLINE": 0},
                "DECLINE": {"APPROVE": 1, "REVIEW": 0, "DECLINE": 0},
            },
        },
        "extraction": {
            "overall_accuracy": 0.90,
            "field_accuracies": {"cibil_score": 1.0, "net_monthly_income": 0.8},
        },
        "retrieval": {
            "recall_at_k": 0.75,
            "precision_at_k": 0.50,
            "mrr": 0.833,
            "hit_rate": 1.0,
        },
        "citation": {"grounded_citation_share": 0.90, "gold_citation_share": 0.80},
        "arithmetic": {"emi_match_share": 1.0, "foir_match_share": 0.95},
        "attribution": {
            "counts": {"no_error": 1, "extraction_error": 0, "assessment_retrieval_error": 1},
            "shares": {"no_error": 0.5, "extraction_error": 0.0, "assessment_retrieval_error": 0.5},
        },
        "latencies": {"total_p50_ms": 250, "total_p95_ms": 400},
        "tokens": {"prompt_tokens": 1200, "completion_tokens": 300, "total_tokens": 1500},
    }

    mock_case_result = {
        "case_id": "case-fail-001",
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
        "attribution": "assessment_retrieval_error",
        "e2e_trace": {
            "assessment": {
                "recommendation": "APPROVE",
                "reasoning": "Applicant has decent profile despite low CIBIL.",
            }
        },
    }

    return RunRecord(
        metadata=meta,
        summary=summary,
        case_results=[mock_case_result],
    )


def test_markdown_report_generation() -> None:
    rec = _create_mock_run_record()
    md = generate_markdown_report(rec.metadata, rec.summary or {})
    assert "CreditBench Benchmark Evaluation Report — `test-run-001`" in md
    assert "Decision Acceptable Accuracy" in md
    assert "False Approval Rate" in md
    assert "50.0%" in md


def test_html_report_generation() -> None:
    rec = _create_mock_run_record()
    html_out = generate_html_report(rec)
    assert "<!DOCTYPE html>" in html_out
    assert "CreditBench Benchmark Report — <code>test-run-001</code>" in html_out
    assert "Acceptable Decision Acc" in html_out
    assert "False Approval Rate" in html_out
    assert "50.0%" in html_out
    assert "case-fail-001" in html_out
    assert "Applicant has decent profile despite low CIBIL." in html_out
    assert "<details class=\"case-card\">" in html_out
