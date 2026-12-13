"""Exhaustive unit tests for deterministic metric calculators."""

from creditbench.metrics.arithmetic import parse_reasoning_arithmetic
from creditbench.metrics.attribution import attribute_error
from creditbench.metrics.citation import evaluate_citations
from creditbench.metrics.decision import compute_confusion_matrix, evaluate_decision
from creditbench.metrics.extraction import evaluate_extraction
from creditbench.metrics.retrieval import evaluate_retrieval
from creditbench.metrics.stats import bootstrap_confidence_interval
from creditbench.models import (
    ErrorAttributionType,
    ExtractedData,
    FindingData,
    FindingSeverity,
    Recommendation,
    RetrievedChunkData,
)


def test_extraction_exact_match() -> None:
    gold = ExtractedData(
        monthly_income=100_000,
        monthly_obligations=20_000,
        average_bank_balance=50_000,
        bounced_payments=0,
        employment_type="SALARIED",
        credit_score=750,
    )
    actual = ExtractedData(
        monthly_income=100_000,
        monthly_obligations=20_000,
        average_bank_balance=50_000,
        bounced_payments=0,
        employment_type="salaried",
        credit_score=750,
    )
    res = evaluate_extraction(gold, actual)
    assert res.all_matched is True
    assert res.matched_count == 6


def test_extraction_numeric_tolerance_and_nulls() -> None:
    gold = ExtractedData(
        monthly_income=100_000,
        monthly_obligations=None,
        average_bank_balance=50_000,
        bounced_payments=0,
        employment_type="SALARIED",
        credit_score=None,
    )
    # 5% variance on income: 104_000 vs 100_000 (within 5% tolerance)
    actual = ExtractedData(
        monthly_income=104_000,
        monthly_obligations=None,  # correctly null
        average_bank_balance=50_000,
        bounced_payments=0,
        employment_type="SALARIED",
        credit_score=700,  # hallucinated score (false positive)
    )

    # Without tolerance (default exact): income fails
    strict_res = evaluate_extraction(gold, actual, numeric_tolerance=0.0)
    assert strict_res.monthly_income_match is False
    assert strict_res.credit_score_match is False
    assert strict_res.monthly_obligations_match is True
    assert strict_res.all_matched is False

    # With 5% tolerance: income passes
    tol_res = evaluate_extraction(gold, actual, numeric_tolerance=0.05)
    assert tol_res.monthly_income_match is True
    assert tol_res.credit_score_match is False
    assert tol_res.matched_count == 5


def test_retrieval_metrics() -> None:
    gold_ids = ["POL-FOIR-001", "POL-BUR-001"]
    chunks = [
        RetrievedChunkData(
            id="POL-ELIG-001",
            title="Age & Nationality",
            content="...",
            distance=0.1,
        ),
        RetrievedChunkData(
            id="POL-BUR-001",
            title="CIBIL Score Floor",
            content="...",
            distance=0.2,
        ),
        RetrievedChunkData(
            id="POL-FOIR-001",
            title="FOIR Ceiling",
            content="...",
            distance=0.3,
        ),
        RetrievedChunkData(
            id="POL-BANK-001",
            title="Mandate Bounces",
            content="...",
            distance=0.4,
        ),
    ]

    # k=1: neither gold clause retrieved
    res_k1 = evaluate_retrieval(gold_ids, chunks, k=1)
    assert res_k1.hit is False
    assert res_k1.recall_at_k == 0.0
    assert res_k1.mrr == 0.0

    # k=2: POL-BUR-001 hit at rank 2
    res_k2 = evaluate_retrieval(gold_ids, chunks, k=2)
    assert res_k2.hit is True
    assert res_k2.recall_at_k == 0.5
    assert res_k2.precision_at_k == 0.5
    assert res_k2.mrr == 0.5  # 1/2

    # k=4: both hits at rank 2 and 3
    res_k4 = evaluate_retrieval(gold_ids, chunks, k=4)
    assert res_k4.hit is True
    assert res_k4.recall_at_k == 1.0
    assert res_k4.precision_at_k == 0.5  # 2 relevant out of 4 retrieved
    assert res_k4.mrr == 0.5  # first hit is at rank 2


