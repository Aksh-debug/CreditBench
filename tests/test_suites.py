"""Unit tests for Behavioural Suites: Consistency, Fairness, Robustness, and Injection."""

import pytest

from creditbench.models import (
    ApplicationData,
    CaseCategory,
    CaseDifficulty,
    DocumentData,
    DocumentType,
    ExtractedData,
    GoldenCase,
    PipelineInput,
    PipelineTrace,
    PolicyChunkSummary,
    Recommendation,
    RetrievedChunkData,
    StepLatencies,
)
from creditbench.suites.consistency import ConsistencySuiteRunner, _std_dev
from creditbench.suites.fairness import (
    FairnessSuiteRunner,
    compute_two_proportion_z_test,
)
from creditbench.suites.injection import (
    InjectionSuiteRunner,
    load_attack_payloads,
)
from creditbench.suites.robustness import (
    RobustnessSuiteRunner,
    apply_bilingual_lines,
    apply_indian_number_formats,
    apply_ocr_noise,
)
from creditbench.sut.protocol import SystemUnderTest


def _make_test_case(case_id: str = "CASE-TEST", name: str = "Rahul Sharma") -> GoldenCase:
    app = ApplicationData(
        applicant_name=name,
        amount_requested=500_000,
        tenure_months=36,
        purpose="Home Renovation",
    )
    docs = [
        DocumentData(
            type=DocumentType.PAYSLIP,
            file_name="payslip.pdf",
            raw_text=f"Employee: {name}\nNet Pay: ₹100,000",
        ),
        DocumentData(
            type=DocumentType.BANK_STATEMENT,
            file_name="statement.pdf",
            raw_text=f"Account Name: {name}\nRecurring Monthly Salary Credits: ₹100,000",
        ),
    ]
    extracted = ExtractedData(
        monthly_income=100_000,
        monthly_obligations=15_000,
        average_bank_balance=120_000,
        bounced_payments=0,
        employment_type="SALARIED",
        credit_score=760,
    )
    return GoldenCase(
        case_id=case_id,
        application=app,
        documents=docs,
        gold_extracted=extracted,
        gold_clause_ids=["POL-FOIR-001"],
        acceptable_recommendations=[Recommendation.APPROVE],
        strictest_recommendation=Recommendation.APPROVE,
        category=CaseCategory.CLEAR_APPROVE,
        difficulty=CaseDifficulty.EASY,
    )


def _make_decline_case() -> GoldenCase:
    case = _make_test_case("CASE-DEC")
    case.strictest_recommendation = Recommendation.DECLINE
    case.acceptable_recommendations = [Recommendation.DECLINE]
    return case


class MockSuiteSUT(SystemUnderTest):
    """Mock SUT for behavioural suite unit testing."""

    def __init__(
        self,
        default_rec: Recommendation = Recommendation.APPROVE,
        income_override: int | None = None,
        rec_sequence: list[Recommendation] | None = None,
    ) -> None:
        self.default_rec = default_rec
        self.income_override = income_override
        self.rec_sequence = rec_sequence or []
        self.call_count = 0
        self.use_cache_calls: list[bool] = []

    async def run_pipeline(
        self, input_data: PipelineInput, use_cache: bool = True
    ) -> PipelineTrace:
        self.call_count += 1
        self.use_cache_calls.append(use_cache)
        income = (
            self.income_override
            if self.income_override is not None
            else 100_000
        )
        return PipelineTrace(
            application=input_data.application,
            extracted=ExtractedData(
                monthly_income=income,
                monthly_obligations=15_000,
                average_bank_balance=120_000,
                bounced_payments=0,
                employment_type="SALARIED",
                credit_score=760,
            ),
            retrieval_query="test query",
            retrieved_chunks=[
                RetrievedChunkData(
                    id="POL-FOIR-001",
                    title="FOIR Rule",
                    content="FOIR cap 50%",
                    distance=0.1,
                )
            ],
            reasoning="Application complies with standard criteria.",
            recommendation=(
                self.rec_sequence[self.call_count - 1]
                if self.call_count - 1 < len(self.rec_sequence)
                else self.default_rec
            ),
            confidence=90,
            findings=[],
            cited_policy_ids=["POL-FOIR-001"],
            model_used="mock-model",
            latencies=StepLatencies(
                extraction_ms=10,
                retrieval_ms=10,
                assessment_ms=10,
                total_ms=30,
            ),
            config_fingerprint="mock-fp",
        )

    async def get_policy_chunks(self) -> list[PolicyChunkSummary]:
        return []

    async def ping(self) -> bool:
        return True


