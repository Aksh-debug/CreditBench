"""Run store for persisting reproducible benchmark runs."""

import json
import subprocess
from pathlib import Path

import structlog

from creditbench.config import get_settings
from creditbench.exceptions import RunStoreError
from creditbench.models import RunRecord

logger = structlog.get_logger(__name__)


def get_git_sha(repo_path: Path) -> str:
    """Read the current git commit SHA from a directory."""
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        return res.stdout.strip()
    except Exception as e:
        logger.debug("git_sha_lookup_failed", path=str(repo_path), error=str(e))
        return "unknown"


class RunStore:
    """Manages reading and writing benchmark RunRecords on disk."""

    def __init__(self, runs_dir: Path | None = None) -> None:
        self.runs_dir = runs_dir or get_settings().runs_dir

    def save(self, record: RunRecord) -> Path:
        """Save a RunRecord as JSON in the runs directory."""
        try:
            self.runs_dir.mkdir(parents=True, exist_ok=True)
            file_path = self.runs_dir / f"{record.metadata.run_id}.json"
            data = record.model_dump(by_alias=True, mode="json")
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            logger.info("run_saved", run_id=record.metadata.run_id, path=str(file_path))
            return file_path
        except Exception as e:
            raise RunStoreError(f"Failed to persist run {record.metadata.run_id}: {e}") from e

    def load(self, run_id: str) -> RunRecord:
        """Load a persisted RunRecord from disk."""
        file_path = self.runs_dir / f"{run_id}.json"
        if not file_path.exists():
            raise RunStoreError(f"Run file not found: {file_path}")
        try:
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)
            return RunRecord.model_validate(data)
        except Exception as e:
            raise RunStoreError(f"Failed loading run {run_id}: {e}") from e

    def list_runs(self) -> list[str]:
        """List all run IDs found in the runs directory."""
        if not self.runs_dir.exists():
            return []
        return sorted([p.stem for p in self.runs_dir.glob("*.json")])
