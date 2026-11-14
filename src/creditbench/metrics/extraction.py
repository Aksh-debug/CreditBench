"""Extraction metrics evaluation.

Evaluates field-level extraction accuracy, null handling (precision/recall for missing data),
and overall exact-match accuracy against gold extracted figures.
"""

from __future__ import annotations

from creditbench.models import ExtractedData, ExtractionEvalResult


def _match_numeric(
    gold: int | None, actual: int | None, numeric_tolerance: float = 0.0
) -> bool:
    """Check equality of numeric fields with optional percentage tolerance."""
    if gold is None and actual is None:
        return True
    if gold is None or actual is None:
        return False
    if numeric_tolerance == 0.0:
        return gold == actual
    allowed_delta = abs(gold) * numeric_tolerance
    return abs(gold - actual) <= allowed_delta


def _match_string(gold: str | None, actual: str | None) -> bool:
    """Check equality of string fields normalized."""
    if gold is None and actual is None:
        return True
    if gold is None or actual is None:
        return False
    return gold.strip().upper() == actual.strip().upper()


def evaluate_extraction(
    gold: ExtractedData,
    actual: ExtractedData,
    numeric_tolerance: float = 0.0,
) -> ExtractionEvalResult:
    """Evaluate extracted applicant fields against ground truth.

    Args:
        gold: Ground-truth extracted data model.
        actual: Model-extracted data model from CreditSense.
        numeric_tolerance: Permissible relative variance for numeric fields (default: 0.0).

    Returns:
        Structured ExtractionEvalResult holding per-field match booleans and overall score.
    """
    income_match = _match_numeric(gold.monthly_income, actual.monthly_income, numeric_tolerance)
    oblig_match = _match_numeric(
        gold.monthly_obligations, actual.monthly_obligations, numeric_tolerance
    )
    balance_match = _match_numeric(
        gold.average_bank_balance, actual.average_bank_balance, numeric_tolerance
    )
    bounces_match = _match_numeric(gold.bounced_payments, actual.bounced_payments, 0.0)
    score_match = _match_numeric(gold.credit_score, actual.credit_score, 0.0)
    emp_match = _match_string(gold.employment_type, actual.employment_type)

    matches = [
        income_match,
        oblig_match,
        balance_match,
        bounces_match,
        score_match,
        emp_match,
    ]
    matched_count = sum(1 for m in matches if m)

    return ExtractionEvalResult(
        monthly_income_match=income_match,
        monthly_obligations_match=oblig_match,
        average_bank_balance_match=balance_match,
        bounced_payments_match=bounces_match,
        employment_type_match=emp_match,
        credit_score_match=score_match,
        all_matched=all(matches),
        matched_count=matched_count,
        total_fields=len(matches),
    )
