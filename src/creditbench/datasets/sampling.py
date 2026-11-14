"""Stratified sampling across benchmark case categories."""

from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Any

from creditbench.models import GoldenCase


def stratified_sample(
    cases: list[GoldenCase], n: int, seed: int = 42
) -> list[GoldenCase]:
    """Sample n cases proportionally across category, maintaining stratification.

    Uses the largest remainder (Hamilton-Hare) method to guarantee exact total
    count n, and ensures every represented category has at least 1 item when
    n >= number of categories.
    """
    if n <= 0:
        return []
    if n >= len(cases):
        return list(cases)

    # Group cases by category
    by_category: dict[Any, list[GoldenCase]] = defaultdict(list)
    for c in cases:
        by_category[c.category].append(c)

    categories = sorted(by_category.keys(), key=lambda k: str(k))
    num_cats = len(categories)
    total_cases = len(cases)

    rng = random.Random(seed)

    quotas: dict[Any, int] = {}
    remainders: list[tuple[float, Any]] = []

    if n >= num_cats:
        # Base allocation of 1 per category to ensure representation
        for cat in categories:
            quotas[cat] = 1
        remaining_slots = n - num_cats
        for cat in categories:
            count = len(by_category[cat])
            share = remaining_slots * (count / total_cases)
            floor_share = math.floor(share)
            quotas[cat] += floor_share
            remainders.append((share - floor_share, cat))

        current_total = sum(quotas.values())
        diff = n - current_total
        remainders.sort(key=lambda x: (x[0], str(x[1])), reverse=True)
        for i in range(diff):
            quotas[remainders[i % len(remainders)][1]] += 1
    else:
        for cat in categories:
            count = len(by_category[cat])
            share = n * (count / total_cases)
            floor_share = math.floor(share)
            quotas[cat] = floor_share
            remainders.append((share - floor_share, cat))

        current_total = sum(quotas.values())
        diff = n - current_total
        remainders.sort(key=lambda x: (x[0], str(x[1])), reverse=True)
        for i in range(diff):
            quotas[remainders[i % len(remainders)][1]] += 1

    # Sample deterministically from each category
    sampled: list[GoldenCase] = []
    for cat in categories:
        q = min(quotas[cat], len(by_category[cat]))
        cat_cases = list(by_category[cat])
        rng.shuffle(cat_cases)
        sampled.extend(cat_cases[:q])

    # Interleave and shuffle the final sample deterministically
    rng.shuffle(sampled)
    return sampled
