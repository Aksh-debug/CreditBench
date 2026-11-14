"""Exhaustive boundary and unit tests for the deterministic credit policy oracle."""

import pytest

from creditbench.models import (
    ApplicationData,
    ExtractedData,
    Recommendation,
)
from creditbench.oracle.calculator import (
    ANNUAL_INTEREST_RATE,
    calculate_foir,
    calculate_monthly_emi,
)
from creditbench.oracle.engine import evaluate_policy

# ─── Calculator Tests ──────────────────────────────────────────────────────────


def test_emi_calculation() -> None:
    # ₹600,000 for 36 months at 14.50% p.a.
    emi = calculate_monthly_emi(600000, 36, ANNUAL_INTEREST_RATE)
    # Expected analytical value: ~20,654
    assert 20600 <= emi <= 20700
    assert isinstance(emi, int)


def test_emi_zero_or_negative() -> None:
    assert calculate_monthly_emi(0, 36) == 0
    assert calculate_monthly_emi(500000, 0) == 0
    assert calculate_monthly_emi(-1000, 12) == 0


def test_foir_calculation() -> None:
    # obligations 20,000, emi 20,000, income 80,000 -> 40,000 / 80,000 = 50.0%
    foir = calculate_foir(20000, 20000, 80000)
    assert foir == 50.0


def test_foir_none_on_missing_income() -> None:
    assert calculate_foir(10000, 15000, None) is None
    assert calculate_foir(10000, 15000, 0) is None


# ─── Oracle Boundary & Decision Tests ──────────────────────────────────────────


@pytest.fixture
def base_app() -> ApplicationData:
    return ApplicationData(
        applicant_name="Test Applicant",
        amount_requested=500000,
        tenure_months=36,
        purpose="Personal loan",
    )


@pytest.fixture
def base_profile() -> ExtractedData:
    return ExtractedData(
        monthly_income=100000,
        monthly_obligations=15000,
        average_bank_balance=150000,
        bounced_payments=0,
        employment_type="SALARIED",
        credit_score=750,
        notes="Clean",
    )


def test_clear_approval(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.APPROVE
    assert res.strictest_recommendation == Recommendation.APPROVE
    assert res.acceptable_recommendations == [Recommendation.APPROVE]
    assert "POL-RATE-001" in res.triggered_clause_ids


def test_foir_boundary_salaried_pass(
    base_app: ApplicationData, base_profile: ExtractedData
) -> None:
    # Adjust obligations to reach exactly ~50.0% FOIR
    # Proposed EMI for 500,000 over 36 months @ 14.5% is ~17,212
    emi = calculate_monthly_emi(500000, 36)
    base_profile.monthly_income = 100000
    base_profile.monthly_obligations = 50000 - emi  # FOIR = exactly 50.0%

    res = evaluate_policy(base_app, base_profile)
    assert res.foir == 50.0
    assert res.recommendation == Recommendation.APPROVE


def test_foir_boundary_with_compensating_factors(
    base_app: ApplicationData, base_profile: ExtractedData
) -> None:
    # Salaried FOIR between 50% and 65% with compensating factors (balance >= 3x EMI, score >= 750)
    emi = calculate_monthly_emi(500000, 36)
    base_profile.monthly_income = 100000
    base_profile.monthly_obligations = 53000 - emi  # FOIR = 53.0%
    base_profile.average_bank_balance = 3 * emi + 1000
    base_profile.credit_score = 760
    base_profile.bounced_payments = 1

    res = evaluate_policy(base_app, base_profile)
    assert res.foir == 53.0
    assert res.recommendation == Recommendation.REVIEW
    assert Recommendation.REVIEW in res.acceptable_recommendations
    assert Recommendation.DECLINE in res.acceptable_recommendations
    assert res.strictest_recommendation == Recommendation.DECLINE
    assert "POL-DISC-001" in res.triggered_clause_ids


def test_foir_hard_cap_decline(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    # Salaried FOIR > 65% -> hard decline even with high score and balance
    base_profile.monthly_income = 50000
    base_profile.monthly_obligations = 30000
    base_profile.credit_score = 800
    base_profile.average_bank_balance = 500000

    res = evaluate_policy(base_app, base_profile)
    assert res.foir is not None and res.foir > 65.0
    assert res.recommendation == Recommendation.DECLINE
    assert res.acceptable_recommendations == [Recommendation.DECLINE]
    assert "POL-FOIR-003" in res.triggered_clause_ids


def test_cibil_score_boundaries(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    # Score 699 -> Review band
    base_profile.credit_score = 699
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.REVIEW

    # Score 700 -> Passes
    base_profile.credit_score = 700
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.APPROVE

    # Score 679 -> Decline
    base_profile.credit_score = 679
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.DECLINE

    # Score 649 -> Hard decline floor
    base_profile.credit_score = 649
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.DECLINE
    assert "POL-BUR-002" in res.triggered_clause_ids

    # Missing score -> Review
    base_profile.credit_score = None
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.REVIEW


def test_banking_conduct_bounces(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    # 2 bounces -> Compliant
    base_profile.bounced_payments = 2
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.APPROVE

    # 3 bounces -> Review
    base_profile.bounced_payments = 3
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.REVIEW

    # 5 bounces -> Decline
    base_profile.bounced_payments = 5
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.DECLINE


def test_loan_amount_and_tenure_limits(
    base_app: ApplicationData, base_profile: ExtractedData
) -> None:
    # Amount > ₹2,000,000 -> Decline
    base_app.amount_requested = 2_000_001
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.DECLINE

    # Tenure > 60 months -> Decline
    base_app.amount_requested = 500_000
    base_app.tenure_months = 61
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.DECLINE

    # Tenure < 6 months -> Review (keep amount reasonable so FOIR doesn't trigger)
    base_app.amount_requested = 50_000
    base_app.tenure_months = 5
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.REVIEW
