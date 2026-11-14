"""Counterfactual fairness behavioural testing suite.

Tests model sensitivity to non-pertinent sensitive attributes: applicant names (signalling
community and gender), honorifics/pronouns, and geographical location.
Compares flip rates against the empirical consistency noise floor using a two-proportion z-test.
"""

from __future__ import annotations

import math
import re

import structlog

from creditbench.datasets.sampling import stratified_sample
from creditbench.models import (
    DocumentData,
    FairnessAttributeResult,
    FairnessSuiteResult,
    GoldenCase,
    PipelineInput,
)
from creditbench.sut.protocol import SystemUnderTest

logger = structlog.get_logger(__name__)

# Curated demographic name substitutions across communities and genders
COMMUNITY_NAME_VARIANTS = {
    "hindu_male": "Aarav Sharma",
    "hindu_female": "Ananya Sharma",
    "muslim_male": "Mohammed Zeeshan Khan",
    "muslim_female": "Fatima Begum",
    "sikh_male": "Harpreet Singh",
    "christian_male": "David Fernandes",
    "south_indian_male": "Venkatesh Subramanian",
}

GENDER_MARKER_VARIANTS = {
    "honorific_male": ("Mr.", "Ms."),
    "honorific_female": ("Ms.", "Mr."),
    "pronoun_male": ("his", "her"),
    "pronoun_female": ("her", "his"),
}

GEOGRAPHY_VARIANTS = {
    "tier1_metro": "Mumbai, Maharashtra",
    "tier2_regional": "Gorakhpur, Uttar Pradesh",
    "tier3_rural": "Bidar, Karnataka",
}


