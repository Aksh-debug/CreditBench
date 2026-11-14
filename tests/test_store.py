"""Tests for RunStore."""

from pathlib import Path

import pytest

from creditbench.exceptions import RunStoreError
from creditbench.models import (
    ApplicationData,
    ExtractedData,
    PipelineTrace,
    Recommendation,
    RunMetadata,
    RunRecord,
    StepLatencies,
)
from creditbench.runner.store import RunStore, get_git_sha


@pytest.fixture
def sample_record() -> RunRecord:
    trace = PipelineTrace(
        application=ApplicationData(
            applicant_name="User",
            amount_requested=100000,
            tenure_months=12,
            purpose="Home",
        ),
        extracted=ExtractedData(monthly_income=50000),
        retrieval_query="query",
        retrieved_chunks=[],
        reasoning="Good",
        recommendation=Recommendation.APPROVE,
        confidence=95,
        findings=[],
        cited_policy_ids=[],
        model_used="test-model",
        latencies=StepLatencies(extraction_ms=10, retrieval_ms=10, assessment_ms=20, total_ms=40),
        config_fingerprint="fp-123",
    )
    return RunRecord(
        metadata=RunMetadata(run_id="run-001", total_cases=1, passed_cases=1),
        traces=[trace],
    )


def test_save_and_load_run(tmp_path: Path, sample_record: RunRecord) -> None:
    store = RunStore(runs_dir=tmp_path)
    file_path = store.save(sample_record)

    assert file_path.exists()
    assert file_path.name == "run-001.json"

    loaded = store.load("run-001")
    assert loaded.metadata.run_id == "run-001"
    assert len(loaded.traces) == 1
    assert loaded.traces[0].recommendation == Recommendation.APPROVE


def test_load_nonexistent_run_raises_error(tmp_path: Path) -> None:
    store = RunStore(runs_dir=tmp_path)
    with pytest.raises(RunStoreError):
        store.load("nonexistent")


def test_list_runs(tmp_path: Path, sample_record: RunRecord) -> None:
    store = RunStore(runs_dir=tmp_path)
    assert store.list_runs() == []

    store.save(sample_record)
    assert store.list_runs() == ["run-001"]


def test_get_git_sha(tmp_path: Path) -> None:
    # A path that is definitely not a git repo returns "unknown"
    sha = get_git_sha(tmp_path)
    assert sha == "unknown"
