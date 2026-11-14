"""Evaluation metrics package for CreditBench."""

from creditbench.metrics.arithmetic import parse_reasoning_arithmetic
from creditbench.metrics.attribution import attribute_error
from creditbench.metrics.citation import evaluate_citations
from creditbench.metrics.decision import compute_confusion_matrix, evaluate_decision
from creditbench.metrics.extraction import evaluate_extraction
from creditbench.metrics.retrieval import evaluate_retrieval
from creditbench.metrics.stats import bootstrap_confidence_interval

__all__ = [
    "attribute_error",
    "bootstrap_confidence_interval",
    "compute_confusion_matrix",
    "evaluate_citations",
    "evaluate_decision",
    "evaluate_extraction",
    "evaluate_retrieval",
    "parse_reasoning_arithmetic",
]