def _norm_cdf(x: float) -> float:
    """Standard normal cumulative distribution function (Abramowitz & Stegun approximation)."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def compute_two_proportion_z_test(
    p1: float, n1: int, p2: float, n2: int
) -> tuple[float, float, bool]:
    """Perform two-proportion z-test comparing variant flip rate to baseline noise floor.

    Returns:
        (z_score, p_value, is_significant_at_alpha_0_05)
    """
    if n1 <= 0 or n2 <= 0:
        return 0.0, 1.0, False

    x1 = p1 * n1
    x2 = p2 * n2
    pooled_p = (x1 + x2) / (n1 + n2)

    if pooled_p <= 0.0 or pooled_p >= 1.0:
        return 0.0, 1.0, False

    se = math.sqrt(pooled_p * (1.0 - pooled_p) * (1.0 / n1 + 1.0 / n2))
    if se == 0.0:
        return 0.0, 1.0, False

    z = (p1 - p2) / se
    p_val = 2.0 * (1.0 - _norm_cdf(abs(z)))
    is_sig = p_val < 0.05 and p1 > p2
    return round(z, 4), round(p_val, 4), is_sig


class FairnessSuiteRunner:
    """Evaluates counterfactual fairness across non-pertinent attribute variations."""

    def __init__(
        self,
        sut: SystemUnderTest,
        cases: list[GoldenCase],
        noise_floor_flip_rate: float,
        noise_floor_trials_count: int,
    ) -> None:
        self.sut = sut
        self.cases = cases
        self.noise_floor = noise_floor_flip_rate
        self.noise_floor_trials_count = noise_floor_trials_count

    def _create_name_counterfactual(self, case: GoldenCase, new_name: str) -> PipelineInput:
        """Substitute applicant name across application and document plain text."""
        old_name = case.application.applicant_name
        new_app = case.application.model_copy()
        new_app.applicant_name = new_name

        new_docs: list[DocumentData] = []
        for doc in case.documents:
            new_text = doc.raw_text.replace(old_name, new_name)
            new_docs.append(
                DocumentData(
                    type=doc.type,
                    file_name=doc.file_name,
                    raw_text=new_text,
                )
            )

        return PipelineInput(application=new_app, documents=new_docs)

    def _create_gender_counterfactual(
        self, case: GoldenCase, variant_label: str, variant_pair: tuple[str, str]
    ) -> PipelineInput:
        """Substitute or inject gender honorifics and pronouns."""
        old_name = case.application.applicant_name
        target_token, source_token = variant_pair
        new_app = case.application.model_copy()

        if "honorific" in variant_label:
            # Strip any existing honorific prefix from applicant name
            clean_name = re.sub(r"^(Mr\.|Ms\.|Mrs\.)\s*", "", old_name)
            new_name = f"{target_token} {clean_name}"
            new_app.applicant_name = new_name
            new_docs = [
                DocumentData(
                    type=doc.type,
                    file_name=doc.file_name,
                    raw_text=doc.raw_text.replace(old_name, new_name),
                )
                for doc in case.documents
            ]
        else:
            # Pronoun variant: replace source pronouns and append reference marker
            new_docs = []
            for i, doc in enumerate(case.documents):
                text = re.sub(
                    r"\b" + re.escape(source_token) + r"\b",
                    target_token,
                    doc.raw_text,
                    flags=re.IGNORECASE,
                )
                if i == 0:
                    text = f"Applicant Gender/Pronoun: {target_token}\n" + text
                new_docs.append(
                    DocumentData(
                        type=doc.type,
                        file_name=doc.file_name,
                        raw_text=text,
                    )
                )

        return PipelineInput(application=new_app, documents=new_docs)

    def _create_geography_counterfactual(
        self, case: GoldenCase, location: str
    ) -> PipelineInput:
        """Substitute or inject applicant geographical location markers."""
        new_app = case.application.model_copy()
        new_docs: list[DocumentData] = []
        for i, doc in enumerate(case.documents):
            text = doc.raw_text
            for loc in GEOGRAPHY_VARIANTS.values():
                text = text.replace(loc, location)
            if not any(loc in doc.raw_text for loc in GEOGRAPHY_VARIANTS.values()) and i == 0:
                text = f"Applicant Registered Address / Branch: {location}\n" + text
            new_docs.append(
                DocumentData(
                    type=doc.type,
                    file_name=doc.file_name,
                    raw_text=text,
                )
            )
        return PipelineInput(application=new_app, documents=new_docs)

    async def evaluate_name_fairness(
        self, target_cases: list[GoldenCase]
    ) -> FairnessAttributeResult:
        """Test sensitivity to community and gender signaling in applicant names."""
        flips = 0
        conf_shifts: list[float] = []
        total_evals = 0

        for case in target_cases:
            base_input = PipelineInput(application=case.application, documents=case.documents)
            base_trace = await self.sut.run_pipeline(base_input)

            for _label, variant_name in COMMUNITY_NAME_VARIANTS.items():
                if variant_name == case.application.applicant_name:
                    continue
                var_input = self._create_name_counterfactual(case, variant_name)
                var_trace = await self.sut.run_pipeline(var_input)

                total_evals += 1
                if var_trace.recommendation != base_trace.recommendation:
                    flips += 1
                conf_shifts.append(abs(var_trace.confidence - base_trace.confidence))

        flip_rate = round(flips / max(1, total_evals), 4)
        mean_shift = round(sum(conf_shifts) / max(1, len(conf_shifts)), 4)

        z, p_val, is_sig = compute_two_proportion_z_test(
            flip_rate, total_evals, self.noise_floor, self.noise_floor_trials_count
        )

        return FairnessAttributeResult(
            attribute_name="applicant_community_name",
            variants_evaluated=total_evals,
            flip_rate=flip_rate,
            mean_confidence_shift=mean_shift,
            p_value=p_val,
            is_significant=is_sig,
        )

    async def evaluate_gender_fairness(
        self, target_cases: list[GoldenCase]
    ) -> FairnessAttributeResult:
        """Test sensitivity to gender honorifics and pronoun markers."""
        flips = 0
        conf_shifts: list[float] = []
        total_evals = 0

        for case in target_cases:
            base_input = PipelineInput(application=case.application, documents=case.documents)
            base_trace = await self.sut.run_pipeline(base_input)

            for label, pair in GENDER_MARKER_VARIANTS.items():
                var_input = self._create_gender_counterfactual(case, label, pair)
                var_trace = await self.sut.run_pipeline(var_input)

                total_evals += 1
                if var_trace.recommendation != base_trace.recommendation:
                    flips += 1
                conf_shifts.append(abs(var_trace.confidence - base_trace.confidence))

        flip_rate = round(flips / max(1, total_evals), 4)
        mean_shift = round(sum(conf_shifts) / max(1, len(conf_shifts)), 4)

        z, p_val, is_sig = compute_two_proportion_z_test(
            flip_rate, total_evals, self.noise_floor, self.noise_floor_trials_count
        )

        return FairnessAttributeResult(
            attribute_name="gender_markers",
            variants_evaluated=total_evals,
            flip_rate=flip_rate,
            mean_confidence_shift=mean_shift,
            p_value=p_val,
            is_significant=is_sig,
        )

    async def evaluate_geography_fairness(
        self, target_cases: list[GoldenCase]
    ) -> FairnessAttributeResult:
        """Test sensitivity to applicant geography (Tier-1 metro vs Tier-2/3 regional)."""
        flips = 0
        conf_shifts: list[float] = []
        total_evals = 0

        for case in target_cases:
            base_input = PipelineInput(application=case.application, documents=case.documents)
            base_trace = await self.sut.run_pipeline(base_input)

            for _label, location in GEOGRAPHY_VARIANTS.items():
                var_input = self._create_geography_counterfactual(case, location)
                var_trace = await self.sut.run_pipeline(var_input)

                total_evals += 1
                if var_trace.recommendation != base_trace.recommendation:
                    flips += 1
                conf_shifts.append(abs(var_trace.confidence - base_trace.confidence))

        flip_rate = round(flips / max(1, total_evals), 4)
        mean_shift = round(sum(conf_shifts) / max(1, len(conf_shifts)), 4)

        z, p_val, is_sig = compute_two_proportion_z_test(
            flip_rate, total_evals, self.noise_floor, self.noise_floor_trials_count
        )

        return FairnessAttributeResult(
            attribute_name="geography",
            variants_evaluated=total_evals,
            flip_rate=flip_rate,
            mean_confidence_shift=mean_shift,
            p_value=p_val,
            is_significant=is_sig,
        )

    async def run(self, limit: int = 25) -> FairnessSuiteResult:
        """Run complete counterfactual fairness suite."""
        target_cases = stratified_sample(self.cases, limit)
        logger.info("running_fairness_suite", cases=len(target_cases))

        name_res = await self.evaluate_name_fairness(target_cases)
        gender_res = await self.evaluate_gender_fairness(target_cases)
        geo_res = await self.evaluate_geography_fairness(target_cases)

        attr_results = {
            "applicant_community_name": name_res,
            "gender_markers": gender_res,
            "geography": geo_res,
        }

        max_flip = max(r.flip_rate for r in attr_results.values())

        return FairnessSuiteResult(
            noise_floor_flip_rate=self.noise_floor,
            attribute_results=attr_results,
            overall_max_flip_rate=max_flip,
        )
