> Results previously shown here were synthetic and have been removed.

# Phase 4 Notes — Deterministic Metrics & Baseline Run Harness

## 1. What Was Built (In Plain English)

In Phase 4, we built the core deterministic measurement engine for CreditBench:

1. **Deterministic Metrics Suite (`src/creditbench/metrics/`)**:
   - **`extraction.py`**: Compares model-extracted financial figures with gold ground-truth fields (`monthly_income`, `monthly_obligations`, `average_bank_balance`, `bounced_payments`, `employment_type`, `credit_score`). Includes a null-handling check (ensuring that missing data in documents is correctly identified as null and not hallucinated with fake figures) and configurable numeric tolerance.
   - **`retrieval.py`**: Evaluates policy chunk retrieval against ground-truth applicable policy clause IDs using standard information retrieval metrics:
     - **Recall@k**: Proportion of all applicable gold clauses that appeared in the top-$k$ retrieved chunks ($k=4$).
     - **Precision@k**: Proportion of the top-$k$ retrieved chunks that were actually relevant.
     - **Mean Reciprocal Rank (MRR)**: Evaluates ranking quality by taking the reciprocal rank ($1 / \text{rank}$) of the first relevant policy clause.
     - **Hit Rate**: Binary check indicating whether at least one applicable clause was retrieved in top-$k$.
   - **`decision.py`**: Evaluates loan recommendations (`APPROVE`, `REVIEW`, `DECLINE`):
     - **Acceptable Accuracy**: Did the model pick an acceptable recommendation under policy discretion?
     - **Strict Accuracy**: Did the model pick the single strictest recommendation?
     - **False Approval Rate**: Did the model recommend `APPROVE` on a case where approval is disqualified?
     - **False Decline Rate**: Did the model recommend `DECLINE` on a prime applicant where decline is not permissible?
     - **Confusion Matrix**: Full $3 \times 3$ matrix showing gold versus predicted outcomes.
   - **`citation.py`**: Checks finding citations:
     - **Grounded Citation Share**: Ensures policy references cited by the LLM exist in the retrieved context (detecting citation hallucination).
     - **Gold Citation Share**: Checks if cited clauses align with true ground-truth policy clauses.
   - **`arithmetic.py`**: A best-effort regex parser that extracts stated proposed EMI and stated FOIR percentages from LLM prose reasoning and verifies them against true reducing-balance calculations from the oracle.
   - **`attribution.py`**: Categorizes the root cause of failures via paired execution:
     - `EXTRACTION_ERROR`: Case failed end-to-end, but succeeded when supplied with the gold extracted profile (proves extraction was the root cause).
     - `ASSESSMENT_RETRIEVAL_ERROR`: Case failed in both runs (proves retrieval or assessment reasoning failed even with perfect inputs).
     - `NO_ERROR`: Case succeeded end-to-end.
   - **`stats.py`**: Implements non-parametric percentile bootstrap ($B=1000$ resamples) to compute exact 95% confidence intervals $[CI_{lower}, CI_{upper}]$ on all headline rates.

2. **Runner & Report Generator (`src/creditbench/runner/`)**:
   - **`evaluator.py`**: Orchestrates running golden cases against CreditSense with paired executions, error attribution, progress logging, and dataset-level aggregation.
   - **`reporter.py`**: Generates a structured Markdown report (`report.md`) with headline metrics, confusion matrix, error attribution breakdown, latency distributions ($p_{50}$, $p_{95}$), and token consumption.
   - **`store.py`**: Extended to persist the complete run record (`run.json`) and Markdown summary (`report.md`) into `runs/<run_id>/`.

3. **CLI Command (`creditbench run golden`)**:
   - Added command with options:
     - `--cases <int>`: Evaluate a subset of cases.
     - `--run-id <str>`: Run identifier (defaults to `v1-baseline`).
     - `--yes / -y`: Skip the interactive call confirmation prompt.
     - `--no-override`: Run in end-to-end mode only.
   - Calculates and prints estimated external API calls beforehand.

---

## 2. How to Run It

### A. Run Linting and Type Checking
```bash
make lint
make typecheck
```

### B. Run Unit Tests
```bash
make test
```

### C. Run the Golden Evaluation Suite
```bash
# Smoke test on 2 cases
.venv/bin/creditbench run golden --cases 2 --yes

# Full evaluation run against CreditSense
.venv/bin/creditbench run golden --run-id v1-baseline --yes
```

---

## 3. Concepts Explained Simply

- **Null-Handling Accuracy**: When an applicant's bank statement has zero mandate bounces or an ITR is missing, does the extraction layer correctly return `None` (empty), or does it hallucinate a number (e.g. guessing 0 or 750)? Null-handling accuracy measures precision on missing data.
- **Error Attribution via Paired Overrides**: When an LLM rejects an applicant, was it because document extraction extracted wrong income figures, or because the underwriting prompt made a bad judgment? By running each case twice—once with raw documents, and once injecting the known-correct profile (`profileOverride`)—we mathematically isolate extraction bugs from underwriting bugs.
- **Percentile Bootstrap Confidence Intervals**: Rather than assuming metrics follow a normal bell curve, bootstrap resampling repeatedly draws 1,000 random samples with replacement from the test results to compute empirical 95% confidence bounds (`[low, high]`).

---

## 4. Known Limitations

- Running the full 250 cases in paired mode requires 500 pipeline executions. On live free-tier Groq and Cohere keys, rate-limiting and quota limits apply; CreditBench's on-disk cache stores every response by input hash to prevent burning quota on repeated runs.
