"""Authenticity verification for benchmark run records."""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from creditbench.models import RunRecord

HEX_64_PATTERN = re.compile(r"^[0-9a-fA-F]{64}$")


@dataclass(frozen=True)
class CheckResult:
    """Outcome of a single run authenticity check."""

    name: str
    passed: bool
    detail: str


class RunVerifier:
    """Verifies authenticity and integrity of stored benchmark runs."""

    def __init__(self, policy_path: Path | None = None) -> None:
        self.policy_path = policy_path or Path("data/policy/unsecured_credit_policy.json")

    def verify_config_fingerprint(self, record: RunRecord) -> CheckResult:
        """Check 1: Every trace's configFingerprint must be a 64-character hex string."""
        if not record.traces:
            return CheckResult(
                name="Config Fingerprint (64-char hex)",
                passed=False,
                detail="Run has no traces to verify",
            )

        invalid_fps: list[str] = []
        for i, t in enumerate(record.traces):
            fp = t.config_fingerprint
            if not fp or not HEX_64_PATTERN.match(fp):
                invalid_fps.append(f"Trace {i}: '{fp}'")

        if invalid_fps:
            sample = invalid_fps[:2]
            return CheckResult(
                name="Config Fingerprint (64-char hex)",
                passed=False,
                detail=(
                    f"{len(invalid_fps)}/{len(record.traces)} trace(s) have invalid "
                    f"64-character hex fingerprint: {sample}"
                ),
            )

        return CheckResult(
            name="Config Fingerprint (64-char hex)",
            passed=True,
            detail=f"All {len(record.traces)} trace(s) have valid 64-character hex fingerprints",
        )

    def verify_latencies(
        self, record: RunRecord, max_identical_ratio: float = 0.20
    ) -> CheckResult:
        """Check 2: Latencies must not be identical across more than 20% of traces."""
        n = len(record.traces)
        if n == 0:
            return CheckResult(
                name="Latency Variance (<= 20% identical)",
                passed=False,
                detail="Run has no traces to evaluate latency variance",
            )
        if n == 1:
            return CheckResult(
                name="Latency Variance (<= 20% identical)",
                passed=True,
                detail="Single trace run (cannot assess duplicate ratio)",
            )

        latency_tuples = [
            (
                t.latencies.extraction_ms,
                t.latencies.retrieval_ms,
                t.latencies.assessment_ms,
                t.latencies.total_ms,
            )
            for t in record.traces
        ]
        counts = Counter(latency_tuples)
        max_count = max(counts.values())
        duplicate_ratio = max_count / n

        if duplicate_ratio > max_identical_ratio:
            most_common_lat, count = counts.most_common(1)[0]
            pct = duplicate_ratio * 100
            ceiling_pct = max_identical_ratio * 100
            return CheckResult(
                name="Latency Variance (<= 20% identical)",
                passed=False,
                detail=(
                    f"Identical latencies across {count}/{n} traces "
                    f"({pct:.1f}% exceeds {ceiling_pct:.0f}% ceiling): {most_common_lat}"
                ),
            )

        pct = duplicate_ratio * 100
        ceiling_pct = max_identical_ratio * 100
        return CheckResult(
            name="Latency Variance (<= 20% identical)",
            passed=True,
            detail=(
                f"Max identical latency ratio is {pct:.1f}% "
                f"(compliant with <= {ceiling_pct:.0f}% ceiling)"
            ),
        )

    def verify_policy_chunks(self, record: RunRecord) -> CheckResult:
        """Check 3: Any retrieved chunk id or title is missing from the policy file."""
        if not self.policy_path.exists():
            return CheckResult(
                name="Policy Chunk Integrity",
                passed=False,
                detail=f"Policy file not found at {self.policy_path}",
            )

        try:
            with open(self.policy_path, encoding="utf-8") as f:
                policy_data = json.load(f)
        except Exception as e:
            return CheckResult(
                name="Policy Chunk Integrity",
                passed=False,
                detail=f"Failed to read policy file {self.policy_path}: {e}",
            )

        valid_chunks: dict[str, str] = {}
        for item in policy_data:
            cid = str(item.get("clause_id") or item.get("id") or "")
            title = str(item.get("title") or "")
            if cid:
                valid_chunks[cid] = title

        mismatches: list[str] = []
        for t_idx, trace in enumerate(record.traces):
            for chunk in trace.retrieved_chunks:
                cid = chunk.id
                title = chunk.title
                if cid not in valid_chunks:
                    mismatches.append(f"Trace {t_idx}: unknown chunk ID '{cid}'")
                elif valid_chunks[cid] != title:
                    mismatches.append(
                        f"Trace {t_idx}: chunk '{cid}' title mismatch "
                        f"(expected '{valid_chunks[cid]}', got '{title}')"
                    )

        if mismatches:
            sample = mismatches[:2]
            return CheckResult(
                name="Policy Chunk Integrity",
                passed=False,
                detail=f"{len(mismatches)} invalid chunk(s) found in traces: {sample}",
            )

        return CheckResult(
            name="Policy Chunk Integrity",
            passed=True,
            detail="All retrieved chunk IDs and titles exist in and match the policy file",
        )

    def verify_token_usage(self, record: RunRecord) -> CheckResult:
        """Check 4: Token usage is identical across all traces."""
        n = len(record.traces)
        if n <= 1:
            return CheckResult(
                name="Token Usage Variance",
                passed=True,
                detail=f"Run has {n} trace(s) (variance check requires > 1 trace)",
            )

        token_signatures = [
            (
                t.token_usage.prompt_tokens,
                t.token_usage.completion_tokens,
                t.token_usage.total_tokens,
            )
            if t.token_usage is not None
            else None
            for t in record.traces
        ]

        unique_tokens = set(token_signatures)
        if len(unique_tokens) == 1:
            only_val = next(iter(unique_tokens))
            return CheckResult(
                name="Token Usage Variance",
                passed=False,
                detail=f"Token usage is identical across all {n} traces ({only_val})",
            )

        return CheckResult(
            name="Token Usage Variance",
            passed=True,
            detail=(
                f"Token usage varies across traces ({len(unique_tokens)} distinct "
                f"signature(s) across {n} traces)"
            ),
        )

    def verify_trace_count(self, record: RunRecord) -> CheckResult:
        """Check 5: Trace count differs from the metadata."""
        n_traces = len(record.traces)
        expected = record.metadata.total_cases

        if n_traces != expected:
            return CheckResult(
                name="Trace Count Alignment",
                passed=False,
                detail=(
                    f"Trace count ({n_traces}) differs from metadata total_cases ({expected})"
                ),
            )

        return CheckResult(
            name="Trace Count Alignment",
            passed=True,
            detail=f"Trace count ({n_traces}) matches metadata total_cases ({expected})",
        )

    def verify_all(self, record: RunRecord) -> list[CheckResult]:
        """Run all 5 authenticity checks."""
        return [
            self.verify_config_fingerprint(record),
            self.verify_latencies(record),
            self.verify_policy_chunks(record),
            self.verify_token_usage(record),
            self.verify_trace_count(record),
        ]
