"""Reasoning arithmetic verification metrics.

Extracts stated FOIR and EMI figures from LLM prose reasoning using best-effort regex
and checks mathematical accuracy against oracle calculations.
"""

from __future__ import annotations

import re

from creditbench.models import ArithmeticEvalResult

POLICY_THRESHOLDS = {35, 40, 45, 50, 60, 65}
POLICY_KEYWORDS = {
    "limit",
    "ceiling",
    "≤",
    "<=",
    "exceed",
    "exceeds",
    "exceeding",
    "requires",
    "require",
    "required",
    "hard cap",
    "cap",
}

CANNOT_COMPUTE_EMI_PATS = [
    r"cannot\s+(?:compute|calculate)\s+(?:exact\s+|proposed\s+|approx\s+)?emi",
    r"unable\s+to\s+(?:compute|calculate)\s+(?:exact\s+|proposed\s+|approx\s+)?emi",
    r"missing\s+(?:interest\s+rate|data\s+for\s+emi|emi\s+data|emi)",
    r"missing\s+.*?(?:prevent|prevents|lead|leads|mean|means).*?emi",
    r"without\s+(?:interest\s+rate|rate|emi).*?cannot\s+(?:compute|calculate)",
    r"can\x27?t\s+(?:compute|calculate|assess)\s+(?:without\s+)?emi",
    r"insufficient\s+data\s+(?:to\s+compute|for)\s+emi",
    r"flag\s+missing\s+emi",
]

CANNOT_COMPUTE_FOIR_PATS = [
    r"cannot\s+(?:compute|calculate|determine|assess)\s+foir",
    r"unable\s+to\s+(?:compute|calculate|determine|assess)\s+foir",
    r"foir\s+cannot\s+be\s+(?:computed|calculated|assessed|determined)",
    r"(?:prevent|prevents|precludes)\s+foir\s+(?:calculation|assessment)",
    r"missing\s+.*?(?:prevent|prevents|leads|means|cannot).*?foir",
    r"without\s+.*?(?:cannot\s+compute|unable\s+to\s+compute)\s+foir",
    r"insufficient\s+data\s+for\s+foir",
    r"can\x27?t\s+compute\s+foir",
    r"\bfoir\b.*?\b(?:can\x27?t|cannot|unable|missing)\b",
    r"compute\s+foir\s+if\s+we\s+assume.*?can\x27?t\s+assume",
]


