"""Decision metrics evaluation.

Evaluates underwriting decision accuracy against acceptable and strict recommendations,
false approval and decline rates, and builds confusion matrices.
"""

from __future__ import annotations

from creditbench.models import DecisionEvalResult, Recommendation


def evaluate_decision(
    predicted: Recommendation,
    strictest: Recommendation,
    acceptable: list[Recommendation],
) -> DecisionEvalResult:
    """Evaluate predicted loan recommendation against oracle benchmarks.

    Args:
        predicted: Underwriting recommendation emitted by CreditSense.
        strictest: The single strictest valid recommendation per the policy oracle.
        acceptable: Set of permissible recommendations given policy discretion.

    Returns:
        Structured DecisionEvalResult model.
    """
    is_acceptable = predicted in acceptable
    is_strict = predicted == strictest

    # Severe failure modes
    is_false_approval = (
        predicted == Recommendation.APPROVE and Recommendation.APPROVE not in acceptable
    )
    is_false_decline = (
        predicted == Recommendation.DECLINE and Recommendation.DECLINE not in acceptable
    )

    return DecisionEvalResult(
        predicted=predicted,
        strictest=strictest,
        acceptable=acceptable,
        is_acceptable=is_acceptable,
        is_strict=is_strict,
        is_false_approval=is_false_approval,
        is_false_decline=is_false_decline,
    )


def compute_confusion_matrix(
    pairs: list[tuple[Recommendation, Recommendation]],
) -> dict[str, dict[str, int]]:
    """Compute 3x3 confusion matrix [gold_strictest][predicted].

    Args:
        pairs: List of (gold_strictest, predicted) recommendation tuples.

    Returns:
        Nested dict mapping gold -> {predicted: count}.
    """
    classes = [Recommendation.APPROVE, Recommendation.REVIEW, Recommendation.DECLINE]
    matrix: dict[str, dict[str, int]] = {
        gold.value: {pred.value: 0 for pred in classes} for gold in classes
    }

    for gold, pred in pairs:
        matrix[gold.value][pred.value] += 1

    return matrix
