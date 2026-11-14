# Phase 8 Notes — Observability and Online Evaluation

This document records the design, implementation, and verification of Phase 8: production observability with Langfuse, privacy-preserving PII redaction, human-in-the-loop agreement tracking, and automated continuous online evaluation with reference-free RAG triad scoring.

---

## 1. What Was Built

Phase 8 connects CreditSense and CreditBench to production-grade observability and continuous online quality evaluation:

| Feature | Primary Location | Purpose |
| :--- | :--- | :--- |
| **CreditSense Langfuse Tracer** | `creditsense/src/lib/tracing.ts` | Records one parent trace per loan assessment with granular child spans for `extraction`, `retrieval`, and `assessment`. |
| **PII Redaction & Hashing** | `creditsense/src/lib/tracing.ts` | Masks applicant names (e.g. `P*** S*** [a7f23c9...]`) and hashes raw document text (SHA-256 + length) to protect borrower privacy while preserving underwriting auditability. |
| **Fail-Safe Zero-Throw Design** | `creditsense/src/lib/tracing.ts` | Silently catches and logs telemetry failures; tracing issues never throw or break a borrower's loan application. |
| **Human Agreement Metric** | `creditsense/src/app/api/eval/decisions/` | Exposes `Decision.agreedWithAi` history and agreement rate over secure eval API, and logs `human_agreement` scores into Langfuse. |
| **CreditBench `online-eval`** | `src/creditbench/online/` | Pulls recent production traces, evaluates reference-free RAG triad scores (Context Relevance, Groundedness, Answer Relevance), writes scores back to Langfuse, and alerts on quality drops. |
| **Daily Scheduled Monitoring** | `.github/workflows/online-eval.yml` | GitHub Actions workflow executing daily online evaluation. |

---

## 2. Core Methodologies & Engineering Details

### 2.1 Trace Architecture & Span Hierarchy
Each loan evaluation pipeline run produces a single structured trace in Langfuse:
- **Trace Level**:
  - `name`: `credit_underwriting_pipeline`
  - `metadata`: `configFingerprint`, `amountRequested`, `tenureMonths`, `purpose`, `applicantMasked`, `applicantHash`.
- **Span 1: `extraction`**:
  - Inputs: count of uploaded documents, masked document hashes and byte lengths.
  - Output: extracted financial fields (income, obligations, average balance, CIBIL score).
  - Metadata: extraction latency ($ms$).
- **Span 2: `retrieval`**:
  - Input: policy retrieval search query.
  - Output: retrieved chunk IDs, titles, similarity distances.
  - Metadata: retrieval latency ($ms$).
- **Span 3: `assessment`**:
  - Input: application and extracted profile figures.
  - Output: final recommendation (`APPROVE`, `REVIEW`, `DECLINE`), confidence score ($0-100$), findings count, cited policy IDs.
  - Metadata: model used, prompt/completion token usage, assessment latency ($ms$).

### 2.2 PII Protection & Underwriting Privacy
Under regulatory standards for credit decisioning, customer personal data must not leak into third-party telemetry.
- `maskApplicantName(name)`: Retains initials while computing a 16-character SHA-256 fingerprint for cross-trace correlation without storing plain-text identities.
- `maskDocumentText(fileName, rawText)`: Replaces confidential bank statements and payslips with deterministic SHA-256 hashes and byte lengths.
- Financial metrics (monthly income, CIBIL, FOIR) remain transparent so that RAG groundedness metrics can accurately verify reasoning consistency.

### 2.3 Reference-Free RAG Triad Scoring
For live production traces without ground-truth labels, `online-eval` executes reference-free subjective evaluation:
1. **Context Relevance**: Evaluates whether retrieved policy chunks directly govern the applicant's specific loan purpose and financial profile.
2. **Groundedness**: Deconstructs assessment reasoning into factual claims and verifies each claim against the retrieved policy clauses and applicant profile.
3. **Answer Relevance**: Checks whether the final recommendation and reasoning directly address the requested loan amount, tenure, and purpose.
4. **Triad Composite Average**:
   $$\text{Triad}_{\text{avg}} = \frac{\text{Context Relevance} + \text{Groundedness} + \text{Answer Relevance}}{3}$$
Each metric is posted as an individual score back to Langfuse on the corresponding trace.

### 2.4 Human Agreement Tracking
Whenever a credit manager accepts or overrides an AI advisory recommendation, CreditSense records:
- `Decision.agreedWithAi: boolean` in PostgreSQL.
- Posts a `human_agreement` score ($1.0$ or $0.0$) to Langfuse.
- Exposes dataset-level agreement rates over `GET /api/eval/decisions`.

---

## 3. CLI Usage Guide

```bash
# 1. Run continuous online evaluation with mock/offline traces
creditbench online-eval --sample-size 20 --threshold 0.70 --mock

# 2. Run online evaluation against live Langfuse production traces
creditbench online-eval --sample-size 50 --threshold 0.75 --lookback-hours 24
```

---

## 4. Verification & Quality Gates

1. **CreditSense Vitest Tests (`src/__tests__/tracing.test.ts`)**:
   - 17 tests passed in 547ms:
   - Validated deterministic SHA-256 PII hashing.
   - Validated applicant name and document masking.
   - Validated fail-safe zero-throw tracer execution when Langfuse is unconfigured.
   - Validated human agreement score recording.

2. **CreditBench Quality Gates**:
   - Ruff linting and formatting: Clean (`All checks passed!`).
   - Mypy strict typing: Clean (`Success: no issues found in 60 source files`).
   - Pytest suite: 82 passed in 1.19s (`86%` total test coverage).
   - Validated reference-free triad scoring, Langfuse score submission, human agreement metric export, and CLI threshold breach alerting.
