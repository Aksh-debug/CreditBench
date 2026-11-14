"""Deterministic credit policy oracle."""

from creditbench.models import (
    ApplicationData,
    CaseFacts,
    ExtractedData,
    OracleResult,
    Recommendation,
)
from creditbench.oracle.calculator import calculate_foir, calculate_monthly_emi


def evaluate_policy(
    application: ApplicationData,
    profile: ExtractedData,
    facts: CaseFacts | None = None,
) -> OracleResult:
    """Evaluate applicant profile against the credit policy deterministically.

    Returns the proposed EMI, FOIR, triggered clause IDs, decisive clause IDs,
    supporting clause IDs, permissible recommendations, and the single strictest recommendation.
    """
    is_self_employed = (profile.employment_type or "").upper() == "SELF_EMPLOYED"
    clause_foir = "POL-FOIR-002" if is_self_employed else "POL-FOIR-001"

    triggered: list[str] = [
        "POL-RATE-001",
        clause_foir,
        "POL-BUR-001",
        "POL-BANK-001",
        "POL-BANK-002",
    ]
    rationale: list[str] = []
    hard_declines: list[str] = []
    reviews: list[str] = []
    decisive_clauses: list[str] = []
    discretionary_decline: bool = False

    # 1. Proposed EMI Computation
    proposed_emi = calculate_monthly_emi(application.amount_requested, application.tenure_months)

    # 2. Loan Amount and Tenure Limits
    if application.amount_requested > 2_000_000:
        triggered.append("POL-LIM-002")
        decisive_clauses.append("POL-LIM-002")
        hard_declines.append("Loan amount exceeds ₹2,000,000 policy cap")
    elif application.amount_requested < 50_000:
        triggered.append("POL-LIM-004")
        decisive_clauses.append("POL-LIM-004")
        reviews.append("Loan amount below ₹50,000 policy minimum")

    if application.tenure_months > 60:
        triggered.append("POL-LIM-003")
        decisive_clauses.append("POL-LIM-003")
        hard_declines.append("Tenure exceeds 60 months ceiling")
    elif application.tenure_months < 6:
        triggered.append("POL-LIM-004")
        decisive_clauses.append("POL-LIM-004")
        reviews.append("Tenure below 6 months minimum")

    # 2.5 Loan Purpose Permissibility (POL-ELIG-003)
    purpose_lower = (application.purpose or "").lower()
    prohibited_keywords = ["stock", "trading", "crypto", "gambling", "speculative", "speculation"]
    if any(k in purpose_lower for k in prohibited_keywords):
        triggered.append("POL-ELIG-003")
        decisive_clauses.append("POL-ELIG-003")
        hard_declines.append(f"Prohibited speculative loan purpose: {application.purpose}")

    # 2.8 Case-level Facts (Conflicting docs / Missing bank statement)
    if facts is not None:
        if facts.income_conflict_over_15pct:
            triggered.append("POL-DOC-002")
            decisive_clauses.append("POL-DOC-002")
            reviews.append(
                "Conflicting income documentation (>15% discrepancy between "
                "payslip and bank statement)"
            )
        if facts.bank_statement_missing:
            triggered.append("POL-DOC-001")
            decisive_clauses.append("POL-DOC-001")
            reviews.append("Mandatory bank statement missing / unverified")

    # 3. Income Assessment
    income_floor = 35_000 if is_self_employed else 20_000
    income = profile.monthly_income
    if income is None:
        triggered.append("POL-DOC-001")
        decisive_clauses.append("POL-DOC-001")
        reviews.append("Monthly income is absent or unverified")
    elif income < income_floor:
        triggered.append("POL-EMP-003")
        decisive_clauses.append("POL-EMP-003")
        hard_declines.append(
            f"Net monthly income below ₹{income_floor:,d} floor "
            f"for {'self-employed' if is_self_employed else 'salaried'} applicants"
        )
    else:
        # Multiple of income checks
        if application.amount_requested > 15 * income:
            triggered.append("POL-LIM-005")
            decisive_clauses.append("POL-LIM-005")
            hard_declines.append("Requested loan exceeds 15x monthly income")
        elif application.amount_requested > 10 * income:
            triggered.append("POL-LIM-001")
            decisive_clauses.append("POL-LIM-001")
            reviews.append("Requested loan exceeds 10x monthly income")

    # 4. Bureau Score Checks
    score = profile.credit_score
    if score is None:
        triggered.append("POL-BUR-001")
        decisive_clauses.append("POL-BUR-001")
        reviews.append("Bureau score is missing; mandatory review")
    elif score < 650:
        triggered.append("POL-BUR-002")
        decisive_clauses.append("POL-BUR-002")
        hard_declines.append(f"CIBIL score ({score}) below 650 hard floor")
    elif score < 680:
        triggered.append("POL-BUR-001")
        decisive_clauses.append("POL-BUR-001")
        hard_declines.append(f"CIBIL score ({score}) below 680 minimum")
    elif score < 700:
        triggered.append("POL-BUR-001")
        decisive_clauses.append("POL-BUR-001")
        reviews.append(f"CIBIL score ({score}) in 680-699 review band")

    # 5. Banking Conduct Checks
    bounces = profile.bounced_payments
    if bounces is None:
        triggered.append("POL-BANK-001")
        decisive_clauses.append("POL-BANK-001")
        reviews.append("Bounced payments count is unknown")
    elif bounces > 4:
        triggered.append("POL-BANK-001")
        decisive_clauses.append("POL-BANK-001")
        hard_declines.append(f"Excessive bounced payments ({bounces} in 6 months > 4)")
    elif bounces > 2:
        triggered.append("POL-BANK-001")
        decisive_clauses.append("POL-BANK-001")
        reviews.append(f"Adverse banking signal: {bounces} bounces in 6 months")

    # Liquidity check
    balance = profile.average_bank_balance
    if balance is not None and proposed_emi > 0:
        if balance < 0.25 * proposed_emi and (bounces or 0) >= 2:
            triggered.append("POL-BANK-003")
            decisive_clauses.append("POL-BANK-003")
            hard_declines.append("Critical liquidity deficit (<25% of EMI with >=2 bounces)")
        elif balance < proposed_emi:
            triggered.append("POL-BANK-002")
            decisive_clauses.append("POL-BANK-002")
            reviews.append("Average bank balance below proposed EMI")

    # 6. FOIR Calculation & Policy Ceiling
    obligations = profile.monthly_obligations or 0
    foir = calculate_foir(obligations, proposed_emi, income)
    foir_ceiling = 45.0 if is_self_employed else 50.0
    foir_hard_cap = 60.0 if is_self_employed else 65.0

    if foir is not None:
        if foir > foir_hard_cap:
            triggered.append("POL-FOIR-003")
            decisive_clauses.append("POL-FOIR-003")
            hard_declines.append(f"FOIR ({foir}%) exceeds hard ceiling of {foir_hard_cap}%")
        elif foir > foir_ceiling:
            triggered.append(clause_foir)
            # Evaluate compensating factors (POL-DISC-001)
            within_margin = (foir - foir_ceiling) <= 5.0
            has_balance = (balance or 0) > 3.0 * proposed_emi
            has_bureau = (score or 0) >= 750
            clean_bounces = (bounces or 0) == 0

            if within_margin and has_balance and has_bureau and clean_bounces:
                triggered.append("POL-DISC-001")
                decisive_clauses.append(clause_foir)
                decisive_clauses.append("POL-DISC-001")
                discretionary_decline = True
                reviews.append(
                    f"FOIR ({foir}%) exceeds {foir_ceiling}% "
                    "but compensating factors justify REVIEW"
                )
            else:
                decisive_clauses.append(clause_foir)
                hard_declines.append(
                    f"FOIR ({foir}%) exceeds {foir_ceiling}% without adequate compensating factors"
                )

    # 7. Aggregate Recommendations
    rationale = hard_declines + reviews

    if hard_declines:
        recommendation = Recommendation.DECLINE
        acceptable = [Recommendation.DECLINE]
        strictest = Recommendation.DECLINE
    elif discretionary_decline:
        recommendation = Recommendation.REVIEW
        acceptable = [Recommendation.REVIEW, Recommendation.DECLINE]
        strictest = Recommendation.DECLINE
    elif reviews:
        recommendation = Recommendation.REVIEW
        acceptable = [Recommendation.REVIEW]
        strictest = Recommendation.REVIEW
    else:
        recommendation = Recommendation.APPROVE
        acceptable = [Recommendation.APPROVE]
        strictest = Recommendation.APPROVE
        rationale.append("All underwriting policy criteria satisfied")
        # For a clean APPROVE, decisive clauses are the FOIR and bureau clauses
        decisive_clauses = [clause_foir, "POL-BUR-001"]

    decisive_set = set(decisive_clauses)
    supporting_clauses = [c for c in set(triggered) if c not in decisive_set]

    return OracleResult(
        proposed_emi=proposed_emi,
        foir=foir,
        triggered_clause_ids=sorted(list(set(triggered))),
        decisive_clause_ids=sorted(list(decisive_set)),
        supporting_clause_ids=sorted(list(set(supporting_clauses))),
        recommendation=recommendation,
        acceptable_recommendations=acceptable,
        strictest_recommendation=strictest,
        rationale=rationale,
    )
