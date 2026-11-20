"""Unit tests for run authenticity verification (REPAIR 9)."""

from pathlib import Path

from typer.testing import CliRunner

from creditbench.cli import app
from creditbench.models import (
    ApplicationData,
    ExtractedData,
    PipelineTrace,
    Recommendation,
    RetrievedChunkData,
    RunMetadata,
    RunRecord,
    StepLatencies,
    TokenUsage,
)
from creditbench.runner.store import RunStore
from creditbench.runner.verifier import RunVerifier

runner = CliRunner()

VALID_HEX_64 = "a" * 64
POLICY_PATH = Path("data/policy/unsecured_credit_policy.json")


def _make_sample_trace(
    idx: int,
    config_fingerprint: str = VALID_HEX_64,
    extraction_ms: int = 100,
    retrieval_ms: int = 50,
    assessment_ms: int = 150,
    total_ms: int = 300,
    prompt_tokens: int = 200,
    completion_tokens: int = 100,
    total_tokens: int = 300,
    chunk_id: str = "POL-RATE-001",
    chunk_title: str = "Standard interest rate and EMI computation",
) -> PipelineTrace:
    return PipelineTrace(
        application=ApplicationData(
            applicant_name=f"Applicant {idx}",
            amount_requested=300000,
            tenure_months=24,
            purpose="Debt Consolidation",
        ),
        extracted=ExtractedData(monthly_income=75000),
        retrieval_query="unsecured loan policy",
        retrieved_chunks=[
            RetrievedChunkData(
                id=chunk_id,
                title=chunk_title,
                content="Standard interest rate clause",
                distance=0.1,
            )
        ],
        reasoning=f"Applicant {idx} passes FOIR checks.",
        recommendation=Recommendation.APPROVE,
        confidence=90,
        findings=[],
        cited_policy_ids=[chunk_id],
        model_used="test-llm",
        latencies=StepLatencies(
            extraction_ms=extraction_ms,
            retrieval_ms=retrieval_ms,
            assessment_ms=assessment_ms,
            total_ms=total_ms,
        ),
        token_usage=TokenUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
        ),
        config_fingerprint=config_fingerprint,
    )


def test_verify_run_accepts_varied_fixture(tmp_path: Path) -> None:
    """Proves verify-run passes all 5 checks on an authentic run with varied latencies."""
    traces = [
        _make_sample_trace(
            idx=i,
            extraction_ms=100 + i * 15,
            retrieval_ms=50 + i * 5,
            assessment_ms=150 + i * 20,
            total_ms=300 + i * 40,
            prompt_tokens=200 + i * 10,
            completion_tokens=100 + i * 5,
            total_tokens=300 + i * 15,
        )
        for i in range(10)
    ]
    record = RunRecord(
        metadata=RunMetadata(
            run_id="run-varied",
            total_cases=10,
            config_fingerprint=VALID_HEX_64,
        ),
        traces=traces,
    )

    verifier = RunVerifier(policy_path=POLICY_PATH)
    results = verifier.verify_all(record)
    assert all(r.passed for r in results)

    # CLI test
    store = RunStore(runs_dir=tmp_path / "runs")
    store.save(record)

    with patch_runs_dir(tmp_path / "runs"):
        res = runner.invoke(app, ["verify-run", "run-varied"])
        assert res.exit_code == 0
        assert "VERIFIED" in res.output
        assert "PASS" in res.output


def test_verify_run_rejects_identical_latencies(tmp_path: Path) -> None:
    """Proves verify-run rejects a run where latencies are identical across > 20% of traces."""
    # 10 traces: 5 traces have identical latencies (50% > 20% ceiling)
    traces = []
    for i in range(10):
        # First 5 traces share identical latencies
        if i < 5:
            lat = (100, 50, 150, 300)
        else:
            lat = (100 + i * 10, 50 + i * 5, 150 + i * 10, 300 + i * 25)

        traces.append(
            _make_sample_trace(
                idx=i,
                extraction_ms=lat[0],
                retrieval_ms=lat[1],
                assessment_ms=lat[2],
                total_ms=lat[3],
                prompt_tokens=200 + i * 10,
                completion_tokens=100 + i * 5,
                total_tokens=300 + i * 15,
            )
        )

    record = RunRecord(
        metadata=RunMetadata(
            run_id="run-identical-lat",
            total_cases=10,
            config_fingerprint=VALID_HEX_64,
        ),
        traces=traces,
    )

    verifier = RunVerifier(policy_path=POLICY_PATH)
    res_lat = verifier.verify_latencies(record)
    assert res_lat.passed is False
    assert "exceeds 20% ceiling" in res_lat.detail

    # CLI test
    store = RunStore(runs_dir=tmp_path / "runs")
    store.save(record)

    with patch_runs_dir(tmp_path / "runs"):
        res = runner.invoke(app, ["verify-run", "run-identical-lat"])
        assert res.exit_code == 1
        assert "FAIL" in res.output
        assert "REJECTED" in res.output


