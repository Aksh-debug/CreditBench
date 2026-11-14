"""Statistical utilities for benchmark evaluation.

Provides non-parametric bootstrap confidence interval estimation for headline metrics.
"""

from __future__ import annotations

import random


def bootstrap_confidence_interval(
    data: list[float] | list[int] | list[bool],
    num_resamples: int = 1000,
    confidence: float = 0.95,
    seed: int = 42,
) -> tuple[float, float]:
    """Compute non-parametric percentile bootstrap confidence interval for a metric mean.

    Args:
        data: Sample values (floats, ints, or booleans where True=1, False=0).
        num_resamples: Number of bootstrap iterations (default: 1000).
        confidence: Desired confidence level (default: 0.95 for 95% CI).
        seed: Random seed for deterministic reproducibility.

    Returns:
        A tuple of (lower_bound, upper_bound) rounded to 4 decimal places.
    """
    if not data:
        return 0.0, 0.0

    float_data = [float(x) for x in data]
    n = len(float_data)

    # If all items are identical, interval width is zero
    if all(x == float_data[0] for x in float_data):
        val = round(float_data[0], 4)
        return val, val

    rand = random.Random(seed)
    resample_means: list[float] = []

    for _ in range(num_resamples):
        sample = [float_data[rand.randint(0, n - 1)] for _ in range(n)]
        resample_means.append(sum(sample) / n)

    resample_means.sort()

    alpha = 1.0 - confidence
    lower_idx = int((alpha / 2.0) * num_resamples)
    upper_idx = int((1.0 - (alpha / 2.0)) * num_resamples) - 1

    lower_idx = max(0, min(lower_idx, num_resamples - 1))
    upper_idx = max(0, min(upper_idx, num_resamples - 1))

    return round(resample_means[lower_idx], 4), round(resample_means[upper_idx], 4)