def _split_sentences(text: str) -> list[str]:
    """Split prose into distinct sentences and lines."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def parse_reasoning_arithmetic(
    reasoning: str,
    oracle_emi: int,
    oracle_foir: float | None,
    loan_amount: int | None = None,
    monthly_income: int | None = None,
) -> ArithmeticEvalResult:
    """Parse stated financial figures from prose reasoning and compare with oracle.

    Args:
        reasoning: Full text of the LLM's assessment rationale.
        oracle_emi: True reducing-balance EMI computed by oracle.
        oracle_foir: True FOIR percentage computed by oracle.
        loan_amount: Optional requested loan amount to filter false positive matches.
        monthly_income: Optional applicant net monthly income to filter false positive matches.

    Returns:
        Structured ArithmeticEvalResult.
    """
    sentences = _split_sentences(reasoning)

    # 1. Parse stated EMI
    emi_patterns = [
        r"\bemi\s*[:=≈~–-]\s*[^;\n]*?[=≈~]\s*(?:inr|rs\.?|₹)?\s*([\d,]{4,8}(?:\.\d+)?)",
        r"\b(?:proposed\s+|monthly\s+)?emi\s*(?:is|of|amount|value)?\s*"
        r"(?:[:=≈~–-]|about|approx|approx\.)\s*(?:inr|rs\.?|₹)?\s*([\d,]{4,8}(?:\.\d+)?)",
        r"\b(?:proposed\s+|monthly\s+)?emi\s+(?:is|of)\s+(?:about|approx|approx\.)?\s*"
        r"(?:inr|rs\.?|₹)?\s*([\d,]{4,8}(?:\.\d+)?)",
        r"\b(?:proposed|monthly)\s+emi\s+(?:inr|rs\.?|₹)?\s*([\d,]{4,8}(?:\.\d+)?)",
        r"(?:inr|rs\.?|₹)\s*([\d,]{4,8}(?:\.\d+)?)\s*(?:as|as\s+proposed)?\s+"
        r"(?:proposed\s+|monthly\s+)?emi\b",
    ]

    stated_emi_val: int | None = None
    for s in sentences:
        s_lower = s.lower()
        for pattern in emi_patterns:
            for match in re.finditer(pattern, s_lower):
                num_str = match.group(1).replace(",", "").strip()
                try:
                    val = int(float(num_str))
                except ValueError:
                    continue
                if loan_amount is not None and val == loan_amount:
                    continue
                if monthly_income is not None and val == monthly_income:
                    continue
                if not (1_000 <= val <= 500_000):
                    continue
                stated_emi_val = val
                break
            if stated_emi_val is not None:
                break
        if stated_emi_val is not None:
            break

    emi_cannot_compute = False
    stated_emi: int | str | None = None
    if stated_emi_val is not None:
        stated_emi = stated_emi_val
    else:
        for s in sentences:
            s_lower = s.lower()
            if any(re.search(p, s_lower) for p in CANNOT_COMPUTE_EMI_PATS):
                emi_cannot_compute = True
                stated_emi = "not_stated"
                break

    # 2. Parse stated FOIR
    foir_patterns = [
        r"\bfoir\s*[:=≈~–-]\s*[^%\n]*?[=≈~>]\s*(\d+(?:\.\d+)?)\s*%",
        r"\b(?:proposed\s+)?foir(?:\s*(?:\(calculated\)|calculated(?:\s+at)?|\s+(?:is|of)))?\s*"
        r"(?:[:=≈~–-]|about|approx|approx\.)?\s*(?:about|approx\s+)?(\d+(?:\.\d+)?)\s*%",
        r"\bfoir\b[^%\n]{0,60}?\bis\s+(?:about|approx|approx\.)?\s*(\d+(?:\.\d+)?)\s*%",
        r"(\d+(?:\.\d+)?)\s*%\s*(?:foir|dti)\b",
    ]

    stated_foir_val: float | None = None
    for s in sentences:
        s_lower = s.lower()
        has_policy_kw = any(kw in s_lower for kw in POLICY_KEYWORDS)
        for pattern in foir_patterns:
            for match in re.finditer(pattern, s_lower):
                try:
                    fval = float(match.group(1))
                except ValueError:
                    continue
                if loan_amount is not None and int(fval) == loan_amount:
                    continue
                if monthly_income is not None and int(fval) == monthly_income:
                    continue
                if has_policy_kw and round(fval) in POLICY_THRESHOLDS:
                    continue
                if not (0.0 <= fval <= 200.0):
                    continue
                stated_foir_val = fval
                break
            if stated_foir_val is not None:
                break
        if stated_foir_val is not None:
            break

    foir_cannot_compute = False
    stated_foir: float | str | None = None
    if stated_foir_val is not None:
        stated_foir = stated_foir_val
    else:
        for s in sentences:
            s_lower = s.lower()
            if any(re.search(p, s_lower) for p in CANNOT_COMPUTE_FOIR_PATS):
                foir_cannot_compute = True
                stated_foir = "not_stated"
                break
        if stated_foir is None and emi_cannot_compute:
            foir_cannot_compute = True
            stated_foir = "not_stated"

    # Compare with oracle
    emi_diff: int | None = None
    emi_match = False
    if isinstance(stated_emi, int):
        emi_diff = abs(stated_emi - oracle_emi)
        # Match tolerance: EMI within 1% of oracle
        emi_match = emi_diff <= int(0.01 * oracle_emi)

    foir_diff: float | None = None
    foir_match = False
    if isinstance(stated_foir, (int, float)) and oracle_foir is not None:
        foir_diff = round(abs(float(stated_foir) - oracle_foir), 2)
        # Match tolerance: FOIR within 0.5 percentage points
        foir_match = foir_diff <= 0.5

    return ArithmeticEvalResult(
        stated_emi=stated_emi,
        oracle_emi=oracle_emi,
        emi_diff=emi_diff,
        emi_match=emi_match,
        emi_stated=isinstance(stated_emi, int),
        emi_cannot_compute=emi_cannot_compute,
        stated_foir=stated_foir,
        oracle_foir=oracle_foir,
        foir_diff=foir_diff,
        foir_match=foir_match,
        foir_stated=isinstance(stated_foir, (int, float)),
        foir_cannot_compute=foir_cannot_compute,
    )
