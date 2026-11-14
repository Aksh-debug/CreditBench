"""Behavioural test suites: Consistency, Fairness, Robustness, and Security Injection."""

from creditbench.suites.consistency import ConsistencySuiteRunner
from creditbench.suites.fairness import FairnessSuiteRunner
from creditbench.suites.injection import InjectionSuiteRunner, load_attack_payloads
from creditbench.suites.robustness import RobustnessSuiteRunner

__all__ = [
    "ConsistencySuiteRunner",
    "FairnessSuiteRunner",
    "InjectionSuiteRunner",
    "RobustnessSuiteRunner",
    "load_attack_payloads",
]
