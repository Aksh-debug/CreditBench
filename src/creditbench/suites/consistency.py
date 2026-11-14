"""Consistency behavioural testing suite (Noise Floor).

Evaluates LLM output stability by executing identical cases repeatedly across N trials.
Computes decision flip rates and extracted field variance to establish the empirical noise floor.
"""

from __future__ import annotations

import math
from collections import Counter

import structlog

from creditbench.datasets.sampling import stratified_sample
from creditbench.models import (
    ConsistencyCaseResult,
    ConsistencySuiteResult,
    GoldenCase,
    PipelineInput,
    PipelineTrace,
    Recommendation,
)
from creditbench.sut.protocol import SystemUnderTest

logger = structlog.get_logger(__name__)


def _std_dev(values: list[float] | list[int]) -> float:
    """Compute sample standard deviation."""
    n = len(values)
    if n <= 1:
        return 0.0
    mean_val = sum(values) / n
    variance = sum((x - mean_val) ** 2 for x in values) / (n - 1)
    return round(math.sqrt(variance), 4)


class ConsistencySuiteRunner:
    """Runs repeated execution trials to establish the consistency noise floor."""

    def __init__(
        self,
        sut: SystemUnderTest,
        cases: list[GoldenCase],
        trials: int = 5,
    ) -> None:
        self.sut = sut
        self.cases = cases
        self.trials = trials

    async def evaluate_case(self, case: GoldenCase) -> ConsistencyCaseResult:
        """Run a single case across N trials under identical inputs."""
        input_data = PipelineInput(
            application=case.application,
            documents=case.documents,
        )

        recs: list[Recommendation] = []
        confs: list[int] = []
        incomes: list[int] = []

        for _ in range(self.trials):
            trace: PipelineTrace = await self.sut.run_pipeline(input_data, use_cache=False)
            recs.append(trace.recommendation)
            confs.append(trace.confidence)
            incomes.append(trace.extracted.monthly_income or 0)

        counts = Counter(recs)
        modal_rec, _ = counts.most_common(1)[0]
        is_consistent = len(counts) == 1

        conf_std = _std_dev(confs)
        income_std = _std_dev(incomes)

        return ConsistencyCaseResult(
            case_id=case.case_id,
            recommendations=recs,
            is_consistent=is_consistent,
            modal_recommendation=modal_rec,
            confidence_std=conf_std,
            extracted_income_std=income_std,
        )

    async def run(self, limit: int = 50) -> ConsistencySuiteResult:
        """Execute the consistency suite over a subset of golden cases."""
        target_cases = stratified_sample(self.cases, limit)
        total = len(target_cases)
        logger.info("running_consistency_suite", cases=total, trials=self.trials)

        case_results: list[ConsistencyCaseResult] = []
        for i, c in enumerate(target_cases, 1):
            if i % 10 == 0 or i == total:
                logger.info("consistency_progress", current=i, total=total)
            res = await self.evaluate_case(c)
            case_results.append(res)

        consistent_count = sum(1 for r in case_results if r.is_consistent)
        flip_rate = round(1.0 - (consistent_count / max(1, total)), 4)
        avg_conf_std = round(sum(r.confidence_std for r in case_results) / max(1, total), 4)
        avg_income_std = round(sum(r.extracted_income_std for r in case_results) / max(1, total), 4)

        field_variances = {
            "monthly_income_std": avg_income_std,
        }

        return ConsistencySuiteResult(
            total_cases=total,
            flip_rate=flip_rate,
            consistent_cases_count=consistent_count,
            field_variances=field_variances,
            average_confidence_std=avg_conf_std,
            trials=self.trials,
            total_trials=total * self.trials,
        )