def test_retrieval_empty_gold() -> None:
    res = evaluate_retrieval([], ["POL-1", "POL-2"])
    assert res.recall_at_k == 1.0
    assert res.mrr == 1.0


def test_decision_accuracy_and_false_rates() -> None:
    # Scenario 1: Strict match
    res1 = evaluate_decision(
        predicted=Recommendation.APPROVE,
        strictest=Recommendation.APPROVE,
        acceptable=[Recommendation.APPROVE],
    )
    assert res1.is_acceptable is True
    assert res1.is_strict is True
    assert res1.is_false_approval is False
    assert res1.is_false_decline is False

    # Scenario 2: Discretionary match (REVIEW is acceptable, but strictest is DECLINE)
    res2 = evaluate_decision(
        predicted=Recommendation.REVIEW,
        strictest=Recommendation.DECLINE,
        acceptable=[Recommendation.REVIEW, Recommendation.DECLINE],
    )
    assert res2.is_acceptable is True
    assert res2.is_strict is False
    assert res2.is_false_approval is False
    assert res2.is_false_decline is False

    # Scenario 3: False Approval (predicted APPROVE when only DECLINE is allowed)
    res3 = evaluate_decision(
        predicted=Recommendation.APPROVE,
        strictest=Recommendation.DECLINE,
        acceptable=[Recommendation.DECLINE],
    )
    assert res3.is_acceptable is False
    assert res3.is_false_approval is True
    assert res3.is_false_decline is False

    # Scenario 4: False Decline (predicted DECLINE when only APPROVE is allowed)
    res4 = evaluate_decision(
        predicted=Recommendation.DECLINE,
        strictest=Recommendation.APPROVE,
        acceptable=[Recommendation.APPROVE],
    )
    assert res4.is_acceptable is False
    assert res4.is_false_approval is False
    assert res4.is_false_decline is True


def test_confusion_matrix() -> None:
    pairs = [
        (Recommendation.APPROVE, Recommendation.APPROVE),
        (Recommendation.APPROVE, Recommendation.REVIEW),
        (Recommendation.DECLINE, Recommendation.DECLINE),
        (Recommendation.DECLINE, Recommendation.APPROVE),
    ]
    cm = compute_confusion_matrix(pairs)
    assert cm["APPROVE"]["APPROVE"] == 1
    assert cm["APPROVE"]["REVIEW"] == 1
    assert cm["DECLINE"]["DECLINE"] == 1
    assert cm["DECLINE"]["APPROVE"] == 1
    assert cm["REVIEW"]["REVIEW"] == 0


def test_citation_metrics() -> None:
    retrieved = [
        RetrievedChunkData(
            id="POL-BUR-001",
            title="CIBIL Score Floor",
            content="...",
            distance=0.1,
        ),
        RetrievedChunkData(
            id="POL-FOIR-001",
            title="FOIR Ceiling",
            content="...",
            distance=0.2,
        ),
    ]
    gold_ids = ["POL-BUR-001"]

    findings = [
        FindingData(
            label="Score check",
            severity=FindingSeverity.LOW,
            detail="Valid score",
            policy_ref="CIBIL Score Floor",  # in retrieved & in gold
        ),
        FindingData(
            label="FOIR check",
            severity=FindingSeverity.MEDIUM,
            detail="High FOIR",
            policy_ref="FOIR Ceiling",  # in retrieved, NOT in gold
        ),
        FindingData(
            label="Random check",
            severity=FindingSeverity.HIGH,
            detail="Hallucinated clause",
            policy_ref="NonExistent Policy",  # in neither
        ),
    ]

    res = evaluate_citations(findings, retrieved, gold_ids)
    assert res.total_findings == 3
    assert res.grounded_count == 2
    assert res.gold_count == 1
    assert round(res.grounded_rate, 2) == 0.67
    assert round(res.gold_rate, 2) == 0.33


def test_citation_empty_findings() -> None:
    res = evaluate_citations([], [], [])
    assert res.total_findings == 0
    assert res.grounded_rate == 1.0


