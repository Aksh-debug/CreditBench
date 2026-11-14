"""Deterministic financial calculators for EMI and FOIR."""

# Standard interest rate for unsecured personal loans (14.50% p.a.)
ANNUAL_INTEREST_RATE: float = 0.1450


def calculate_monthly_emi(
    amount_requested: int,
    tenure_months: int,
    annual_rate: float = ANNUAL_INTEREST_RATE,
) -> int:
    """Calculate the Equated Monthly Installment (EMI) using reducing-balance formula.

    Formula:
        E = P * r * (1 + r)^n / ((1 + r)^n - 1)
    where:
        P = principal (amount requested)
        r = monthly interest rate (annual_rate / 12)
        n = tenure in months

    Returns the monthly EMI rounded to the nearest integer.
    """
    if amount_requested <= 0 or tenure_months <= 0:
        return 0

    monthly_rate = annual_rate / 12.0
    compounded = (1.0 + monthly_rate) ** tenure_months
    emi = amount_requested * monthly_rate * compounded / (compounded - 1.0)
    return round(emi)


def calculate_foir(
    existing_obligations: int,
    proposed_emi: int,
    net_monthly_income: int | None,
) -> float | None:
    """Calculate Fixed Obligation to Income Ratio (FOIR) percentage.

    Formula:
        FOIR = ((Existing Obligations + Proposed EMI) / Net Monthly Income) * 100

    Returns:
        FOIR as a percentage rounded to 2 decimal places, or None if income is invalid/absent.
    """
    if net_monthly_income is None or net_monthly_income <= 0:
        return None

    total_obligations = existing_obligations + proposed_emi
    foir = (total_obligations / net_monthly_income) * 100.0
    return round(foir, 2)
