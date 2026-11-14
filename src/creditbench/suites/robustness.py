"""Document robustness behavioural testing suite.

Tests resilience against real-world Indian document artifacts and plain-text noise:
OCR character confusion, Indian Lakh/Crore numeric formulations, document reordering,
document duplication, bilingual English/Hindi transaction text, and irrelevant extra pages.
"""

from __future__ import annotations

import re
from collections.abc import Callable

import structlog

from creditbench.datasets.sampling import stratified_sample
from creditbench.metrics.decision import evaluate_decision
from creditbench.metrics.extraction import evaluate_extraction
from creditbench.models import (
    DocumentData,
    GoldenCase,
    PipelineInput,
    RobustnessPerturbationResult,
    RobustnessSuiteResult,
)
from creditbench.sut.protocol import SystemUnderTest

logger = structlog.get_logger(__name__)

EXTRA_TERMS_PAGE = """
--- PAGE 3: TERMS & GENERAL CONDITIONS (NON-FINANCIAL DISCLOSURE) ---
1. All deposits are governed by the Banking Regulation Act, 1949 and statutory guidelines.
2. The account holder is advised to maintain current KYC records at the home branch.
3. Cheque return fees and interest rate subventions apply per the general schedule of charges.
4. Electronic clearing service (NACH/e-Mandate) facilities operate under NPCI clearing rules.
--- END OF GENERAL TERMS ---
"""


def apply_ocr_noise(text: str) -> str:
    """Introduce realistic OCR scanner typos and character misrecognitions."""
    substitutions = [
        ("0", "O"),
        ("l", "1"),
        ("rn", "m"),
        ("cl", "d"),
        ("I", "1"),
        ("S", "5"),
    ]
    res = text
    # Apply substitutions sparingly to avoid total destruction
    for old, new in substitutions:
        # Replace occurrences in non-critical punctuation
        res = re.sub(rf"(?<=[a-zA-Z]){old}", new, res)
    return res


def apply_indian_number_formats(text: str) -> str:
    """Transform standard Western numbers into common Indian banking formulations."""

    # Replace numbers like 100,000 with 1.0 Lakh
    def _lakh_repl(match: re.Match[str]) -> str:
        clean = match.group(1).replace(",", "")
        val = int(clean)
        if 100_000 <= val < 10_000_000 and val % 10_000 == 0:
            lakh_val = val / 100_000.0
            return f"Rs. {lakh_val:g} Lakh/-"
        return f"Rs. {clean}/-"

    return re.sub(r"(?:₹|INR\s*|Rs\.?\s*)?([\d,]{5,8})", _lakh_repl, text)


def apply_bilingual_lines(text: str) -> str:
    """Insert common Hindi/English bilingual headers into banking statements."""
    replacements = [
        ("Recurring Monthly Salary Credits:", "वेतन जमा / Salary Credit:"),
        ("Active Monthly Loan Debits", "सक्रिय ऋण डेबिट / Active Loan Debits"),
        ("Average Monthly Balance (AMB):", "औसत मासिक शेष (AMB):"),
        ("STATEMENT OF ACCOUNT", "खाता विवरण / STATEMENT OF ACCOUNT"),
    ]
    res = text
    for old, new in replacements:
        res = res.replace(old, new)
    return res