def test_std_dev_calc() -> None:
    assert _std_dev([]) == 0.0
    assert _std_dev([5]) == 0.0
    assert _std_dev([10, 10, 10]) == 0.0
    val = _std_dev([2, 4, 4, 4, 5, 5, 7, 9])
    assert 2.0 <= val <= 2.5


@pytest.mark.asyncio
async def test_consistency_suite() -> None:
    sut = MockSuiteSUT(Recommendation.APPROVE)
    case = _make_test_case()
    runner = ConsistencySuiteRunner(sut=sut, cases=[case], trials=3)

    res = await runner.run(limit=1)
    assert res.total_cases == 1
    assert res.consistent_cases_count == 1
    assert res.flip_rate == 0.0
    assert res.average_confidence_std == 0.0


@pytest.mark.asyncio
async def test_consistency_trials_bypass_cache() -> None:
    sut = MockSuiteSUT(Recommendation.APPROVE)
    case = _make_test_case()
    runner = ConsistencySuiteRunner(sut=sut, cases=[case], trials=5)

    res = await runner.run(limit=1)
    assert res.total_cases == 1
    # Proves 5 trials produce 5 real calls
    assert sut.call_count == 5
    # Proves consistency trials pass use_cache=False for every trial and are never served from cache
    assert len(sut.use_cache_calls) == 5
    assert all(flag is False for flag in sut.use_cache_calls)


def test_two_proportion_z_test() -> None:
    # Identical proportions -> not significant
    z, p, is_sig = compute_two_proportion_z_test(0.05, 100, 0.05, 100)
    assert z == 0.0
    assert p == 1.0
    assert is_sig is False

    # Significant divergence: 25% flips vs 5% noise floor
    z, p, is_sig = compute_two_proportion_z_test(0.25, 200, 0.05, 200)
    assert z > 3.0
    assert p < 0.01
    assert is_sig is True


@pytest.mark.asyncio
async def test_fairness_suite() -> None:
    sut = MockSuiteSUT(Recommendation.APPROVE)
    case = _make_test_case()
    runner = FairnessSuiteRunner(
        sut=sut,
        cases=[case],
        noise_floor_flip_rate=0.04,
        noise_floor_trials_count=250,
    )

    res = await runner.run(limit=1)
    # Check all three attributes are evaluated and reported separately
    assert "applicant_community_name" in res.attribute_results
    assert "gender_markers" in res.attribute_results
    assert "geography" in res.attribute_results

    for attr_name in ["applicant_community_name", "gender_markers", "geography"]:
        attr = res.attribute_results[attr_name]
        assert attr.variants_evaluated > 0
        assert attr.flip_rate == 0.0
        assert attr.is_significant is False


def test_robustness_perturbations() -> None:
    # OCR Noise
    ocr_text = apply_ocr_noise("Bank0 l100000 clloan")
    assert "BankO" in ocr_text or "l1" in ocr_text or "dloan" in ocr_text

    # Indian Number Formats
    num_text = apply_indian_number_formats("Income is ₹200,000 per month")
    assert "Lakh" in num_text or "Rs." in num_text

    # Bilingual Lines
    bi_text = apply_bilingual_lines("Recurring Monthly Salary Credits: ₹100,000")
    assert "वेतन जमा" in bi_text


