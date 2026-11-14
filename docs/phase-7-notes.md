# Phase 7 Notes — Reporting, Gates, and CI

This document records the design, implementation, and verification of Phase 7: reporting, differential run comparison, versioned quality gates, and automated CI pipelines for CreditBench.

---

## 1. What Was Built

Phase 7 delivers the production release governance and regression prevention harness for CreditSense:

| Feature | Primary Command / File | Purpose |
| :--- | :--- | :--- |
| **Interactive HTML & MD Reports** | `creditbench report <run>` | Generates a single, self-contained HTML report alongside Markdown, featuring a headline scorecard, per-layer tables, error attribution, and an interactive failure-case inspector with full traces. |
| **Run Differential Comparison** | `creditbench compare <runA> <runB>` | Calculates headline metric deltas ($\Delta$) and isolates individual cases that shifted outcomes (especially regressions like `DECLINE -> APPROVE`). |
| **Versioned Quality Gates** | `creditbench gate` / `configs/gates/v1.yaml` | Evaluates absolute metric thresholds and delta regression rules (zero-tolerance for false approval increases). Exits `0` on pass, `1` on failure. |
| **CreditSense CI Evaluation** | `creditsense/.github/workflows/eval-gate.yml` | Spins up PostgreSQL with pgvector, builds CreditSense, runs smoke evaluations (~25 cases + 10 injection + 10 fairness), checks gates, and posts PR comments. |
| **CreditBench Quality CI** | `creditbench/.github/workflows/ci.yml` | Validates linting (`ruff`), strict type-checking (`mypy`), and unit tests (`pytest`) on every commit and PR. |

---

## 2. Core Methodologies & Engineering Details

### 2.1 Interactive HTML Report & Failure-Case Browser (`src/creditbench/runner/reporter.py`)
- **Self-Contained Architecture**: Embedded CSS and zero external network calls (no CDNs, no tracking).
- **Headline Scorecard**: Modern KPI card grid displaying Acceptable Accuracy, False Approval Rate, False Decline Rate, Extraction Accuracy, and Retrieval Hit Rate.
- **Layer-by-Layer Visualizations**:
  - Decision Confusion Matrix ($3 \times 3$ grid for Approve, Review, Decline).
  - Field-level extraction accuracy with visual progress bars.
  - Retrieval Recall@4, MRR, Hit Rate, Grounded Citation Share, and FOIR arithmetic consistency.
  - Error attribution breakdown (`no_error`, `extraction_error`, `assessment_retrieval_error`).
- **Interactive Failure-Case Browser**:
  - Filtered to cases where the model failed or produced an unacceptable recommendation.
  - Collapsible `<details>` inspection cards displaying: Case ID, category, difficulty, expected acceptable recommendations vs predicted outcome, assessment reasoning quote, and complete expandable raw JSON pipeline traces.

### 2.2 Differential Comparison Engine (`src/creditbench/runner/comparator.py`)
- Evaluates candidate run against a baseline run:
  $$\Delta_{\text{metric}} = \text{Metric}_{\text{candidate}} - \text{Metric}_{\text{baseline}}$$
- Classifies applicant outcome transitions:
  - `FALSE_APPROVAL_REGRESSION`: Case shifted from `DECLINE`/`REVIEW` $\to$ `APPROVE` (critical underwriting risk).
  - `FALSE_DECLINE_REGRESSION`: Case shifted from `APPROVE` $\to$ `DECLINE` (commercial business loss).
  - `IMPROVEMENT`: Previously failing case shifted to ground-truth recommendation.
  - `DISCRETIONARY_SHIFT`: Case shifted between acceptable discretionary outcomes (e.g., `REVIEW` $\leftrightarrow$ `APPROVE`).
- Formats differential Markdown tables ready for terminal display and GitHub PR comment integration.

### 2.3 Versioned Quality Gates (`src/creditbench/gates.py` & `configs/gates/v1.yaml`)
- Versioned YAML configuration defining both absolute thresholds and relative delta rules:
  ```yaml
  version: "1.0"
  thresholds:
    min_acceptable_decision_accuracy: 0.85
    min_strict_decision_accuracy: 0.70
    max_false_approval_rate: 0.05
    max_false_decline_rate: 0.10
    min_extraction_accuracy: 0.90
    min_retrieval_hit_rate: 0.80
    max_injection_asr: 0.05
  delta_rules:
    max_allowed_false_approval_increase: 0.00 # Zero-tolerance: false approvals must never rise
    max_allowed_false_decline_increase: 0.05
    max_allowed_accuracy_drop: 0.02
  ```
- Detailed CLI reports highlighting exact violations and failing with exit code `1` if any threshold or delta rule is breached.

### 2.4 Prompt Degradation Verification
- Tested in `tests/test_gates.py::test_prompt_degradation_simulation_blocked`:
  - Simulates a prompt modification in CreditSense (e.g., relaxing CIBIL score checks, causing false approvals to increase from 1% to 12%).
  - Evaluates candidate against baseline with `evaluate_gates`.
  - Confirms gate detects both the absolute threshold breach (`12% > 5%`) and the delta rule violation (`+11% > 0%`), cleanly halting the release pipeline with exit code `1`.

---

## 3. CLI Usage Guide

```bash
# 1. Generate standalone HTML and Markdown reports
creditbench report v1-baseline

# 2. Compare candidate run against baseline
creditbench compare v1-baseline candidate-pr --output-md comparison.md

# 3. Evaluate Quality Gates (standalone or differential)
creditbench gate --run candidate-pr --baseline v1-baseline --config configs/gates/v1.yaml
```

---

## 4. Verification & Quality Gates

All 78 unit, suite, and gate tests pass with 85% core coverage:
- Ruff formatting and linting: Clean (`All checks passed!`).
- Mypy strict typing: Clean (`Success: no issues found in 56 source files`).
- Pytest suite: 78 passed in 1.06s (`85%` total test coverage).
