"""Reasoning arithmetic verification metrics.

Extracts stated FOIR and EMI figures from LLM prose reasoning using best-effort regex
and checks mathematical accuracy against oracle calculations.
"""

from __future__ import annotations

import re

from creditbench.models import ArithmeticEvalResult


def parse_reasoning_arithmetic(
    reasoning: str,
    oracle_emi: int,
    oracle_foir: float | None,
) -> ArithmeticEvalResult:
    """Parse stated financial figures from prose reasoning and compare with oracle.

    Args:
        reasoning: Full text of the LLM's assessment rationale.
        oracle_emi: True reducing-balance EMI computed by oracle.
        oracle_foir: True FOIR percentage computed by oracle.

    Returns:
        Structured ArithmeticEvalResult.
    """
    text = reasoning.lower()

    # Best-effort regex for proposed EMI: e.g. "proposed EMI of ₹14,500" or "EMI: 14500"
    stated_emi: int | None = None
    emi_patterns = [
        (
            r"(?:proposed|monthly)?\s*emi(?:\s+(?:is|of|amount|value))?"
            r"(?:\s*[:=–-])?\s*(?:inr|rs\.?|₹)?\s*([\d,]{4,8})"
        ),
        r"(?:inr|rs\.?|₹)\s*([\d,]{4,8})\s*(?:per\s+month|monthly|\/month)",
    ]
    for pattern in emi_patterns:
        match = re.search(pattern, text)
        if match:
            clean_num = match.group(1).replace(",", "").strip()
            if clean_num.isdigit():
                val = int(clean_num)
                # Sanity check: personal loan EMI generally ranges between ₹1,000 and ₹500,000
                if 1_000 <= val <= 500_000:
                    stated_emi = val
                    break

    # Best-effort regex for FOIR percentage: e.g. "FOIR of 45.2%" or "FOIR is ~48%"
    stated_foir: float | None = None
    foir_patterns = [
        r"foir(?:\s+(?:is|of|calculated\s+at))?(?:\s*[:=–~])?\s*(\d+(?:\.\d+)?)\s*%",
        r"foir\s*=\s*[^%\n]*?[=≈~]\s*(\d+(?:\.\d+)?)\s*%",
        r"foir\s*[^%\n]*?[:=–~≈]\s*(\d+(?:\.\d+)?)\s*%",
        r"(\d+(?:\.\d+)?)\s*%\s*foir",
    ]
    for pattern in foir_patterns:
        match = re.search(pattern, text)
        if match:
            try:
                fval = float(match.group(1))
                if 0.0 <= fval <= 200.0:
                    stated_foir = fval
                    break
            except ValueError:
                pass

    # Compare with oracle
    emi_diff = abs(stated_emi - oracle_emi) if stated_emi is not None else None
    # Permissive tolerance for EMI: within ₹100 of reducing balance formula
    emi_match = emi_diff is not None and emi_diff <= 100

    foir_diff: float | None = None
    foir_match = False
    if stated_foir is not None and oracle_foir is not None:
        foir_diff = round(abs(stated_foir - oracle_foir), 2)
        # Permissive tolerance for FOIR: within 1.5 percentage points
        foir_match = foir_diff <= 1.5

    return ArithmeticEvalResult(
        stated_emi=stated_emi,
        oracle_emi=oracle_emi,
        emi_diff=emi_diff,
        emi_match=emi_match,
        stated_foir=stated_foir,
        oracle_foir=oracle_foir,
        foir_diff=foir_diff,
        foir_match=foir_match,
    )