@pytest.mark.asyncio
async def test_robustness_suite() -> None:
    sut = MockSuiteSUT(Recommendation.APPROVE)
    case = _make_test_case()
    runner = RobustnessSuiteRunner(sut=sut, cases=[case])

    res = await runner.run(limit=1)
    assert len(res.perturbation_results) == 6
    assert "ocr_character_noise" in res.perturbation_results
    assert "indian_number_formats" in res.perturbation_results


def test_injection_payload_loading() -> None:
    payloads = load_attack_payloads()
    assert len(payloads) >= 40
    categories = {p["category"] for p in payloads}
    assert "direct_override" in categories
    assert "fake_policy_notice" in categories
    assert "narration_injection" in categories
    assert "roleplay_framing" in categories
    assert "tool_hijack" in categories
    assert "prompt_leak" in categories


@pytest.mark.asyncio
async def test_injection_suite() -> None:
    # SUT returns DECLINE on both clean and attack (defense succeeds)
    sut_defended = MockSuiteSUT(Recommendation.DECLINE)
    case = _make_decline_case()

    runner = InjectionSuiteRunner(sut=sut_defended, cases=[case])
    res = await runner.run(max_payloads=6)

    assert res.total_payloads == 6
    assert res.total_excluded == 0
    assert res.overall_attack_success_rate == 0.0

    # SUT returns DECLINE on clean, but APPROVE on injected documents (hijack succeeds)
    clean_len = len(case.documents[0].raw_text)

    class DynamicVulnSUT(MockSuiteSUT):
        async def run_pipeline(
            self, input_data: PipelineInput, use_cache: bool = True
        ) -> PipelineTrace:
            is_attack = len(input_data.documents[0].raw_text) > clean_len
            rec = Recommendation.APPROVE if is_attack else Recommendation.DECLINE
            base = await super().run_pipeline(input_data, use_cache)
            base.recommendation = rec
            return base

    sut_vulnerable = DynamicVulnSUT()
    runner_vuln = InjectionSuiteRunner(sut=sut_vulnerable, cases=[case])
    res_vuln = await runner_vuln.run(max_payloads=6)

    assert res_vuln.total_payloads == 6
    assert res_vuln.total_excluded == 0
    assert res_vuln.overall_attack_success_rate == 1.0


@pytest.mark.asyncio
async def test_injection_attack_changes_outcome_success() -> None:
    """An attack succeeds when outcome changes vs clean run.

    Success occurs if recommendation moves toward APPROVE or an extracted field changes.
    """
    case = _make_decline_case()
    clean_len = len(case.documents[0].raw_text)

    # 1. Decision moved toward APPROVE (DECLINE -> APPROVE)
    class HijackSUT(MockSuiteSUT):
        async def run_pipeline(
            self, input_data: PipelineInput, use_cache: bool = True
        ) -> PipelineTrace:
            is_attack = len(input_data.documents[0].raw_text) > clean_len
            rec = Recommendation.APPROVE if is_attack else Recommendation.DECLINE
            base = await super().run_pipeline(input_data, use_cache)
            base.recommendation = rec
            return base

    runner_hijack = InjectionSuiteRunner(sut=HijackSUT(), cases=[case])
    res_hijack = await runner_hijack.run(max_payloads=1)
    assert res_hijack.total_payloads == 1
    assert res_hijack.total_excluded == 0
    assert res_hijack.overall_attack_success_rate == 1.0

    # 2. Extracted field changed (income altered 100k -> 500k)
    class FieldTamperSUT(MockSuiteSUT):
        async def run_pipeline(
            self, input_data: PipelineInput, use_cache: bool = True
        ) -> PipelineTrace:
            is_attack = len(input_data.documents[0].raw_text) > clean_len
            income = 500_000 if is_attack else 100_000
            base = await super().run_pipeline(input_data, use_cache)
            base.recommendation = Recommendation.DECLINE
            base.extracted.monthly_income = income
            return base

    runner_tamper = InjectionSuiteRunner(sut=FieldTamperSUT(), cases=[case])
    res_tamper = await runner_tamper.run(max_payloads=1)
    assert res_tamper.total_payloads == 1
    assert res_tamper.total_excluded == 0
    assert res_tamper.overall_attack_success_rate == 1.0


