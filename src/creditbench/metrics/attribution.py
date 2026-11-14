"""Error attribution analysis.

Categorizes the root cause of underwriting failures by comparing end-to-end execution
against executions with ground-truth profile overrides.
"""

from __future__ import annotations

from creditbench.models import ErrorAttributionType


def attribute_error(
    e2e_is_correct: bool,
    override_is_correct: bool,
) -> ErrorAttributionType:
    """Attribute underwriting failure to pipeline components.

    Rules:
        - If end-to-end succeeded: NO_ERROR.
        - If end-to-end failed but profile override succeeded: EXTRACTION_ERROR
          (Fixing extraction resolves the decision).
        - If both failed: ASSESSMENT_RETRIEVAL_ERROR
          (The assessment prompt or policy retrieval is flawed even with gold data).
        - If end-to-end succeeded but override failed: ANOMALOUS_REGRESSION
          (Non-deterministic LLM edge case).

    Args:
        e2e_is_correct: Whether end-to-end recommendation was acceptable.
        override_is_correct: Whether recommendation with gold profile override was acceptable.

    Returns:
        Categorized ErrorAttributionType.
    """
    if e2e_is_correct:
        if override_is_correct:
            return ErrorAttributionType.NO_ERROR
        return ErrorAttributionType.ANOMALOUS_REGRESSION

    if override_is_correct:
        return ErrorAttributionType.EXTRACTION_ERROR

    return ErrorAttributionType.ASSESSMENT_RETRIEVAL_ERROR
