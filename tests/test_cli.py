"""Tests for Typer CLI commands."""

from unittest.mock import AsyncMock, patch

from typer.testing import CliRunner

from creditbench.cli import app
from creditbench.models import (
    ApplicationData,
    ExtractedData,
    PipelineTrace,
    Recommendation,
    StepLatencies,
)

runner = CliRunner()


def test_cli_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Evaluation and red-teaming harness for CreditSense" in result.output
    assert "ping" in result.output


def test_cli_ping_unreachable() -> None:
    with patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping:
        mock_ping.return_value = False
        result = runner.invoke(app, ["ping", "--url", "http://unreachable.test"])
        assert result.exit_code == 1
        assert "Could not connect to CreditSense" in result.output


def test_cli_ping_success() -> None:
    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Anjali Mehta",
            amount_requested=600000,
            tenure_months=36,
            purpose="Personal loan — home renovation",
        ),
        extracted=ExtractedData(
            monthly_income=92000,
            monthly_obligations=24500,
            average_bank_balance=148000,
            bounced_payments=1,
            employment_type="SALARIED",
            credit_score=742,
        ),
        retrieval_query="Personal loan RAG query",
        retrieved_chunks=[],
        reasoning="Applicant has solid income and acceptable FOIR.",
        recommendation=Recommendation.APPROVE,
        confidence=88,
        findings=[],
        cited_policy_ids=[],
        model_used="llama-3.3-70b-versatile",
        latencies=StepLatencies(
            extraction_ms=300,
            retrieval_ms=100,
            assessment_ms=600,
            total_ms=1000,
        ),
        config_fingerprint="test-fingerprint-1234567890",
    )

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            new_callable=AsyncMock,
        ) as mock_run,
        patch("creditbench.cli.RunStore.save") as mock_save,
    ):
        mock_ping.return_value = True
        mock_run.return_value = mock_trace
        mock_save.return_value = "runs/smoke-test.json"

        result = runner.invoke(app, ["ping", "--override"])
        assert result.exit_code == 0
        assert "SUT reachable and authenticated" in result.output
        assert "Anjali Mehta" in result.output
        assert "APPROVE" in result.output
        assert "92,000" in result.output
