"""Batched LLM judge runner with per-item caching, Pydantic validation, and fallback."""

from __future__ import annotations

import math
import random
from collections import Counter
from collections.abc import Callable
from typing import Any

import structlog
from pydantic import BaseModel

from creditbench.exceptions import SUTDailyLimitError, SUTResponseError
from creditbench.judge.client import JUDGE_PROMPT_VERSION, BaseCachedJudgeClient
from creditbench.judge.protocol import JudgeClient

logger = structlog.get_logger(__name__)

DEFAULT_BATCH_SIZE = 10

_BATCH_VERDICT_ARRAY_SCHEMA: dict[str, Any] = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "item_id": {"type": "string"},
            "is_pass": {"type": "boolean"},
            "reasoning": {"type": "string"},
        },
        "required": ["item_id", "is_pass", "reasoning"],
    },
}


class BatchJudgeItem(BaseModel):
    """A single evaluation item queued for batched judging."""

    item_id: str
    metric: str
    question: str
    context: str
    subject: str = ""


class BatchItemVerdict(BaseModel):
    """Structured verdict returned for one item in a batch."""

    item_id: str
    is_pass: bool
    reasoning: str


class SingleItemVerdict(BaseModel):
    """Structured verdict returned for a single-item fallback call."""

    is_pass: bool
    reasoning: str


def build_item_cache_content(item: BatchJudgeItem) -> str:
    """Build deterministic content string for per-item cache keys."""
    return (
        f"metric={item.metric}\n"
        f"question={item.question}\n"
        f"context={item.context}\n"
        f"subject={item.subject}"
    )


def build_single_item_prompt(item: BatchJudgeItem) -> str:
    """Build a single-item evaluation prompt."""
    subject_block = f"\nSubject:\n{item.subject}\n" if item.subject else ""
    return (
        f"You are an expert credit underwriting judge evaluating '{item.metric}'.\n\n"
        f"Question: {item.question}\n\n"
        f"Context:\n{item.context}\n"
        f"{subject_block}\n"
        f"Return is_pass=True for yes (1), or is_pass=False for no (0), "
        f"with concise reasoning."
    )


def build_batch_prompt(items: list[BatchJudgeItem]) -> str:
    """Build a batch evaluation prompt listing each item's id, question, and full context."""
    expected_ids = ", ".join(it.item_id for it in items)
    sections: list[str] = []
    for it in items:
        subject_block = f"\nSubject:\n{it.subject}" if it.subject else ""
        sections.append(
            f"--- ITEM {it.item_id} ---\n"
            f"Metric: {it.metric}\n"
            f"Question: {it.question}\n"
            f"Context:\n{it.context}"
            f"{subject_block}"
        )
    joined = "\n\n".join(sections)
    return (
        "You are an expert credit underwriting judge.\n"
        f"Evaluate each of the {len(items)} items below independently.\n"
        f"Return a JSON array of objects with fields: item_id, is_pass, reasoning.\n"
        f"You MUST return exactly one entry for each of these item_id values: [{expected_ids}].\n"
        "Do not omit, duplicate, or invent any item_id.\n"
        "Set is_pass=true for yes (1), or is_pass=false for no (0), with concise reasoning.\n\n"
        f"{joined}"
    )


def validate_batch_verdicts(
    raw_verdicts: list[BatchItemVerdict],
    expected_ids: list[str],
) -> tuple[dict[str, BatchItemVerdict], bool]:
    """Validate batch verdicts against expected IDs.

    Returns (valid_unique_verdicts, is_exact_match).
    Any missing, duplicated, or extra ID sets is_exact_match=False.
    """
    counts = Counter(v.item_id for v in raw_verdicts)
    expected_set = set(expected_ids)
    has_duplicates = any(c > 1 for c in counts.values())
    has_extra = any(vid not in expected_set for vid in counts)
    has_missing = any(eid not in counts for eid in expected_ids)
    is_exact = not (has_duplicates or has_extra or has_missing)

    valid_unique = {
        v.item_id: v
        for v in raw_verdicts
        if v.item_id in expected_set and counts[v.item_id] == 1
    }
    return valid_unique, is_exact