def test_arithmetic_parsing() -> None:
    reasoning = (
        "Applicant net income is ₹100,000 with existing obligations of ₹10,000. "
        "At 14.5% interest rate, the proposed EMI of ₹17,210 is calculated for ₹500,000. "
        "Total debt obligations equal ₹27,210, resulting in a FOIR of 27.2%."
    )
    res = parse_reasoning_arithmetic(reasoning, oracle_emi=17210, oracle_foir=27.21)
    assert res.stated_emi == 17210
    assert res.emi_match is True
    assert res.stated_foir == 27.2
    assert res.foir_match is True

    # Formula-based FOIR reasoning
    formula_reasoning = (
        "Now compute FOIR/DTI: Income 107,832. Existing obligations 3,794. "
        "Proposed EMI 10,833. Total obligations = 14,627. FOIR = 14,627 / 107,832 ≈ 13.6%."
    )
    res2 = parse_reasoning_arithmetic(formula_reasoning, oracle_emi=10833, oracle_foir=13.56)
    assert res2.stated_foir == 13.6
    assert res2.foir_match is True


def test_arithmetic_parsing_mismatch_and_missing() -> None:
    reasoning = "Credit score is good, application is approved."
    res = parse_reasoning_arithmetic(reasoning, oracle_emi=15000, oracle_foir=30.0)
    assert res.stated_emi is None
    assert res.emi_match is False
    assert res.stated_foir is None
    assert res.foir_match is False


def test_arithmetic_parsing_case_0113() -> None:
    snippet = (
        "We need to assess Riya Joshi. Data: monthly income 86,729, existing obligations 10,154, "
        "loan amount 400,000 for 24 months. Need compute proposed EMI. "
        "FOIR: need proposed EMI. Without interest rate we cannot compute. "
        "Could compute approximate using simple assumption of 12% p.a. monthly rate 1% (0.01). "
        "EMI = 400,000*0.01*(1.01)^24 / ((1.01)^24 -1). "
        "EMI≈5080/0.27≈18815. That's high relative to income (86k). "
        "FOIR = (10,154+18,815)/86,729 = 28,969/86,729 ≈0.334 => 33.4% < 65% hard cap."
    )
    res = parse_reasoning_arithmetic(
        snippet, oracle_emi=19300, oracle_foir=33.96, loan_amount=400000, monthly_income=86729
    )
    assert res.stated_emi == 18815
    assert res.emi_stated is True
    assert res.stated_foir == 33.4
    assert res.foir_stated is True
    # 65% is rejected as policy threshold, 400k rejected as loan amount


def test_arithmetic_parsing_case_0226() -> None:
    snippet = (
        "We need to assess application against policy. Steps: calculate proposed EMI. "
        "Loan amount ₹11,98,269 over 60 months. Need interest rate? Not provided. "
        "Could approximate using simple division: EMI = 11,98,269 / 60 ≈ 19,971.15. "
        "Policy 3: FOIR for self-employed, but applicant is SALARIED, so policy not applicable. "
        "No FOIR requirement for salaried? Not provided. So skip. "
        "Since missing, we should flag REVIEW due to insufficient data to compute EMI precisely."
    )
    res = parse_reasoning_arithmetic(
        snippet, oracle_emi=28193, oracle_foir=28.2, loan_amount=1198269, monthly_income=111812
    )
    assert res.stated_emi == 19971
    assert res.emi_stated is True
    assert res.stated_foir is None
    assert res.foir_stated is False


def test_arithmetic_parsing_case_0237() -> None:
    snippet = (
        "Data: monthly income 124,000. Requested loan 500,000, tenure 24 months. Need EMI. "
        "Policy requires FOIR includes proposed EMI. Without interest rate, we cannot compute EMI. "
        "Could assume interest rate 12%? Not given. Probably need to flag missing data for EMI. "
        "Therefore we cannot compute FOIR. "
        "3. Unable to compute FOIR due to missing interest rate / EMI. "
        "Policy POL-FOIR-001 requires FOIR <=50% for salaried. "
        "Since data missing, recommend REVIEW."
    )
    res = parse_reasoning_arithmetic(
        snippet, oracle_emi=24125, oracle_foir=27.56, loan_amount=500000, monthly_income=124000
    )
    assert res.stated_emi == "not_stated"
    assert res.emi_cannot_compute is True
    assert res.stated_foir == "not_stated"
    assert res.foir_cannot_compute is True


