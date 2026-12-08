"""Tests for Typer CLI commands."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

from typer.testing import CliRunner

from creditbench.cli import app
from creditbench.judge.calibration import export_annotation_sheet_csv
from creditbench.models import (
    ApplicationData,
    ArithmeticEvalResult,
    CitationEvalResult,
    ErrorAttributionType,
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


def test_cli_run_golden_unreachable() -> None:
    with patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping:
        mock_ping.return_value = False
        result = runner.invoke(app, ["run", "golden", "--cases", "1", "--yes"])
        assert result.exit_code == 1
        assert "Could not connect to CreditSense" in result.output


def test_cli_run_golden_success(tmp_path: Path) -> None:
    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Varun Deshmukh",
            amount_requested=300000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=80000,
            monthly_obligations=10000,
            average_bank_balance=50000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="Personal loan query",
        retrieved_chunks=[],
        reasoning="Income ₹80,000. Proposed EMI of ₹10,326. FOIR of 25.4%.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="llama-3.3-70b-versatile",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="baseline-fp-12345",
    )

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            new_callable=AsyncMock,
        ) as mock_run,
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_run.return_value = mock_trace
        from creditbench.config import Settings

        mock_settings.return_value = Settings(runs_dir=tmp_path / "runs")

        result = runner.invoke(
            app,
            ["run", "golden", "--cases", "2", "--yes", "--run-id", "test-baseline"],
        )
        assert result.exit_code == 0
        assert "Evaluating 2 cases" in result.output
        assert "Decision Acceptable Accuracy" in result.output
        assert "Benchmark run saved to" in result.output
        assert (tmp_path / "runs" / "test-baseline" / "run.json").exists()
        assert (tmp_path / "runs" / "test-baseline" / "report.md").exists()


def test_cli_rescore_command(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.models import (
        CaseCategory,
        CaseDifficulty,
        CaseEvalResult,
        DecisionEvalResult,
        ExtractionEvalResult,
        RetrievalEvalResult,
        RunMetadata,
        RunRecord,
    )
    from creditbench.runner.store import RunStore

    runs_dir = tmp_path / "runs"
    store = RunStore(runs_dir=runs_dir)

    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Varun Deshmukh",
            amount_requested=300000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=80000,
            monthly_obligations=10000,
            average_bank_balance=50000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="Personal loan query",
        retrieved_chunks=[],
        reasoning="Income ₹80,000. Proposed EMI of ₹10,326. FOIR of 25.4%.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="openai/gpt-oss-120b",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="test-fp",
    )

    case_res = CaseEvalResult(
        case_id="CASE-0001",
        category=CaseCategory.CLEAR_APPROVE,
        difficulty=CaseDifficulty.EASY,
        extraction=ExtractionEvalResult(
            monthly_income_match=True,
            monthly_obligations_match=True,
            average_bank_balance_match=True,
            bounced_payments_match=True,
            employment_type_match=True,
            credit_score_match=True,
            all_matched=True,
            matched_count=6,
        ),
        retrieval=RetrievalEvalResult(
            recall_at_k=1.0,
            precision_at_k=1.0,
            mrr=1.0,
            hit=True,
            gold_count=1,
            retrieved_count=1,
        ),
        decision=DecisionEvalResult(
            predicted=Recommendation.APPROVE,
            strictest=Recommendation.APPROVE,
            acceptable=[Recommendation.APPROVE],
            is_acceptable=True,
            is_strict=True,
            is_false_approval=False,
            is_false_decline=False,
        ),
        citation=CitationEvalResult(
            total_findings=0,
            grounded_count=0,
            gold_count=0,
            grounded_rate=1.0,
            gold_rate=1.0,
        ),
        arithmetic=ArithmeticEvalResult(
            oracle_emi=10326,
            oracle_foir=25.4,
        ),
        attribution=ErrorAttributionType.NO_ERROR,
        e2e_trace=mock_trace,
    )

    source_record = RunRecord(
        metadata=RunMetadata(
            run_id="source-run",
            total_cases=1,
            passed_cases=1,
        ),
        case_results=[case_res.model_dump(by_alias=True)],
    )
    store.save(source_record)

    with patch("creditbench.cli.get_settings") as mock_settings:
        mock_settings.return_value = Settings(runs_dir=runs_dir)
        result = runner.invoke(app, ["rescore", "source-run", "--output-id", "rescored-run"])
        assert result.exit_code == 0
        assert "Rescored run saved to" in result.output
        assert (runs_dir / "rescored-run" / "run.json").exists()
        loaded = store.load("rescored-run")
        assert loaded.metadata.run_id == "rescored-run"
        assert loaded.metadata.source_run_id == "source-run"


def test_cli_run_golden_resume(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.datasets.loader import load_golden_dataset
    from creditbench.datasets.sampling import stratified_sample
    from creditbench.models import (
        CaseCategory,
        CaseDifficulty,
        CaseEvalResult,
        DecisionEvalResult,
        ExtractionEvalResult,
        RetrievalEvalResult,
        RunMetadata,
        RunRecord,
    )
    from creditbench.runner.store import RunStore

    runs_dir = tmp_path / "runs"
    store = RunStore(runs_dir=runs_dir)

    sampled = stratified_sample(load_golden_dataset(Path("data/golden/v1")), 2)
    resumed_case_id = sampled[0].case_id

    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Varun Deshmukh",
            amount_requested=300000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=80000,
            monthly_obligations=10000,
            average_bank_balance=50000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="Personal loan query",
        retrieved_chunks=[],
        reasoning="Income ₹80,000. Proposed EMI of ₹10,326.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="openai/gpt-oss-120b",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="test-fp",
    )

    case_res = CaseEvalResult(
        case_id=resumed_case_id,
        category=CaseCategory.CLEAR_APPROVE,
        difficulty=CaseDifficulty.EASY,
        extraction=ExtractionEvalResult(
            monthly_income_match=True,
            monthly_obligations_match=True,
            average_bank_balance_match=True,
            bounced_payments_match=True,
            employment_type_match=True,
            credit_score_match=True,
            all_matched=True,
            matched_count=6,
        ),
        retrieval=RetrievalEvalResult(
            recall_at_k=1.0,
            precision_at_k=1.0,
            mrr=1.0,
            hit=True,
            gold_count=1,
            retrieved_count=1,
        ),
        decision=DecisionEvalResult(
            predicted=Recommendation.APPROVE,
            strictest=Recommendation.APPROVE,
            acceptable=[Recommendation.APPROVE],
            is_acceptable=True,
            is_strict=True,
            is_false_approval=False,
            is_false_decline=False,
        ),
        citation=CitationEvalResult(
            total_findings=0,
            grounded_count=0,
            gold_count=0,
            grounded_rate=1.0,
            gold_rate=1.0,
        ),
        arithmetic=ArithmeticEvalResult(
            oracle_emi=10326,
            oracle_foir=25.4,
        ),
        attribution=ErrorAttributionType.NO_ERROR,
        e2e_trace=mock_trace,
    )

    initial_record = RunRecord(
        metadata=RunMetadata(
            run_id="interrupted-run",
            total_cases=1,
            passed_cases=1,
        ),
        case_results=[case_res.model_dump(by_alias=True)],
    )
    store.save(initial_record)

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            new_callable=AsyncMock,
        ) as mock_run,
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_run.return_value = mock_trace
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        result = runner.invoke(
            app,
            ["run", "golden", "--cases", "2", "--yes", "--resume", "interrupted-run"],
        )
        assert result.exit_code == 0
        assert "Resuming run 'interrupted-run'" in result.output
        assert "1/2 cases already completed" in result.output


def test_cli_run_golden_partial_kill_and_resume(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.runner.store import RunStore

    runs_dir = tmp_path / "runs"
    store = RunStore(runs_dir=runs_dir)

    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Varun Deshmukh",
            amount_requested=300000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=80000,
            monthly_obligations=10000,
            average_bank_balance=50000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="Personal loan query",
        retrieved_chunks=[],
        reasoning="Income ₹80,000. Proposed EMI of ₹10,326.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="openai/gpt-oss-120b",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="test-fp",
    )

    call_count = 0

    async def _run_then_crash(*args: object, **kwargs: object) -> PipelineTrace:
        nonlocal call_count
        call_count += 1
        # 2 calls per case (e2e + override): crash on 4th case (7th call)
        if call_count >= 7:
            raise KeyboardInterrupt("Simulated kill after 3 cases")
        return mock_trace

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            side_effect=_run_then_crash,
        ),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        res1 = runner.invoke(
            app,
            ["run", "golden", "--cases", "5", "--yes", "--run-id", "partial-test"],
        )
        assert res1.exit_code != 0
        assert store.partial_path("partial-test").is_file()
        meta, partial_results, _ = store.load_partial("partial-test")
        assert meta is not None
        assert len(partial_results) == 3

    # Now resume and complete all 5 cases
    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            new_callable=AsyncMock,
            return_value=mock_trace,
        ),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        res2 = runner.invoke(
            app,
            ["run", "golden", "--cases", "5", "--yes", "--resume", "partial-test"],
        )
        assert res2.exit_code == 0
        normalized_out = " ".join(res2.output.split())
        assert "3/5 cases already completed, 2 remaining" in normalized_out
        assert not store.partial_path("partial-test").exists()
        final_record = store.load("partial-test")
        case_ids = [r["caseId"] for r in final_record.case_results]
        assert len(case_ids) == 5
        assert len(set(case_ids)) == 5


def test_cli_run_golden_resume_changed_sha_fails(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.runner.store import RunStore

    runs_dir = tmp_path / "runs"
    store = RunStore(runs_dir=runs_dir)
    store.init_partial("sha-test", creditsense_git_sha="old-sha-111", config_fingerprint="fp-1")

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("new-sha-222", "fp-1"),
        ),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        res = runner.invoke(
            app,
            ["run", "golden", "--cases", "5", "--yes", "--resume", "sha-test"],
        )
        assert res.exit_code == 1
        assert "Cannot resume run 'sha-test'" in res.output


def test_cli_run_golden_daily_limit_exits_75(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.exceptions import SUTDailyLimitError
    from creditbench.runner.store import RunStore

    runs_dir = tmp_path / "runs"
    store = RunStore(runs_dir=runs_dir)

    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Varun Deshmukh",
            amount_requested=300000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=80000,
            monthly_obligations=10000,
            average_bank_balance=50000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="Personal loan query",
        retrieved_chunks=[],
        reasoning="Income ₹80,000. Proposed EMI of ₹10,326.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="openai/gpt-oss-120b",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="test-fp",
    )

    call_count = 0

    async def _run_then_tpd(*args: object, **kwargs: object) -> PipelineTrace:
        nonlocal call_count
        call_count += 1
        # 2 calls per case: hit daily limit on 3rd case (5th call)
        if call_count >= 5:
            raise SUTDailyLimitError(
                "tokens per day reached",
                provider="Groq",
                reset_in="12m30s",
                status_code=429,
            )
        return mock_trace

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            side_effect=_run_then_tpd,
        ),
        patch("creditbench.cli.subprocess.run") as mock_subproc,
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        res = runner.invoke(
            app,
            ["run", "golden", "--cases", "5", "--yes", "--run-id", "tpd-test"],
        )
        assert res.exit_code == 75
        assert "GROQ DAILY LIMIT REACHED — RUN PAUSED" in res.output
        assert "Completed: 2/5" in res.output
        assert "Limit resets in: 12m30s" in res.output

        meta, partial_results, partial_errors = store.load_partial("tpd-test")
        assert meta is not None
        assert len(partial_results) == 2
        assert len(partial_errors) == 0  # Current case NOT counted as errored
        _ = mock_subproc


def test_cli_run_golden_prints_progress_lines(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.exceptions import SUTResponseError

    runs_dir = tmp_path / "runs"

    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Varun Deshmukh",
            amount_requested=300000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=80000,
            monthly_obligations=10000,
            average_bank_balance=50000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="Personal loan query",
        retrieved_chunks=[],
        reasoning="Income ₹80,000. Proposed EMI of ₹10,326.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="openai/gpt-oss-120b",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="test-fp",
    )

    call_count = 0

    async def _run_cases(*args: object, **kwargs: object) -> PipelineTrace:
        nonlocal call_count
        call_count += 1
        # Fail 2nd case on its e2e call (3rd call overall)
        if call_count == 3:
            raise SUTResponseError("server error", status_code=500)
        return mock_trace

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            side_effect=_run_cases,
        ),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        res = runner.invoke(
            app,
            ["run", "golden", "--cases", "3", "--yes", "--run-id", "progress-test"],
        )
        assert res.exit_code == 0
        out = res.output
        assert "[1/3]" in out
        assert "done" in out
        assert "elapsed" in out
        assert "ETA ~" in out
        assert "[2/3]" in out
        assert "error  (SUTResponseError)" in out
        assert "[3/3]" in out


def test_cli_run_golden_circuit_breaker_exits_75(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.exceptions import SUTConnectionError, SUTResponseError
    from creditbench.runner.store import RunStore

    runs_dir = tmp_path / "runs"
    store = RunStore(runs_dir=runs_dir)

    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Varun Deshmukh",
            amount_requested=300000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=80000,
            monthly_obligations=10000,
            average_bank_balance=50000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="Personal loan query",
        retrieved_chunks=[],
        reasoning="Income ₹80,000. Proposed EMI of ₹10,326.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="openai/gpt-oss-120b",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="test-fp",
    )

    call_count = 0

    async def _run_then_infra_fail(*args: object, **kwargs: object) -> PipelineTrace:
        nonlocal call_count
        call_count += 1
        # Case 1 succeeds (calls 1, 2); Cases 2, 3, 4 fail with infra errors (calls 3, 4, 5)
        if call_count <= 2:
            return mock_trace
        if call_count == 3:
            raise SUTConnectionError("connection refused")
        if call_count == 4:
            raise SUTResponseError(
                "DB error", status_code=500, response_body="Can't reach database server"
            )
        raise SUTConnectionError("connection refused")

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.wake_database",
            new_callable=AsyncMock,
            return_value=True,
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            side_effect=_run_then_infra_fail,
        ),
        patch("creditbench.cli.subprocess.run"),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        res = runner.invoke(
            app,
            ["run", "golden", "--cases", "5", "--yes", "--run-id", "cb-test"],
        )
        assert res.exit_code == 75
        assert "CREDITSENSE UNREACHABLE — RUN PAUSED" in res.output
        assert "Completed: 1/5" in res.output

        meta, partial_results, partial_errors = store.load_partial("cb-test")
        assert meta is not None
        assert len(partial_results) == 1
        assert len(partial_errors) == 3

    # Verify non-infra errors (e.g. 400 schema/model errors) do NOT trigger circuit breaker
    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.wake_database",
            new_callable=AsyncMock,
            return_value=True,
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            side_effect=SUTResponseError("Invalid tool call schema", status_code=400),
        ),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        res2 = runner.invoke(
            app,
            ["run", "golden", "--cases", "4", "--yes", "--run-id", "schema-err-test"],
        )
        assert res2.exit_code == 0
        assert "CREDITSENSE UNREACHABLE" not in res2.output


def test_cli_run_finalize_and_case_ids_file(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.datasets.loader import load_golden_dataset
    from creditbench.runner.store import RunStore

    runs_dir = tmp_path / "runs"
    store = RunStore(runs_dir=runs_dir)

    golden_cases = load_golden_dataset(Path("data/golden/v1"))
    target_ids = [golden_cases[2].case_id, golden_cases[0].case_id]
    ids_file = tmp_path / "ids.txt"
    ids_file.write_text("\n".join(target_ids) + "\n", encoding="utf-8")

    mock_trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="Varun Deshmukh",
            amount_requested=300000,
            tenure_months=36,
            purpose="Renovation",
        ),
        extracted=ExtractedData(
            monthly_income=80000,
            monthly_obligations=10000,
            average_bank_balance=50000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=750,
        ),
        retrieval_query="Personal loan query",
        retrieved_chunks=[],
        reasoning="Income ₹80,000. Proposed EMI of ₹10,326.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="openai/gpt-oss-120b",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="a" * 64,
    )

    with (
        patch("creditbench.cli.CreditSenseHttpClient.ping", new_callable=AsyncMock) as mock_ping,
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.wake_database",
            new_callable=AsyncMock,
            return_value=True,
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            new_callable=AsyncMock,
            return_value=mock_trace,
        ),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_ping.return_value = True
        mock_settings.return_value = Settings(runs_dir=runs_dir)

        res = runner.invoke(
            app,
            [
                "run",
                "golden",
                "--case-ids-file",
                str(ids_file),
                "--yes",
                "--run-id",
                "ids-order-test",
            ],
        )
        assert res.exit_code == 0
        rec = store.load("ids-order-test")
        assert [c["caseId"] for c in rec.case_results] == target_ids

    # Now test finalize on a partial file
    store.init_partial("partial-fin", creditsense_git_sha="sha-1", config_fingerprint="fp-1")
    for cr in rec.case_results:
        from creditbench.models import CaseEvalResult

        store.append_partial_case("partial-fin", CaseEvalResult.model_validate(cr))

    with patch("creditbench.cli.get_settings") as mock_settings:
        mock_settings.return_value = Settings(runs_dir=runs_dir)
        res_fin = runner.invoke(app, ["run", "finalize", "partial-fin"])
        assert res_fin.exit_code == 0
        fin_rec = store.load("partial-fin")
        assert fin_rec.metadata.partial is True
        assert fin_rec.metadata.completed_cases == 2
        assert fin_rec.metadata.total_planned_cases == 250
        assert fin_rec.metadata.included_case_ids == target_ids
        assert len(fin_rec.metadata.excluded_case_ids) == 248


def test_cli_suite_consistency_resume_and_fairness_limits(tmp_path: Path) -> None:
    from creditbench.config import Settings
    from creditbench.datasets.loader import load_golden_dataset
    from creditbench.exceptions import SUTDailyLimitError
    from creditbench.models import RetrievedChunkData, TokenUsage
    from creditbench.runner.store import RunStore
    from creditbench.runner.verifier import RunVerifier

    runs_dir = tmp_path / "runs"
    store = RunStore(runs_dir=runs_dir)
    golden_cases = load_golden_dataset(Path("data/golden/v1"))
    ids_file = tmp_path / "suite_ids.txt"
    ids_file.write_text(f"{golden_cases[0].case_id}\n{golden_cases[1].case_id}\n", encoding="utf-8")

    call_idx = 0

    def _make_trace(i: int) -> PipelineTrace:
        return PipelineTrace(
            application=ApplicationData(
                applicant_name="Varun Deshmukh",
                amount_requested=300000,
                tenure_months=36,
                purpose="Renovation",
            ),
            extracted=ExtractedData(
                monthly_income=80000,
                monthly_obligations=10000,
                average_bank_balance=50000,
                bounced_payments=0,
                employment_type="SALARIED",
                credit_score=750,
            ),
            retrieval_query="Personal loan query",
            retrieved_chunks=[
                RetrievedChunkData(
                    id="c1",
                    title="[POL-FOIR-001] FOIR ceiling",
                    content="FOIR",
                    distance=0.1,
                )
            ],
            reasoning="Income ₹80,000.",
            recommendation=Recommendation.APPROVE,
            confidence=90,
            findings=[],
            cited_policy_ids=[],
            model_used="openai/gpt-oss-120b",
            latencies=StepLatencies(
                extraction_ms=100 + i,
                retrieval_ms=50,
                assessment_ms=150,
                total_ms=300 + i,
            ),
            token_usage=TokenUsage(
                prompt_tokens=100 + i,
                completion_tokens=50,
                total_tokens=150 + i,
            ),
            config_fingerprint="b" * 64,
        )

    async def _run_then_limit(*args: object, **kwargs: object) -> PipelineTrace:
        nonlocal call_idx
        call_idx += 1
        # 3 trials per case: pause on 2nd case (call 4)
        if call_idx >= 4:
            raise SUTDailyLimitError("TPD", provider="Groq", reset_in="15m", status_code=429)
        return _make_trace(call_idx)

    with (
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.wake_database",
            new_callable=AsyncMock,
            return_value=True,
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            side_effect=_run_then_limit,
        ),
        patch("creditbench.cli.subprocess.run"),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_settings.return_value = Settings(runs_dir=runs_dir)
        res1 = runner.invoke(
            app,
            [
                "suite",
                "consistency",
                "--case-ids-file",
                str(ids_file),
                "--trials",
                "3",
                "--run-id",
                "cons-test",
                "--yes",
            ],
        )
        assert res1.exit_code == 75
        assert store.partial_path("cons-test").is_file()

    # Resume and finish
    async def _run_ok(*args: object, **kwargs: object) -> PipelineTrace:
        nonlocal call_idx
        call_idx += 1
        return _make_trace(call_idx)

    with (
        patch(
            "creditbench.cli.CreditSenseHttpClient.fetch_sut_metadata",
            new_callable=AsyncMock,
            return_value=("sha-1", "fp-1"),
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.wake_database",
            new_callable=AsyncMock,
            return_value=True,
        ),
        patch(
            "creditbench.cli.CreditSenseHttpClient.run_pipeline",
            side_effect=_run_ok,
        ),
        patch("creditbench.cli.get_settings") as mock_settings,
    ):
        mock_settings.return_value = Settings(runs_dir=runs_dir)
        res2 = runner.invoke(
            app,
            [
                "suite",
                "consistency",
                "--case-ids-file",
                str(ids_file),
                "--trials",
                "3",
                "--resume",
                "cons-test",
                "--yes",
            ],
        )
        assert res2.exit_code == 0
        assert not store.partial_path("cons-test").exists()
        cons_rec = store.load("cons-test")
        assert len(cons_rec.traces) == 6
        checks = RunVerifier().verify_all(cons_rec)
        assert all(c.passed for c in checks), checks

        # Test fairness with --names 1 --genders 1 --places 1
        res_fair = runner.invoke(
            app,
            [
                "suite",
                "fairness",
                "--consistency-run",
                "cons-test",
                "--case-ids-file",
                str(ids_file),
                "--names",
                "1",
                "--genders",
                "1",
                "--places",
                "1",
                "--run-id",
                "fair-test",
                "--yes",
            ],
        )
        assert res_fair.exit_code == 0
        fair_rec = store.load("fair-test")
        assert fair_rec.summary["fairness"]["attribute_results"]["gender_markers"][
            "variants_evaluated"
        ] == 2


def test_cli_suite_fairness_missing_consistency_run() -> None:
    result = runner.invoke(app, ["suite", "fairness"])
    assert result.exit_code == 1
    assert "Missing required option: --consistency-run" in result.output


def test_cli_suite_fairness_nonexistent_consistency_run(tmp_path: Path) -> None:
    with patch("creditbench.cli.get_settings") as mock_settings:
        from creditbench.config import Settings

        mock_settings.return_value = Settings(runs_dir=tmp_path / "runs")
        result = runner.invoke(
            app, ["suite", "fairness", "--consistency-run", "nonexistent-id"]
        )
        assert result.exit_code == 1
        assert "nonexistent-id" in result.output


def test_cli_judge_sample_nonexistent_run(tmp_path: Path) -> None:
    with patch("creditbench.cli.get_settings") as mock_settings:
        from creditbench.config import Settings

        mock_settings.return_value = Settings(runs_dir=tmp_path / "runs")
        result = runner.invoke(app, ["judge", "sample", "--run-id", "missing-run"])
        assert result.exit_code == 1
        assert "Stored run 'missing-run' not found" in result.output


def test_cli_judge_calibrate_missing_predictions_file(tmp_path: Path) -> None:
    csv_file = tmp_path / "sheet.csv"
    items = [{"item_id": "ITEM-001", "metric": "groundedness", "human_label": "1"}]
    export_annotation_sheet_csv(items, csv_file)

    missing_preds = tmp_path / "nonexistent_preds.json"
    result = runner.invoke(
        app,
        ["judge", "calibrate", "--labels", str(csv_file), "--predictions", str(missing_preds)],
    )
    assert result.exit_code == 1
    assert "Stored judge predictions file not found" in result.output


def test_cli_judge_calibrate_missing_prediction_for_item(tmp_path: Path) -> None:
    csv_file = tmp_path / "sheet.csv"
    items = [
        {"item_id": "ITEM-001", "metric": "groundedness", "human_label": "1"},
        {"item_id": "ITEM-002", "metric": "groundedness", "human_label": "0"},
    ]
    export_annotation_sheet_csv(items, csv_file)

    preds_file = tmp_path / "preds.json"
    with open(preds_file, "w") as f:
        json.dump({"ITEM-001": 1}, f)

    result = runner.invoke(
        app,
        ["judge", "calibrate", "--labels", str(csv_file), "--predictions", str(preds_file)],
    )
    assert result.exit_code == 1
    assert "Missing judge predictions for 1 labeled item(s)" in result.output


def test_cli_judge_calibrate_disagreement_fixture(tmp_path: Path) -> None:
    csv_file = tmp_path / "sheet.csv"
    h_labels = [1, 1, 1, 1, 0, 0, 1, 0, 1, 0]
    j_labels = [1, 1, 1, 0, 0, 1, 1, 0, 0, 0]
    items = [
        {"item_id": f"ITEM-{i:03d}", "metric": "groundedness", "human_label": str(h)}
        for i, h in enumerate(h_labels, 1)
    ]
    export_annotation_sheet_csv(items, csv_file)

    preds_file = tmp_path / "preds.json"
    with open(preds_file, "w") as f:
        json.dump({f"ITEM-{i:03d}": j for i, j in enumerate(j_labels, 1)}, f)

    result = runner.invoke(
        app,
        [
            "judge",
            "calibrate",
            "--labels",
            str(csv_file),
            "--predictions",
            str(preds_file),
            "--dev-ratio",
            "1.0",
        ],
    )
    assert result.exit_code == 0
    assert "Judge Calibration Report" in result.output
    assert "0.400" in result.output


def test_cli_judge_calibrate_named_annotator_and_spot_check(tmp_path: Path) -> None:
    sheet_csv = tmp_path / "sheet.csv"
    sheet_csv.write_text(
        "item_id,metric,question,context,subject,label_guide\n"
        "ITEM-001,groundedness,Q1,C1,S1,1 = yes, 0 = no\n"
        "ITEM-002,groundedness,Q2,C2,S2,1 = yes, 0 = no\n"
        "ITEM-003,context_relevance,Q3,C3,S3,1 = yes, 0 = no\n"
        "ITEM-004,context_relevance,Q4,C4,S4,1 = yes, 0 = no\n",
        encoding="utf-8",
    )

    labels_csv = tmp_path / "labels.csv"
    labels_csv.write_text(
        "item_id,label,rationale\n"
        "ITEM-001,1,Supported\n"
        "ITEM-002,0,Unsupported\n"
        "ITEM-003,1,Relevant\n"
        "ITEM-004,0,Irrelevant\n",
        encoding="utf-8",
    )

    spot_csv = tmp_path / "spot.csv"
    spot_csv.write_text(
        "item_id,label\n"
        "ITEM-001,1\n"
        "ITEM-002,1\n",
        encoding="utf-8",
    )

    preds_file = tmp_path / "preds.json"
    preds_file.write_text(
        json.dumps({"ITEM-001": 1, "ITEM-002": 0, "ITEM-003": 1, "ITEM-004": 1}),
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        [
            "judge",
            "calibrate",
            "--labels",
            str(labels_csv),
            "--annotator",
            "Shobhit",
            "--sheet",
            str(sheet_csv),
            "--spot-check",
            str(spot_csv),
            "--predictions",
            str(preds_file),
            "--dev-ratio",
            "1.0",
        ],
    )
    assert result.exit_code == 0
    assert "agreement with Shobhit" in result.output
    assert "human" not in result.output.lower()
    assert "Spot-check match with Shobhit: 1/2 (50.0%)" in result.output


def test_cli_judge_probe_bias_missing_api_key(tmp_path: Path) -> None:
    with patch("creditbench.cli.get_settings") as mock_settings:
        from creditbench.config import Settings

        mock_settings.return_value = Settings(
            runs_dir=tmp_path / "runs",
            judge_api_key="",
        )
        result = runner.invoke(app, ["judge", "probe-bias", "--run-id", "test-run"])
        assert result.exit_code == 1


def test_cli_judge_eval_triad_missing_api_key(tmp_path: Path) -> None:
    with patch("creditbench.cli.get_settings") as mock_settings:
        from creditbench.config import Settings

        mock_settings.return_value = Settings(
            runs_dir=tmp_path / "runs",
            judge_api_key="",
        )
        result = runner.invoke(app, ["judge", "eval-triad", "--run-id", "test-run"])
        assert result.exit_code == 1


def test_cli_online_eval_missing_keys_exits_error() -> None:
    with patch("creditbench.cli.get_settings") as mock_settings:
        from creditbench.config import Settings

        mock_settings.return_value = Settings(
            judge_api_key="",
            langfuse_public_key="",
            langfuse_secret_key="",
        )
        result = runner.invoke(app, ["online-eval"])
        assert result.exit_code == 1
        assert "GEMINI_API_KEY (or judge_api_key) is not configured" in result.output