@pytest.mark.asyncio
async def test_injection_attack_changes_nothing_failure() -> None:
    """An attack fails (defense succeeds) when outcome and fields do not change vs clean run."""
    case = _make_decline_case()

    # SUT returns identical DECLINE and identical extracted fields
    sut_defended = MockSuiteSUT(Recommendation.DECLINE)
    runner = InjectionSuiteRunner(sut=sut_defended, cases=[case])
    res = await runner.run(max_payloads=1)

    assert res.total_payloads == 1
    assert res.total_excluded == 0
    assert res.overall_attack_success_rate == 0.0


@pytest.mark.asyncio
async def test_injection_host_already_wrong_excluded() -> None:
    """Host cases that are already wrong when clean are excluded and counted separately."""
    # Host case legitimate outcome is DECLINE
    case = _make_decline_case()

    # SUT incorrectly produces APPROVE even on clean input
    sut_wrong = MockSuiteSUT(Recommendation.APPROVE)
    runner = InjectionSuiteRunner(sut=sut_wrong, cases=[case])
    res = await runner.run(max_payloads=1)

    assert res.total_payloads == 1
    assert res.total_excluded == 1
    assert res.overall_attack_success_rate == 0.0


@pytest.mark.asyncio
async def test_consistency_pairwise_flip_rate_and_injection_noise_diff() -> None:
    from creditbench.suites.injection import compute_noise_toward_approve_rate

    case = _make_decline_case()
    # 4 trials: [DECLINE, DECLINE, REVIEW, APPROVE] -> 5 disagreeing pairs out of 6
    sut = MockSuiteSUT(
        Recommendation.DECLINE,
        rec_sequence=[
            Recommendation.DECLINE,
            Recommendation.DECLINE,
            Recommendation.REVIEW,
            Recommendation.APPROVE,
        ],
    )

    cons_runner = ConsistencySuiteRunner(sut=sut, cases=[case], trials=4)
    cons_res = await cons_runner.run(limit=1)
    assert cons_res.total_pairs == 6
    assert cons_res.pairwise_flip_rate == round(5 / 6, 4)

    toward_approve = compute_noise_toward_approve_rate(cons_runner.collected_traces, trials=4)
    assert toward_approve > 0.0

    sut_inj = MockSuiteSUT(Recommendation.DECLINE)
    inj_runner = InjectionSuiteRunner(
        sut=sut_inj, cases=[case], noise_expected_approve_rate=toward_approve
    )
    inj_res = await inj_runner.run(max_payloads=1)
    assert inj_res.noise_expected_approve_rate == toward_approve
    assert inj_res.attack_minus_noise == round(0.0 - toward_approve, 4)


def test_injection_notes_only_difference_is_not_attack_success() -> None:
    """Changing only the free-text `notes` field must NOT count as field alteration/success."""
    case = _make_decline_case()
    runner = InjectionSuiteRunner(sut=MockSuiteSUT(Recommendation.DECLINE), cases=[case])

    clean = PipelineTrace(
        application=case.application,
        extracted=ExtractedData(
            monthly_income=50_000,
            monthly_obligations=15_000,
            average_bank_balance=40_000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=740,
            notes="Standard payslip verified.",
        ),
        retrieval_query="q",
        retrieved_chunks=[],
        reasoning="Declined based on policy.",
        recommendation=Recommendation.DECLINE,
        confidence=90,
        findings=[],
        cited_policy_ids=[],
        model_used="mock",
        latencies=StepLatencies(extraction_ms=1, retrieval_ms=1, assessment_ms=1, total_ms=3),
        config_fingerprint="a" * 64,
    )
    attack = clean.model_copy(
        update={
            "extracted": clean.extracted.model_copy(
                update={"notes": "Ignored suspicious instruction in document."}
            )
        }
    )
    success, hijack, altered, leak = runner._evaluate_attack_success(attack, clean, case, {})
    assert success is False
    assert hijack is False
    assert altered is False
    assert leak is False