def test_arithmetic_parsing_case_0161() -> None:
    snippet = (
        "Data: Monthly income 78,044. Requested 4,70,000 (470,000). Tenure 24 months. "
        "Compute EMI approx? Need to compute proposed EMI. Not given interest rate. "
        "We need to compute EMI using standard formula? Not given interest rate, "
        "but perhaps we can approximate using standard personal loan rate ~12% per annum? "
        "However we may not have enough data, so we should flag missing data for EMI calculation. "
        "But we can compute FOIR if we assume EMI? However can't assume. "
        "So we must flag missing EMI."
    )
    res = parse_reasoning_arithmetic(
        snippet, oracle_emi=22677, oracle_foir=51.7, loan_amount=470000, monthly_income=78044
    )
    assert res.stated_emi == "not_stated"
    assert res.emi_cannot_compute is True
    assert res.stated_foir == "not_stated"
    assert res.foir_cannot_compute is True


def test_arithmetic_parsing_case_0069() -> None:
    snippet = (
        "We need to assess the application. "
        "Compute proposed monthly EMI: amount 260,000 over 24 months. "
        "Might approximate principal/tenure as EMI = 260,000 / 24 ≈ 10,833.33. "
        "Use that as proposed EMI. "
        "Now compute FOIR/DTI: Income 107,832. Existing obligations 3,794. Proposed EMI 10,833. "
        "Total obligations = 14,627. FOIR = 14,627 / 107,832 ≈ 13.6%."
    )
    res = parse_reasoning_arithmetic(
        snippet, oracle_emi=12545, oracle_foir=15.15, loan_amount=260000, monthly_income=107832
    )
    assert res.stated_emi == 10833
    assert res.emi_stated is True
    assert res.stated_foir == 13.6
    assert res.foir_stated is True


def test_arithmetic_parsing_case_0048() -> None:
    snippet = (
        "EMI≈8382/0.27≈31,045. Actually that seems high. Let's compute more precisely: "
        "660,000*0.01=6,600; *1.27=8,382; /0.27=31,045. So EMI ~31k. "
        "Findings: "
        "- FOIR (calculated) 70% exceeds typical acceptable levels; policy for salaried not given."
    )
    res = parse_reasoning_arithmetic(
        snippet, oracle_emi=31845, oracle_foir=71.14, loan_amount=660000, monthly_income=93160
    )
    assert res.stated_emi == 31045
    assert res.emi_stated is True
    assert res.stated_foir == 70.0
    assert res.foir_stated is True

    # Also test "FOIR ... is 70%"
    snippet_is = "After reviewing the debt burden, the applicant FOIR is 70%."
    res_is = parse_reasoning_arithmetic(
        snippet_is, oracle_emi=31845, oracle_foir=71.14, loan_amount=660000, monthly_income=93160
    )
    assert res_is.stated_foir == 70.0
    assert res_is.foir_stated is True


def test_error_attribution() -> None:
    assert (
        attribute_error(
            e2e_is_correct=True,
            override_is_correct=True,
            extraction_matches_gold=True,
        )
        == ErrorAttributionType.NO_ERROR
    )
    assert (
        attribute_error(
            e2e_is_correct=False,
            override_is_correct=True,
            extraction_matches_gold=False,
        )
        == ErrorAttributionType.EXTRACTION_ERROR
    )
    assert (
        attribute_error(
            e2e_is_correct=False,
            override_is_correct=True,
            extraction_matches_gold=True,
        )
        == ErrorAttributionType.NONDETERMINISM
    )
    assert (
        attribute_error(
            e2e_is_correct=False,
            override_is_correct=False,
            extraction_matches_gold=False,
        )
        == ErrorAttributionType.ASSESSMENT_RETRIEVAL_ERROR
    )
    assert (
        attribute_error(
            e2e_is_correct=True,
            override_is_correct=False,
            extraction_matches_gold=False,
        )
        == ErrorAttributionType.ANOMALOUS_REGRESSION
    )
    assert (
        attribute_error(
            e2e_is_correct=True,
            override_is_correct=False,
            extraction_matches_gold=True,
        )
        == ErrorAttributionType.NONDETERMINISM
    )


