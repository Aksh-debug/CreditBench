"""Run store for persisting reproducible benchmark runs."""

import json
import subprocess
from pathlib import Path

import structlog

from creditbench.config import get_settings
from creditbench.exceptions import RunStoreError
from creditbench.models import RunRecord

logger = structlog.get_logger(__name__)


def get_git_sha(repo_path: Path | None = None) -> str:
    """Read the current git commit SHA from a directory."""
    path = (repo_path or Path.cwd()).resolve()
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=path,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        return res.stdout.strip()
    except Exception as e:
        logger.debug("git_sha_lookup_failed", path=str(path), error=str(e))
        return "unknown"


class RunStore:
    """Manages reading and writing benchmark RunRecords on disk."""

    def __init__(self, runs_dir: Path | None = None) -> None:
        self.runs_dir = runs_dir or get_settings().runs_dir

    def save(
        self,
        record: RunRecord,
        report_markdown: str | None = None,
        report_html: str | None = None,
    ) -> Path:
        """Save a RunRecord as JSON and optional reports in the runs directory."""
        try:
            self.runs_dir.mkdir(parents=True, exist_ok=True)
            # Create subfolder for run if saving with report, or flat file
            run_id = record.metadata.run_id
            target_dir = self.runs_dir / run_id
            target_dir.mkdir(parents=True, exist_ok=True)

            file_path = target_dir / "run.json"
            data = record.model_dump(by_alias=True, mode="json")
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            # Also save legacy flat file for backward compatibility with existing tests
            flat_path = self.runs_dir / f"{run_id}.json"
            with open(flat_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            if report_markdown is not None:
                report_path = target_dir / "report.md"
                with open(report_path, "w", encoding="utf-8") as f:
                    f.write(report_markdown)

            if report_html is not None:
                html_path = target_dir / "report.html"
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(report_html)

            return_path = (
                file_path if (report_markdown is not None or report_html is not None) else flat_path
            )
            logger.info("run_saved", run_id=run_id, path=str(return_path))
            return return_path
        except Exception as e:
            raise RunStoreError(f"Failed to persist run {record.metadata.run_id}: {e}") from e

    def load(self, run_id: str) -> RunRecord:
        """Load a persisted RunRecord from disk."""
        candidate_paths = [
            Path(run_id),
            Path(run_id) / "run.json",
            self.runs_dir / run_id / "run.json",
            self.runs_dir / f"{run_id}.json",
            Path("baselines") / run_id / "run.json",
            Path("baselines") / f"{run_id}.json",
        ]
        target_path = None
        for p in candidate_paths:
            if p.is_file():
                target_path = p
                break

        if target_path is None:
            raise RunStoreError(f"Run file not found for identifier or path: '{run_id}'")

        try:
            with open(target_path, encoding="utf-8") as f:
                data = json.load(f)
            return RunRecord.model_validate(data)
        except Exception as e:
            raise RunStoreError(f"Failed loading run {run_id}: {e}") from e

    def list_runs(self) -> list[str]:
        """List all run IDs found in the runs directory."""
        if not self.runs_dir.exists():
            return []
        return sorted([p.stem for p in self.runs_dir.glob("*.json")])