class BatchJudgeRunner:
    """Executes judge evaluations in shuffled batches with per-item caching and fallback."""

    def __init__(
        self,
        judge: JudgeClient,
        batch_size: int = DEFAULT_BATCH_SIZE,
        seed: int = 42,
        prompt_version: str = JUDGE_PROMPT_VERSION,
    ) -> None:
        self.judge = judge
        self.batch_size = max(1, batch_size)
        self.seed = seed
        self.prompt_version = prompt_version

    def _model_name(self) -> str:
        return str(getattr(self.judge, "model", "mock"))

    def _read_item_cache(self, item: BatchJudgeItem) -> BatchItemVerdict | None:
        if not isinstance(self.judge, BaseCachedJudgeClient):
            return None
        path = self.judge._get_cache_path(
            self._model_name(),
            build_item_cache_content(item),
            "BatchItemVerdict",
            prompt_version=self.prompt_version,
        )
        cached = self.judge._read_cache(path)
        if cached is None:
            return None
        try:
            verdict = SingleItemVerdict.model_validate(cached)
            return BatchItemVerdict(
                item_id=item.item_id,
                is_pass=verdict.is_pass,
                reasoning=verdict.reasoning,
            )
        except Exception:
            return None

    def _write_item_cache(self, item: BatchJudgeItem, verdict: BatchItemVerdict) -> None:
        if not isinstance(self.judge, BaseCachedJudgeClient):
            return
        path = self.judge._get_cache_path(
            self._model_name(),
            build_item_cache_content(item),
            "BatchItemVerdict",
            prompt_version=self.prompt_version,
        )
        self.judge._write_cache(
            path,
            {
                "is_pass": verdict.is_pass,
                "reasoning": verdict.reasoning,
                "judge_model": self._model_name(),
                "thinking_level": str(getattr(self.judge, "thinking_level", "minimal")),
                "prompt_version": self.prompt_version,
            },
        )

    def estimate_requests(self, items: list[BatchJudgeItem]) -> tuple[int, int, int]:
        """Return (cached_count, uncached_count, estimated_requests) for items."""
        cached_count = sum(1 for it in items if self._read_item_cache(it) is not None)
        uncached_count = len(items) - cached_count
        estimated = math.ceil(uncached_count / self.batch_size) if uncached_count > 0 else 0
        return cached_count, uncached_count, estimated

    async def _evaluate_single(self, item: BatchJudgeItem) -> BatchItemVerdict:
        """Evaluate a single item and cache its verdict."""
        prompt = build_single_item_prompt(item)
        out = await self.judge.evaluate_structured(prompt, SingleItemVerdict)
        verdict = BatchItemVerdict(
            item_id=item.item_id,
            is_pass=out.is_pass,
            reasoning=out.reasoning,
        )
        self._write_item_cache(item, verdict)
        return verdict

    async def _call_batch_once(
        self, batch: list[BatchJudgeItem]
    ) -> tuple[dict[str, BatchItemVerdict], bool]:
        """Execute one batch request and validate IDs; caches any valid unique verdicts."""
        item_by_id = {it.item_id: it for it in batch}
        expected_ids = [it.item_id for it in batch]
        try:
            raw = await self.judge.evaluate_structured_array(
                build_batch_prompt(batch),
                _BATCH_VERDICT_ARRAY_SCHEMA,
                BatchItemVerdict,
            )
        except SUTDailyLimitError:
            raise
        except SUTResponseError as exc:
            logger.warning("judge.batch_parse_error", error=str(exc), batch_size=len(batch))
            return {}, False

        valid_unique, is_exact = validate_batch_verdicts(raw, expected_ids)
        for vid, verdict in valid_unique.items():
            self._write_item_cache(item_by_id[vid], verdict)
        return valid_unique, is_exact

    async def _run_batch_with_fallback(
        self, batch: list[BatchJudgeItem]
    ) -> dict[str, BatchItemVerdict]:
        """Run a batch, retry once on ID mismatch/parse error, then single-item fallback."""
        if len(batch) == 1:
            v = await self._evaluate_single(batch[0])
            return {v.item_id: v}

        resolved, is_exact = await self._call_batch_once(batch)
        if not is_exact:
            remaining = [it for it in batch if it.item_id not in resolved]
            if remaining:
                logger.info(
                    "judge.batch_retry",
                    expected=len(batch),
                    resolved=len(resolved),
                    remaining=len(remaining),
                )
                retry_resolved, _ = await self._call_batch_once(remaining)
                resolved.update(retry_resolved)

        missing = [it for it in batch if it.item_id not in resolved]
        for it in missing:
            logger.info("judge.single_item_fallback", item_id=it.item_id)
            v = await self._evaluate_single(it)
            resolved[it.item_id] = v

        return resolved

    async def evaluate_items(
        self,
        items: list[BatchJudgeItem],
        on_progress: Callable[[int, int], None] | None = None,
    ) -> dict[str, BatchItemVerdict]:
        """Evaluate all items using per-item cache, shuffled batches, and fallback."""
        results: dict[str, BatchItemVerdict] = {}
        uncached: list[BatchJudgeItem] = []

        for it in items:
            cached = self._read_item_cache(it)
            if cached is not None:
                results[it.item_id] = cached
            else:
                uncached.append(it)

        total = len(items)
        if on_progress is not None and results:
            on_progress(len(results), total)

        shuffled = list(uncached)
        random.Random(self.seed).shuffle(shuffled)

        for start in range(0, len(shuffled), self.batch_size):
            batch = shuffled[start : start + self.batch_size]
            batch_res = await self._run_batch_with_fallback(batch)
            results.update(batch_res)
            if on_progress is not None:
                on_progress(len(results), total)

        return results