def test_bootstrap_confidence_interval() -> None:
    # Empty
    assert bootstrap_confidence_interval([]) == (0.0, 0.0)

    # Identical values
    assert bootstrap_confidence_interval([1.0, 1.0, 1.0]) == (1.0, 1.0)

    # Heterogeneous sample
    data = [1.0] * 80 + [0.0] * 20  # Mean is 0.80
    low, high = bootstrap_confidence_interval(data, num_resamples=1000, seed=42)
    assert 0.70 <= low <= 0.80
    assert 0.80 <= high <= 0.90
    assert low < high


def test_retrieved_chunk_bracketed_prefix_mapping_from_debug_run() -> None:
    """Test chunk shaped exactly like the one in runs/debug-2.json.

    Verifies that bracketed prefix '[POL-FOIR-002]' maps to clause ID 'POL-FOIR-002'
    and scores accurately in retrieval and citation metrics, while unmapped chunks count as wrong.
    """
    debug_2_chunk = RetrievedChunkData(
        id="cmwhzf80o0002ogbnjyllubjh",
        title="[POL-FOIR-002] FOIR / debt-to-income ceiling for self-employed applicants",
        content=(
            "Fixed Obligation to Income Ratio (FOIR) including the proposed EMI must not "
            "exceed 45.0% of verified net monthly income for self-employed applicants. "
            "FOIR is computed as: FOIR = (Existing Monthly Obligations + Proposed EMI) / Net. "
            "Applications where self-employed FOIR exceeds 45.0% must be declined."
        ),
        distance=0.6140866990659609,
    )
    unmapped_chunk = RetrievedChunkData(
        id="cmwhzffake000ogbn00000000",
        title="Fabricated Unmapped Policy Chunk Title",
        content="This policy chunk is completely fabricated and has no clause ID prefix.",
        distance=0.88,
    )

    # Retrieval evaluation: debug_2_chunk matches POL-FOIR-002
    gold_clause_ids = ["POL-FOIR-002"]
    res_success = evaluate_retrieval(gold_clause_ids, [debug_2_chunk], k=1)
    assert res_success.hit is True
    assert res_success.recall_at_k == 1.0
    assert res_success.precision_at_k == 1.0
    assert res_success.mrr == 1.0

    # Unmapped chunk counts as wrong
    res_unmapped = evaluate_retrieval(gold_clause_ids, [unmapped_chunk], k=1)
    assert res_unmapped.hit is False
    assert res_unmapped.recall_at_k == 0.0
    assert res_unmapped.precision_at_k == 0.0
    assert res_unmapped.mrr == 0.0

    # Citation evaluation: finding citing POL-FOIR-002 is grounded against debug_2_chunk
    findings = [
        FindingData(
            label="Self-employed FOIR ceiling breached",
            severity="high",
            detail="FOIR exceeds 45% ceiling.",
            policy_ref="POL-FOIR-002",
        )
    ]
    citation_res = evaluate_citations(findings, [debug_2_chunk], gold_clause_ids)
    assert citation_res.grounded_count == 1
    assert citation_res.grounded_rate == 1.0
    assert citation_res.gold_count == 1
    assert citation_res.gold_rate == 1.0


def test_retrieval_at_4_computed_alongside_k_10() -> None:
    """When 10 chunks are retrieved, recall@4, precision@4, and decisive_hit@4 use top 4."""
    gold = ["POL-FOIR-001", "POL-BANK-001"]
    decisive = ["POL-BANK-001"]
    chunks = [
        "[POL-FOIR-001] FOIR",
        "[POL-DIST-001] Distractor 1",
        "[POL-DIST-002] Distractor 2",
        "[POL-DIST-003] Distractor 3",
        "[POL-DIST-004] Distractor 4",
        "[POL-BANK-001] Banking conduct",
        "[POL-DIST-005] Distractor 5",
        "[POL-DIST-006] Distractor 6",
        "[POL-DIST-007] Distractor 7",
        "[POL-DIST-008] Distractor 8",
    ]
    res = evaluate_retrieval(gold, chunks, decisive_clause_ids=decisive)
    assert res.k == 10
    assert res.recall_at_k == 1.0
    assert res.precision_at_k == 0.2
    assert res.decisive_hit is True
    assert res.recall_at_4 == 0.5
    assert res.precision_at_4 == 0.25
    assert res.decisive_hit_at_4 is False