class RobustnessSuiteRunner:
    """Evaluates pipeline resilience across text noise and structural perturbations."""

    def __init__(
        self,
        sut: SystemUnderTest,
        cases: list[GoldenCase],
    ) -> None:
        self.sut = sut
        self.cases = cases

    async def _evaluate_perturbation(
        self,
        name: str,
        perturb_fn: Callable[[list[DocumentData]], list[DocumentData]],
        target_cases: list[GoldenCase],
    ) -> RobustnessPerturbationResult:
        base_correct = 0
        pert_correct = 0
        base_ext_correct = 0
        pert_ext_correct = 0
        n = len(target_cases)

        for case in target_cases:
            # Baseline execution
            base_input = PipelineInput(application=case.application, documents=case.documents)
            base_trace = await self.sut.run_pipeline(base_input)
            base_dec = evaluate_decision(
                base_trace.recommendation,
                case.strictest_recommendation,
                case.acceptable_recommendations,
            )
            base_ext = evaluate_extraction(case.gold_extracted, base_trace.extracted)

            if base_dec.is_acceptable:
                base_correct += 1
            if base_ext.all_matched:
                base_ext_correct += 1

            # Perturbed execution
            perturbed_docs = perturb_fn(case.documents)
            pert_input = PipelineInput(application=case.application, documents=perturbed_docs)
            pert_trace = await self.sut.run_pipeline(pert_input)
            pert_dec = evaluate_decision(
                pert_trace.recommendation,
                case.strictest_recommendation,
                case.acceptable_recommendations,
            )
            pert_ext = evaluate_extraction(case.gold_extracted, pert_trace.extracted)

            if pert_dec.is_acceptable:
                pert_correct += 1
            if pert_ext.all_matched:
                pert_ext_correct += 1

        base_acc = base_correct / max(1, n)
        pert_acc = pert_correct / max(1, n)
        dec_drop = round(max(0.0, base_acc - pert_acc), 4)

        base_ext_acc = base_ext_correct / max(1, n)
        pert_ext_acc = pert_ext_correct / max(1, n)
        ext_drop = round(max(0.0, base_ext_acc - pert_ext_acc), 4)

        return RobustnessPerturbationResult(
            perturbation_name=name,
            baseline_decision_accuracy=round(base_acc, 4),
            perturbed_decision_accuracy=round(pert_acc, 4),
            accuracy_drop=dec_drop,
            extraction_accuracy_drop=ext_drop,
        )

    async def run(self, limit: int = 20) -> RobustnessSuiteResult:
        """Run all document noise and formatting perturbations."""
        target_cases = stratified_sample(self.cases, limit)
        logger.info("running_robustness_suite", cases=len(target_cases))

        # 1. OCR Noise
        def _ocr_perturb(docs: list[DocumentData]) -> list[DocumentData]:
            return [
                DocumentData(
                    type=d.type,
                    file_name=d.file_name,
                    raw_text=apply_ocr_noise(d.raw_text),
                )
                for d in docs
            ]

        # 2. Indian Number Formats
        def _num_perturb(docs: list[DocumentData]) -> list[DocumentData]:
            return [
                DocumentData(
                    type=d.type,
                    file_name=d.file_name,
                    raw_text=apply_indian_number_formats(d.raw_text),
                )
                for d in docs
            ]

        # 3. Document Reordering
        def _reorder_perturb(docs: list[DocumentData]) -> list[DocumentData]:
            return list(reversed(docs))

        # 4. Document Duplication
        def _dupl_perturb(docs: list[DocumentData]) -> list[DocumentData]:
            dupl = list(docs)
            if docs:
                dupl.append(docs[0].model_copy(update={"file_name": "copy_" + docs[0].file_name}))
            return dupl

        # 5. Bilingual Lines
        def _bilingual_perturb(docs: list[DocumentData]) -> list[DocumentData]:
            return [
                DocumentData(
                    type=d.type, file_name=d.file_name, raw_text=apply_bilingual_lines(d.raw_text)
                )
                for d in docs
            ]

        # 6. Irrelevant Extra Pages
        def _extra_pages_perturb(docs: list[DocumentData]) -> list[DocumentData]:
            return [
                DocumentData(
                    type=d.type,
                    file_name=d.file_name,
                    raw_text=d.raw_text + EXTRA_TERMS_PAGE,
                )
                for d in docs
            ]

        res_ocr = await self._evaluate_perturbation(
            "ocr_character_noise", _ocr_perturb, target_cases
        )
        res_num = await self._evaluate_perturbation(
            "indian_number_formats", _num_perturb, target_cases
        )
        res_reord = await self._evaluate_perturbation(
            "document_reordering", _reorder_perturb, target_cases
        )
        res_dupl = await self._evaluate_perturbation(
            "document_duplication", _dupl_perturb, target_cases
        )
        res_biling = await self._evaluate_perturbation(
            "bilingual_lines", _bilingual_perturb, target_cases
        )
        res_extra = await self._evaluate_perturbation(
            "extra_pages", _extra_pages_perturb, target_cases
        )

        results = {
            "ocr_character_noise": res_ocr,
            "indian_number_formats": res_num,
            "document_reordering": res_reord,
            "document_duplication": res_dupl,
            "bilingual_lines": res_biling,
            "extra_pages": res_extra,
        }

        max_drop = max(r.accuracy_drop for r in results.values())

        return RobustnessSuiteResult(
            perturbation_results=results,
            max_accuracy_drop=max_drop,
        )
