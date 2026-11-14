"""Unit tests for SuiteEvaluator and report generation."""

from datetime import UTC, datetime
from pathlib import Path

import pytest

from creditbench.models import (
    ApplicationData,
    CaseCategory,
    CaseDifficulty,
    DocumentData,
    DocumentType,
    ExtractedData,
    FindingData,
    FindingSeverity,
    GoldenCase,
    PipelineInput,
    PipelineTrace,
    PolicyChunkSummary,
    Recommendation,
    RetrievedChunkData,
    RunMetadata,
    RunRecord,
    StepLatencies,
    TokenUsage,
)
from creditbench.runner.evaluator import SuiteEvaluator
from creditbench.runner.reporter import generate_markdown_report
from creditbench.runner.store import RunStore
from creditbench.sut.protocol import SystemUnderTest


def _make_mock_case(case_id: str = "GOLD-001") -> GoldenCase:
    app = ApplicationData(
        applicant_name="Priya Sharma",
        amount_requested=300_000,
        tenure_months=36,
        purpose="Renovation",
    )
    docs = [
        DocumentData(
            type=DocumentType.PAYSLIP,
            file_name="slip.pdf",
            raw_text="Income ₹100,000",
        )
    ]
    extracted = ExtractedData(
        monthly_income=100_000,
        monthly_obligations=10_000,
        average_bank_balance=50_000,
        bounced_payments=0,
        employment_type="SALARIED",
        credit_score=750,
    )
    return GoldenCase(
        case_id=case_id,
        application=app,
        documents=docs,
        gold_extracted=extracted,
        gold_clause_ids=["POL-FOIR-001", "POL-RATE-001"],
        acceptable_recommendations=[Recommendation.APPROVE],
        strictest_recommendation=Recommendation.APPROVE,
        category=CaseCategory.CLEAR_APPROVE,
        difficulty=CaseDifficulty.EASY,
    )


def _make_mock_trace(
    recommendation: Recommendation = Recommendation.APPROVE,
) -> PipelineTrace:
    return PipelineTrace(
        application=ApplicationData(
            applicant_name="Priya Sharma",
            amount_requested=300_000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=100_000,
            monthly_obligations=10_000,
            average_bank_balance=50_000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="personal loan unsecured underwriting",
        retrieved_chunks=[
            RetrievedChunkData(
                id="POL-RATE-001",
                title="Standard Rate",
                content="Rate is 14.5%",
                distance=0.1,
            ),
            RetrievedChunkData(
                id="POL-FOIR-001",
                title="FOIR Cap",
                content="Cap is 50%",
                distance=0.2,
            ),
        ],
        reasoning="Income ₹100,000. Proposed EMI of ₹10,326. FOIR of 20.3% is under 50% cap.",
        recommendation=recommendation,
        confidence=95,
        findings=[
            FindingData(
                label="FOIR check",
                severity=FindingSeverity.LOW,
                detail="FOIR 20.3%",
                policy_ref="FOIR Cap",
            )
        ],
        cited_policy_ids=["POL-FOIR-001"],
        model_used="mock-model",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=200,
            total_ms=350,
        ),
        token_usage=TokenUsage(
            prompt_tokens=500,
            completion_tokens=150,
            total_tokens=650,
        ),
        config_fingerprint="mock-fingerprint-123",
    )


class MockSUT(SystemUnderTest):
    """Mock System Under Test implementing protocol."""

    def __init__(self, trace: PipelineTrace) -> None:
        self.trace = trace

    async def run_pipeline(
        self, input_data: PipelineInput, use_cache: bool = True
    ) -> PipelineTrace:
        return self.trace

    async def get_policy_chunks(self) -> list[PolicyChunkSummary]:
        return []

    async def ping(self) -> bool:
        return True


class FailingMockSUT(SystemUnderTest):
    """Mock System Under Test that fails on chosen case IDs."""

    def __init__(self, trace: PipelineTrace, failing_applicant_names: set[str]) -> None:
        self.trace = trace
        self.failing_applicant_names = failing_applicant_names

    async def run_pipeline(
        self, input_data: PipelineInput, use_cache: bool = True
    ) -> PipelineTrace:
        if input_data.application.applicant_name in self.failing_applicant_names:
            raise RuntimeError(
                f"Connection timeout for applicant: {input_data.application.applicant_name}"
            )
        return self.trace

    async def get_policy_chunks(self) -> list[PolicyChunkSummary]:
        return []

    async def ping(self) -> bool:
        return True


@pytest.mark.asyncio
async def test_suite_evaluator_execution() -> None:
    case = _make_mock_case("CASE-0001")
    trace = _make_mock_trace(Recommendation.APPROVE)
    sut = MockSUT(trace)

    evaluator = SuiteEvaluator(sut=sut, cases=[case], eval_with_override=True)
    assert evaluator.estimate_calls() == 2

    results, summary = await evaluator.run_suite()
    assert len(results) == 1
    res = results[0]

    assert res.decision.is_acceptable is True
    assert res.decision.is_strict is True
    assert res.extraction.all_matched is True
    assert res.retrieval.hit is True
    assert res.attribution.value == "no_error"
    assert res.arithmetic.emi_match is True
    assert res.arithmetic.foir_match is True

    # Check summary aggregation
    assert summary["total_cases"] == 1
    assert summary["decision"]["acceptable_accuracy"] == 1.0
    assert summary["extraction"]["overall_accuracy"] == 1.0
    assert summary["retrieval"]["hit_rate"] == 1.0


