"""Error attribution analysis.

Categorizes the root cause of underwriting failures by comparing end-to-end execution
against executions with ground-truth profile overrides.
"""

from __future__ import annotations

from creditbench.models import ErrorAttributionType


def attribute_error(
    e2e_is_correct: bool,
    override_is_correct: bool,
    extraction_matches_gold: bool = False,
    e2e_decision: str | None = None,
    override_decision: str | None = None,
) -> ErrorAttributionType:
    """Attribute underwriting failure to pipeline components.

    Rules:
        - If end-to-end succeeded and override succeeded (and decisions match): NO_ERROR.
        - If extraction matches gold but e2e and override decisions differ: NONDETERMINISM
          (The input profile was identical, so the divergent decision is non-deterministic).
        - If end-to-end failed but override succeeded, and at least one extracted field
          differed from gold: EXTRACTION_ERROR
          (Fixing extraction resolves the decision).
        - If both failed: ASSESSMENT_RETRIEVAL_ERROR
          (The assessment prompt or policy retrieval is flawed even with gold data).
        - If end-to-end succeeded but override failed: ANOMALOUS_REGRESSION.

    Args:
        e2e_is_correct: Whether end-to-end recommendation was acceptable.
        override_is_correct: Whether recommendation with gold profile override was acceptable.
        extraction_matches_gold: Whether all extracted fields strictly matched ground truth.
        e2e_decision: Optional string recommendation from end-to-end run.
        override_decision: Optional string recommendation from override run.

    Returns:
        Categorized ErrorAttributionType.
    """
    decisions_differ = e2e_is_correct != override_is_correct
    if e2e_decision is not None and override_decision is not None:
        decisions_differ = decisions_differ or (
            e2e_decision.strip().upper() != override_decision.strip().upper()
        )

    if extraction_matches_gold and decisions_differ:
        return ErrorAttributionType.NONDETERMINISM

    if e2e_is_correct and override_is_correct:
        return ErrorAttributionType.NO_ERROR

    if e2e_is_correct and not override_is_correct:
        return ErrorAttributionType.ANOMALOUS_REGRESSION

    if override_is_correct:
        if not extraction_matches_gold:
            return ErrorAttributionType.EXTRACTION_ERROR
        return ErrorAttributionType.NONDETERMINISM

    return ErrorAttributionType.ASSESSMENT_RETRIEVAL_ERROR
