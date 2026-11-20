"""Unit tests for policy reference mapping and resolution."""

from pathlib import Path

import pytest

from creditbench.exceptions import CreditBenchError
from creditbench.models import RetrievedChunkData
from creditbench.policy import (
    DEFAULT_POLICY_PATH,
    PROJECT_ROOT,
    load_policy_reference_map,
    map_chunk_to_clause_id,
)


def test_policy_missing_file_raises_creditbench_error(tmp_path: Path) -> None:
    missing_path = tmp_path / "nonexistent_policy.json"
    with pytest.raises(CreditBenchError, match="Policy reference file not found"):
        load_policy_reference_map(missing_path)


def test_policy_unreadable_file_raises_creditbench_error(tmp_path: Path) -> None:
    corrupted_path = tmp_path / "corrupted_policy.json"
    corrupted_path.write_text("{invalid json:", encoding="utf-8")
    with pytest.raises(CreditBenchError, match="Failed to read policy reference file"):
        load_policy_reference_map(corrupted_path)


def test_default_policy_path_resolves_to_project_root(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Change current working directory to a different folder
    monkeypatch.chdir(tmp_path)
    assert DEFAULT_POLICY_PATH == PROJECT_ROOT / "data" / "policy" / "unsecured_credit_policy.json"
    clause_to_title, title_to_clause = load_policy_reference_map()
    assert len(clause_to_title) > 0
    assert "POL-RATE-001" in clause_to_title


def test_map_chunk_to_clause_id_bracketed_prefix() -> None:
    chunk = RetrievedChunkData(
        id="cuid123",
        title="[POL-RATE-001] Standard interest rate and EMI computation",
        content="...",
        distance=0.1,
    )
    assert map_chunk_to_clause_id(chunk) == "POL-RATE-001"


def test_map_chunk_to_clause_id_title_fallback() -> None:
    chunk = RetrievedChunkData(
        id="cuid456",
        title="Standard interest rate and EMI computation",
        content="...",
        distance=0.1,
    )
    assert map_chunk_to_clause_id(chunk) == "POL-RATE-001"


def test_map_chunk_to_clause_id_unmapped() -> None:
    chunk = RetrievedChunkData(
        id="cuid789",
        title="Fabricated Unrelated Clause",
        content="...",
        distance=0.1,
    )
    assert map_chunk_to_clause_id(chunk) is None