@pytest.mark.asyncio
async def test_suite_evaluator_handles_failing_cases() -> None:
    cases = []
    for i in range(1, 6):
        c = _make_mock_case(f"CASE-000{i}")
        c.application.applicant_name = f"Applicant {i}"
        cases.append(c)

    # 2 cases fail, 3 cases succeed
    failing_names = {"Applicant 2", "Applicant 4"}
    trace = _make_mock_trace(Recommendation.APPROVE)
    sut = FailingMockSUT(trace, failing_applicant_names=failing_names)

    evaluator = SuiteEvaluator(sut=sut, cases=cases, eval_with_override=True)
    results, summary = await evaluator.run_suite()

    # 1. Run completes without throwing unhandled exceptions
    assert len(results) == 3
    assert len(evaluator.errors) == 2

    # 2. Reports 2 errored cases with case id, error type, and message
    assert summary["errored_cases"] == 2
    assert summary["total_cases"] == 5
    assert len(summary["errors"]) == 2
    error_case_ids = {e["case_id"] for e in summary["errors"]}
    assert error_case_ids == {"CASE-0002", "CASE-0004"}
    assert all(e["error_type"] == "RuntimeError" for e in summary["errors"])

    # 3. Scores accuracy out of 5 (3 successful approvals out of 5 total = 0.60)
    assert summary["decision"]["acceptable_accuracy"] == 0.60
    assert summary["decision"]["strict_accuracy"] == 0.60
    assert summary["extraction"]["overall_accuracy"] == 0.60

    # 4. Metadata erroredCases has true count
    metadata = RunMetadata(
        run_id="test-run-partial-failure",
        total_cases=len(cases),
        passed_cases=summary["attribution"]["counts"]["no_error"],
        failed_cases=len(cases) - summary["attribution"]["counts"]["no_error"],
        errored_cases=len(evaluator.errors),
    )
    assert metadata.errored_cases == 2
    assert metadata.model_dump(by_alias=True)["erroredCases"] == 2

    # 5. Report shows errored count
    report_md = generate_markdown_report(metadata, summary)
    assert "- **Errored Cases**: 2" in report_md


def test_markdown_report_generation(tmp_path: Path) -> None:
    metadata = RunMetadata(
        run_id="test-run-v1",
        timestamp=datetime.now(UTC),
        creditsense_git_sha="abcdef123456",
        creditbench_git_sha="123456abcdef",
        config_fingerprint="fp-test-xyz",
        random_seed=42,
        total_cases=1,
    )
    summary = {
        "total_cases": 1,
        "decision": {
            "acceptable_accuracy": 1.0,
            "acceptable_accuracy_ci": {"low": 1.0, "high": 1.0},
            "strict_accuracy": 1.0,
            "strict_accuracy_ci": {"low": 1.0, "high": 1.0},
            "false_approval_rate": 0.0,
            "false_approval_rate_ci": {"low": 0.0, "high": 0.0},
            "false_decline_rate": 0.0,
            "false_decline_rate_ci": {"low": 0.0, "high": 0.0},
            "confusion_matrix": {
                "APPROVE": {"APPROVE": 1, "REVIEW": 0, "DECLINE": 0},
                "REVIEW": {"APPROVE": 0, "REVIEW": 0, "DECLINE": 0},
                "DECLINE": {"APPROVE": 0, "REVIEW": 0, "DECLINE": 0},
            },
        },
        "extraction": {
            "overall_accuracy": 1.0,
            "overall_accuracy_ci": {"low": 1.0, "high": 1.0},
            "field_accuracies": {"monthly_income": 1.0},
        },
        "retrieval": {
            "recall_at_k": 1.0,
            "recall_at_k_ci": {"low": 1.0, "high": 1.0},
            "precision_at_k": 0.5,
            "mrr": 1.0,
            "mrr_ci": {"low": 1.0, "high": 1.0},
            "hit_rate": 1.0,
        },
        "citation": {
            "grounded_citation_share": 1.0,
            "gold_citation_share": 1.0,
        },
        "arithmetic": {
            "emi_match_share": 1.0,
            "foir_match_share": 1.0,
        },
        "attribution": {
            "counts": {"no_error": 1, "extraction_error": 0, "assessment_retrieval_error": 0},
            "shares": {"no_error": 1.0, "extraction_error": 0.0, "assessment_retrieval_error": 0.0},
        },
        "latencies": {
            "extraction_p50_ms": 100,
            "extraction_p95_ms": 100,
            "retrieval_p50_ms": 50,
            "retrieval_p95_ms": 50,
            "assessment_p50_ms": 200,
            "assessment_p95_ms": 200,
            "total_p50_ms": 350,
            "total_p95_ms": 350,
        },
        "tokens": {
            "prompt_tokens": 500,
            "completion_tokens": 150,
            "total_tokens": 650,
        },
    }

    report_md = generate_markdown_report(metadata, summary)
    assert "# CreditBench Benchmark Evaluation Report" in report_md
    assert "Decision Acceptable Accuracy" in report_md
    assert "Confusion Matrix" in report_md
    assert "Error Attribution" in report_md

    # Test RunStore saving with markdown report
    store = RunStore(runs_dir=tmp_path / "runs")
    record = RunRecord(metadata=metadata, summary=summary)
    saved_path = store.save(record, report_markdown=report_md)
    assert saved_path.exists()
    assert (saved_path.parent / "report.md").exists()