def test_verify_run_rejects_invalid_config_fingerprint() -> None:
    """Proves verify-run rejects traces with non-64-character hex configFingerprints."""
    # Case 1: Typed string like "unmodified-baseline"
    traces = [
        _make_sample_trace(idx=i, config_fingerprint="unmodified-baseline")
        for i in range(5)
    ]
    record = RunRecord(
        metadata=RunMetadata(run_id="run-invalid-fp", total_cases=5),
        traces=traces,
    )
    verifier = RunVerifier(policy_path=POLICY_PATH)
    res_fp = verifier.verify_config_fingerprint(record)
    assert res_fp.passed is False
    assert "invalid 64-character hex fingerprint" in res_fp.detail

    # Case 2: Hex string but wrong length (32 chars)
    traces_short = [
        _make_sample_trace(idx=i, config_fingerprint="a" * 32) for i in range(5)
    ]
    rec_short = RunRecord(
        metadata=RunMetadata(run_id="run-short-fp", total_cases=5),
        traces=traces_short,
    )
    res_short = verifier.verify_config_fingerprint(rec_short)
    assert res_short.passed is False


def test_verify_run_rejects_missing_or_mismatched_policy_chunk() -> None:
    """Proves verify-run rejects traces referencing missing or mismatched policy chunks."""
    # Unknown chunk ID
    trace_unknown = _make_sample_trace(idx=1, chunk_id="POL-FAKE-999")
    rec_unknown = RunRecord(
        metadata=RunMetadata(run_id="run-unknown-chunk", total_cases=1),
        traces=[trace_unknown],
    )
    verifier = RunVerifier(policy_path=POLICY_PATH)
    res_chunk = verifier.verify_policy_chunks(rec_unknown)
    assert res_chunk.passed is False
    assert "unknown chunk ID 'POL-FAKE-999'" in res_chunk.detail

    # Title mismatch
    trace_mismatch = _make_sample_trace(
        idx=1,
        chunk_id="POL-RATE-001",
        chunk_title="Completely fabricated title",
    )
    rec_mismatch = RunRecord(
        metadata=RunMetadata(run_id="run-title-mismatch", total_cases=1),
        traces=[trace_mismatch],
    )
    res_title = verifier.verify_policy_chunks(rec_mismatch)
    assert res_title.passed is False
    assert "title mismatch" in res_title.detail


def test_verify_run_rejects_identical_token_usage() -> None:
    """Proves verify-run rejects runs with identical token usage across all traces."""
    # 5 traces with identical token counts
    traces = [
        _make_sample_trace(
            idx=i,
            prompt_tokens=250,
            completion_tokens=120,
            total_tokens=370,
        )
        for i in range(5)
    ]
    record = RunRecord(
        metadata=RunMetadata(run_id="run-identical-tokens", total_cases=5),
        traces=traces,
    )
    verifier = RunVerifier(policy_path=POLICY_PATH)
    res_tokens = verifier.verify_token_usage(record)
    assert res_tokens.passed is False
    assert "identical across all 5 traces" in res_tokens.detail


def test_verify_run_rejects_mismatched_trace_count() -> None:
    """Proves verify-run rejects runs where trace count does not match metadata."""
    traces = [_make_sample_trace(idx=i) for i in range(4)]
    record = RunRecord(
        metadata=RunMetadata(run_id="run-mismatched-count", total_cases=10),
        traces=traces,
    )
    verifier = RunVerifier(policy_path=POLICY_PATH)
    res_count = verifier.verify_trace_count(record)
    assert res_count.passed is False
    assert "Trace count (4) differs from metadata total_cases (10)" in res_count.detail


def test_cli_verify_run_nonexistent_run(tmp_path: Path) -> None:
    """Proves verify-run CLI exits 1 when run ID does not exist."""
    with patch_runs_dir(tmp_path / "runs"):
        res = runner.invoke(app, ["verify-run", "nonexistent-run-123"])
        assert res.exit_code == 1
        assert "not found" in res.output


def test_verify_run_accepts_bracketed_prefix_chunk_from_debug_run() -> None:
    """Proves verify-run accepts chunks with database cuid IDs and bracketed clause prefix."""
    trace = _make_sample_trace(
        idx=0,
        chunk_id="cmwhzf80o0002ogbnjyllubjh",
        chunk_title="[POL-FOIR-002] FOIR / debt-to-income ceiling for self-employed applicants",
    )
    record = RunRecord(
        metadata=RunMetadata(run_id="run-debug-2-shape", total_cases=1),
        traces=[trace],
    )
    verifier = RunVerifier(policy_path=POLICY_PATH)
    res = verifier.verify_policy_chunks(record)
    assert res.passed is True
    assert "map to known policy clauses" in res.detail


def test_verify_run_rejects_unmapped_retrieved_chunk() -> None:
    """Proves verify-run rejects traces with retrieved chunks that fail to map."""
    trace = _make_sample_trace(
        idx=0,
        chunk_id="cmwhzf80o0002ogbnjyllubjh",
        chunk_title="Fabricated Chunk Title With No Matching Policy Clause",
    )
    record = RunRecord(
        metadata=RunMetadata(run_id="run-unmapped-chunk", total_cases=1),
        traces=[trace],
    )
    verifier = RunVerifier(policy_path=POLICY_PATH)
    res = verifier.verify_policy_chunks(record)
    assert res.passed is False
    assert "does not map to a known clause ID" in res.detail


def patch_runs_dir(runs_dir: Path):  # type: ignore[no-untyped-def]
    from unittest.mock import patch

    from creditbench.config import Settings

    return patch(
        "creditbench.cli.get_settings",
        return_value=Settings(runs_dir=runs_dir),
    )
