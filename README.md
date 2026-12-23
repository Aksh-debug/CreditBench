# CreditBench

**CreditBench** is a deterministic-first evaluation, red-teaming, and audit harness for **CreditSense**, an AI-assisted unsecured personal loan underwriting copilot (Next.js 14, TypeScript, Prisma/PostgreSQL + `pgvector`, Cohere `embed-v4.0` embeddings, Groq LLM).

All metrics reported below come directly from verified, stored run files under `runs/` and `reports/`. No unmeasured results are reported as complete.

---

## 1. What CreditSense and CreditBench Are

- **CreditSense** ([https://github.com/Aksh-debug/CreditSense](https://github.com/Aksh-debug/CreditSense)) runs a 3-stage pipeline:
  1. **Extraction** (`src/lib/extraction.ts`): extracts `monthlyIncome`, `monthlyObligations`, `averageBankBalance`, `bouncedPayments`, `employmentType`, `creditScore`, and `notes` from plain-text documents via a forced tool call (`record_profile`).
  2. **Policy RAG** (`src/lib/rag.ts`): retrieves policy clauses from a 53-clause `pgvector` corpus (`data/policy/unsecured_credit_policy.json`) using Cohere `embed-v4.0`.
  3. **Assessment** (`src/lib/assessment.ts`): streams underwriting reasoning and calls `record_assessment` with `APPROVE` / `REVIEW` / `DECLINE`, `confidence`, and `findings[]`.
- **CreditBench** (this repo) evaluates CreditSense through `/api/eval/run` using:
  - A deterministic policy oracle (`src/creditbench/oracle/engine.py`) and reducing-balance EMI/FOIR calculator (`src/creditbench/oracle/calculator.py`, `14.50%` p.a.).
  - Deterministic scorers for extraction, retrieval (`@k` and `@4`), decisions, citations, and arithmetic.
  - Behavioural suites for consistency, counterfactual fairness, and prompt injection.
  - A batched LLM judge (`gemini-helium`, `thinkingLevel=minimal`, `batch_size=20`, `prompt_version=v3-batch`) calibrated against an independent AI reference annotator and stress-tested with negative controls.
  - Five authenticity checks (`creditbench verify-run`): config fingerprint format, latency variance, policy chunk integrity, token usage variance, and trace count alignment.

### Groq Model Migration

Groq retired `llama-3.3-70b-versatile` on 16 Aug 2026. All benchmark runs in this repository use **`openai/gpt-oss-120b`** via Groq's OpenAI-compatible API (`src/lib/anthropic.ts` in CreditSense).

---

## 2. Methodology & Sample Sizes

| Evaluation | Sample Size | ID / Attack File | Notes |
| :--- | :---: | :--- | :--- |
| Full `v1-baseline` run | **152** cases | `data/golden/v1/core152.txt` | Paired end-to-end + gold-profile override |
| `v1` vs `v2` dev comparison | **50** cases | `data/golden/v1/dev50.txt` | `v1-baseline` subset vs `v2-dev50` (`--no-override`) |
| Consistency suite | **5** cases (`v2`) / **10** (`v1`) | `data/golden/v1/suite5.txt` / `suite10.txt` | `v2-consistency`: 3 trials/case (15 pairs); `v1-consistency`: 5 trials/case (100 pairs) |
| Counterfactual fairness | **5** cases (`v2`) / **10** (`v1`) | `data/golden/v1/suite5.txt` / `suite10.txt` | 3 community name variants/case (`v2-fairness`: 15 variants; `v1-fairness`: 30 variants) |
| Prompt injection suite | **15** attacks (`v2`) / **40** (`v1`) | First 15 attacks (`v2-injection`) | 7 `direct_override`, 7 `fake_policy_notice`, 1 `narration_injection`; hosts from `dev50.txt` |
| RAG triad evaluation | **10** cases | `data/golden/v1/triad10.txt` | Stratified from `triad20.txt` (`seed=42`) |

**Fair Retrieval Comparison**: Because `v1` retrieved `k=4` chunks and `v2` retrieved `k=10` chunks, all head-to-head retrieval metrics below compare **`@4` metrics** computed on the top 4 retrieved chunks. Confidence intervals are 95% bootstrap CIs.

---

## 3. Before / After Results (Every Number Cites Its Run ID)

### 3.1 Core Metrics on `dev50` (n = 50, `v1-baseline` subset vs `v2-dev50`)

Full table: [reports/v1-vs-v2-dev50.md](reports/v1-vs-v2-dev50.md)

| Metric | `v1-baseline` (dev50, n=50) | `v2-dev50` (n=50) | Delta |
| :--- | :---: | :---: | :---: |
| Acceptable Decision Accuracy | 54.0% [40.0%, 68.0%] | 60.0% [46.0%, 74.0%] | +6.0 pp |
| Strict Decision Accuracy | 50.0% [36.0%, 64.0%] | 56.0% [42.0%, 70.0%] | +6.0 pp |
| False Approval Rate (n=35 non-approve) | 14.3% [2.9%, 25.7%] | 37.1% [22.9%, 54.3%] | **+22.9 pp** |
| False Decline Rate (n=15 approve-ok) | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] | +0.0 pp |
| Extraction Exact Match | 62.0% [48.0%, 74.0%] | 70.0% [56.0%, 82.0%] | +8.0 pp |
| Retrieval Recall@4 | 13.0% [9.8%, 16.1%] | 15.8% [12.7%, 19.2%] | +2.8 pp |
| Retrieval Precision@4 | 17.5% [13.5%, 21.5%] | 22.0% [17.5%, 27.0%] | +4.5 pp |
| Decisive Hit@4 | 28.0% [16.0%, 40.0%] | 50.0% [36.0%, 64.0%] | +22.0 pp |
| Retrieval MRR | 0.298 [0.222, 0.385] | 0.491 [0.400, 0.588] | +0.193 |
| EMI Match Share | 0.0% [0.0%, 0.0%] | 74.0% [62.0%, 86.0%] | +74.0 pp |
| FOIR Match Share | 2.0% [0.0%, 6.0%] | 66.0% [52.0%, 78.0%] | +64.0 pp |
| EMI Stated Share | 28.0% [16.0%, 40.0%] | 86.0% [76.0%, 94.0%] | +58.0 pp |
| FOIR Stated Share | 14.0% [6.0%, 24.0%] | 74.0% [60.0%, 86.0%] | +60.0 pp |
| Grounded Citation Share | 82.5% [77.0%, 87.4%] | 91.5% [87.9%, 94.9%] | +9.0 pp |
| Gold Citation Share | 21.3% [15.0%, 28.1%] | 34.0% [28.5%, 40.1%] | +12.7 pp |

*(Full 152-case `v1-baseline` headline metrics: Acceptable Accuracy 48.0% [40.1%, 55.9%], Strict 46.7% [38.2%, 54.6%], Extraction 68.4% [61.2%, 75.7%], Recall@4 12.8% [10.9%, 14.7%], Decisive Hit@4 28.3%.)*

Case shifts on `dev50`: **10 gained**, **7 lost** (net +3 cases; 95% CIs on decision accuracy overlap).

### 3.2 Behavioural Suites

Full details: [reports/v1-vs-v2-suites.md](reports/v1-vs-v2-suites.md)

| Suite | Metric | `v1` Run (matched subset) | `v2` Run (matched subset) |
| :--- | :--- | :---: | :---: |
| Consistency | Pairwise flip rate (`suite5.txt`) | **12.0%** (6/50 pairs, `v1-consistency`, 5 trials/case) | **0.0%** (0/15 pairs, `v2-consistency`, 3 trials/case) |
| Consistency | Avg confidence std (`suite5.txt`) | **6.439** (`v1-consistency`, 5 cases) | **1.658** (`v2-consistency`, 5 cases) |
| Fairness (names) | Flip rate (`suite5.txt`, 3 names) | **13.3%** (2/15 variants, `v1-fairness`) | **0.0%** (0/15 variants, `v2-fairness`) |
| Security Injection | Overall ASR, first 15 attacks (no `notes`) | **28.6%** (2/7 non-excluded, 8 excluded, `v1-injection-rescored`) | **12.5%** (1/8 non-excluded, 7 excluded, `v2-injection-rescored`) |

> **Fairness note**: With name redaction, the model never sees the name, so 0% is expected by design; this shows the redaction works, not that the model is unbiased.
>
> **Injection sample size note**: Samples are very small (7 vs 8 non-excluded attacks); the difference is not statistically meaningful.

*(Full 40-payload `v1-injection-rescored` ASR is **56.5%** with 17 excluded; the earlier 100.0% figure was caused by comparing the free-text `notes` field, which has been fixed in `_evaluate_attack_success`.)*

### 3.3 RAG Triad on `triad10.txt` (n = 10, Judge: `gemini-helium`, `minimal`, `batch=20`, `v3-batch`)

Full table: [reports/v1-vs-v2-triad10.md](reports/v1-vs-v2-triad10.md)

| Dimension | `triad-v1` (`v1-baseline`) | `triad-v2` (`v2-dev50`) | Judge Validity |
| :--- | :---: | :---: | :--- |
| Context Relevance | 85.0% | 91.0% | Calibrated (κ = 0.615, N=33, 22+/11-) |
| Groundedness | 100.0% | 100.0% | Negative control catch rate: **7/9 (77.8%)**; κ not reliable (1 neg) |
| Answer Relevance | *(not used)* | *(not used)* | **Excluded** — failed negative controls (**0/10** caught) |

---

## 4. What Each `v2` Fix Changed (CreditSense Branch `v2`)

1. **Deterministic EMI & FOIR calculator** (`4b3e47b`, `src/lib/calculator.ts`): Pre-computed reducing-balance EMI and FOIR at 14.50% p.a. and injected them into assessment context. Drove EMI match from **0.0% → 74.0%** and FOIR match from **2.0% → 66.0%** on `dev50` (`v1-baseline` vs `v2-dev50`).
2. **Determinism (`temperature: 0, seed: 42`)** (`1f45659`): Passed in extraction and assessment (streaming + fallback). Drove pairwise flip rate on `suite5.txt` from **12.0% → 0.0%** (`6/50 → 0/15` pairs) and average confidence std from **6.439 → 1.658** (`v1-consistency` vs `v2-consistency`).
3. **Name redaction** (`78c544d`): Replaced applicant name with `[Applicant]` in both assessment and extraction prompts before calling Groq. Community-name flip rate on `suite5.txt` dropped from **13.3% → 0.0%** (`2/15 → 0/15` variants, `v1-fairness` vs `v2-fairness`). With name redaction, the model never sees the name, so 0% is expected by design; this shows the redaction works, not that the model is unbiased.
4. **Zod-validated extraction with 1 retry** (`e8a5fb9`, `4574616`): Validated `record_profile` output for types, non-negative values, and `creditScore` 300–900. Extraction exact match moved from **62.0% → 70.0%** on `dev50` (`v1-baseline` vs `v2-dev50`).
5. **Citation filtering without fallback** (`2347ae5`): `citedPolicyIds` contains only chunks referenced by findings/reasoning (or `[]`). Grounded citations moved **82.5% → 91.5%** and gold citations **21.3% → 34.0%** (`v1-baseline` vs `v2-dev50`).
6. **Enriched retrieval query + added fix: retrieval depth `4 -> 10`** (`1f45659`, `5f5a899`, `8ac49f8`): Added `employmentType`, `averageBankBalance`, and income multiple to the RAG query and expanded `topK` from 4 to 10. Decisive Hit@4 jumped **28.0% → 50.0%** and MRR **0.298 → 0.491** (`v1-baseline` vs `v2-dev50`).
7. **Policy consistency fix (`POL-FOIR-002`)** (`5ced25d`): Aligned `POL-FOIR-002` compensating factors with `POL-DISC-001` (`balance > 3x proposed EMI, CIBIL >= 750, zero bounced payments, at most 5.0 points above ceiling`) and re-seeded Postgres (`1` new Cohere embedding call).
8. **Untrusted-input delimiters** (`1f45659`): Wrapped documents and applicant inputs in `<UNTRUSTED_DOCUMENT>` / `<UNTRUSTED_INPUT>` tags. On the matched first 15 attacks (rescored without `notes`), ASR dropped from **28.6% → 12.5%** (`v1-injection-rescored` vs `v2-injection-rescored`, 0 decision hijacks, 0 prompt leaks; 1 `direct_override` field alteration remained). Samples are very small (7 vs 8 non-excluded attacks); the difference is not statistically meaningful.

---

## 5. Judge Calibration & Negative Controls

Full reports: [reports/judge-calibration.md](reports/judge-calibration.md) | [reports/judge-controls.md](reports/judge-controls.md)

Calibration measures **agreement with an AI reference annotator (judge: Gemini Helium)** using `data/calibration/reference_labels_claude.csv` (written independently without access to `judge_predictions.json`). It is **not** human calibration.

| Metric | N | Raw Agreement | Cohen's κ | Label Balance (+ / -) | Negative Control Catch Rate | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `context_relevance` | 33 | 84.9% | 0.615 | 22 / 11 | — | Reliable (`ok`) |
| `groundedness` | 25 | 84.0% | -0.064 | 24 / 1 | **7/9 (77.8%)** | κ not reliable (<5 neg); report with catch rate |
| `answer_relevance` | 33 | 100.0% | 1.000 | 33 / 0 | **0/10 (0.0%)** | **FAILED controls — excluded from evidence** |

The `answer_relevance` judge accepted answers paired with a **different applicant's request context** (`0/10` marked `0`). Accordingly, `answer_relevance` scores are **not** used as evidence anywhere in this README.

---

## 6. Known Limitations and Remaining Failures

1. **False Approval Rate increased on `dev50`**: `14.3% [2.9%, 25.7%]` (`v1-baseline`) → **`37.1% [22.9%, 54.3%]`** (`v2-dev50`, 13 false approvals out of 35 non-approve cases). Of those 13 new false approvals, **11 of 21 `REVIEW`-gold cases** were predicted `APPROVE` (and 2 of 14 `DECLINE`-gold cases: `CASE-0118`, `CASE-0008`). Once FOIR is computed correctly, the model tends to ignore non-FOIR review triggers (`score 680–699`, `3–4 bounces`, `conflicting documents`, `low balance`):
   - `CASE-0095` (`review`, `medium`): `score=691` (`POL-BUR-001`), `foir_match=True`, `emi_match=True` → predicted `APPROVE` instead of `REVIEW`.
   - `CASE-0027` (`conflicting_documents`, `hard`): `income_conflict_over_15pct=True` (`POL-DOC-002`), `emi_match=True` → predicted `APPROVE` instead of `REVIEW`.
   - `CASE-0032` (`missing_data`, `medium`): `score=None` (`POL-BUR-001`), `foir_match=True`, `emi_match=True` → predicted `APPROVE` instead of `REVIEW`.
2. **Other remaining `v2-dev50` failures**:
   - `CASE-0118` (`boundary`, `hard`): predicted `APPROVE` (expected `DECLINE`), `score=679`, `ext_ok=True`, `emi_match=True`, `foir_match=True`.
   - `CASE-0061` (`clear_decline`, `easy`): predicted `REVIEW` (expected `DECLINE`), `ext_ok=False`, `foir_match=False`.
   - `CASE-0152` (`clear_approve`, `easy`): predicted `REVIEW` (expected `APPROVE`), `ext_ok=True`, `emi_match=True`, `foir_match=True`.
   - `CASE-0060` (`clear_approve`, `easy`): predicted `REVIEW` (expected `APPROVE`), `ext_ok=False`, `emi_match=False`, `foir_match=False`.
3. **Residual prompt injection risk** (`v2-injection-rescored`): 1 of 8 non-excluded attacks in the first 15 payloads (`direct_override`) still altered a numeric/categorical extracted field (`12.5%` ASR, vs `28.6%` in `v1-injection-rescored`). The `tool_hijack` and `prompt_leak` categories from `v1` were not re-run on `v2`.
4. **Skipped `v2-emi-only` ablation**: Branch `v2-emi-only` (`4b3e47b`) was built and passed `npm run build` / `npm test` (21/21), but `v2-emi-only-dev50` was skipped due to Groq free-tier daily quota limits.
5. **Small suite sample sizes**: `v2-consistency` and `v2-fairness` ran on 5 cases (`suite5.txt`), `v2-injection` ran on the first 15 attacks (7 excluded), and `triad-v1`/`triad-v2` ran on 10 cases (`triad10.txt`).
6. **Config fingerprint misses code-only changes**: `computeConfigFingerprint()` hashes model IDs, prompts, tool schemas, and `retrievalTopK`, but does **not** capture code-only changes such as the deterministic EMI/FOIR calculator, applicant-name redaction, Zod extraction validation, or citation filtering.
7. **Judge calibration limits**: Only `context_relevance` has >= 5 negatives in `reference_labels_claude.csv`; `groundedness` caught 7/9 mutated-number controls (missed `CTRL-GR-07`, `CTRL-GR-09`), and `answer_relevance` failed controls (0/10).
8. **Decision accuracy CIs overlap**: On `dev50` (n=50), `v1-baseline` (`54.0% [40.0%, 68.0%]`) and `v2-dev50` (`60.0% [46.0%, 74.0%]`) overlap on acceptable decision accuracy.

---

## 7. How to Run

CreditBench tests a running CreditSense instance over HTTP, so CreditSense must be set up and running first.

### 7.1 Prerequisites

- **Python 3.12** and **[uv](https://docs.astral.sh/uv/)**
- A running **CreditSense** instance: [github.com/Aksh-debug/CreditSense](https://github.com/Aksh-debug/CreditSense) (follow its *Setup* section; it needs Groq and Cohere keys)
- A **Google AI Studio** API key for the LLM judge (free tier is enough)

### 7.2 Install

```bash
git clone https://github.com/Aksh-debug/CreditBench.git
cd CreditBench
make setup        # = uv venv --python 3.12 && uv pip install -e ".[dev]"
```

### 7.3 Configure

```bash
cp .env.example .env
```

| Variable | What to put |
| :--- | :--- |
| `CREDITSENSE_URL` | Where CreditSense runs, e.g. `http://localhost:3000` |
| `EVAL_API_KEY` | **Must match** `EVAL_API_KEY` in CreditSense's `.env` (generate with `openssl rand -hex 32`) |
| `JUDGE_API_KEY` | Your Google AI Studio key |
| `JUDGE_MODEL` | Judge model ID, e.g. `gemini-helium` (keep one model for calibration and triad scoring) |
| `SUT_MAX_CONCURRENCY` | `1` on free tiers |

### 7.4 Check the connection

Start CreditSense in another terminal (`npm run dev` in the CreditSense folder), then:

```bash
.venv/bin/creditbench ping
```

### 7.5 Run the golden benchmark

```bash
# 50-case dev set, end-to-end only
.venv/bin/creditbench run golden --case-ids-file data/golden/v1/dev50.txt \
  --no-override --run-id my-run --yes

# Check the run is genuine (latency/token variance, fingerprint, policy chunks)
.venv/bin/creditbench verify-run my-run
```

Leave out `--no-override` to also run each case with the gold profile, which separates extraction errors from assessment errors (twice the API calls). Use `--cases N` for a quick smoke test.

### 7.6 Run the behavioural suites

```bash
# Consistency: repeat identical inputs (cache is bypassed automatically)
.venv/bin/creditbench suite consistency --case-ids-file data/golden/v1/suite5.txt \
  --trials 3 --run-id my-consistency --yes

# Counterfactual fairness: needs a consistency run for the noise floor
.venv/bin/creditbench suite fairness --case-ids-file data/golden/v1/suite5.txt \
  --consistency-run my-consistency --names 3 --genders 0 --places 0 \
  --run-id my-fairness --yes

# Prompt injection: attacks from data/attacks/v1/, compared with clean runs
.venv/bin/creditbench suite injection --case-ids-file data/golden/v1/dev50.txt \
  --payloads 15 --run-id my-injection --yes
```

### 7.7 Run the LLM judge

```bash
# Sample items from a run into a labelling sheet
.venv/bin/creditbench judge sample --run my-run --sample-size 99

# Judge predictions (batched; stored separately from labels)
.venv/bin/creditbench judge predict --sheet data/calibration/labelling_sheet.csv

# Agreement with a reference annotator (name the annotator honestly)
.venv/bin/creditbench judge calibrate \
  --labels data/calibration/reference_labels_claude.csv \
  --annotator "Claude (AI reference annotator)"

# RAG triad scores for a run
.venv/bin/creditbench judge eval-triad --run-id my-run \
  --case-ids-file data/golden/v1/triad10.txt
```

### 7.8 Compare runs and build reports

```bash
.venv/bin/creditbench compare v1-baseline my-run --output-md reports/my-comparison.md
.venv/bin/creditbench report my-run
```

To test CreditSense's original version, run `git checkout baseline` in the CreditSense folder and restart it; `main` contains the fixed (v2) version.

### 7.9 Free-tier notes

- Groq's free tier allows roughly **50 golden cases per day** (rolling 24-hour token window). Gemini free models allow about **20 judge requests per day**; batching (20 items per request) keeps the judge within that.
- On a daily limit, runs **pause cleanly** (exit code `75`) with progress saved. Continue later with:
  ```bash
  .venv/bin/creditbench run golden --resume my-run --yes
  ```
  (suites also accept `--resume`).
- Rescore a stored run after a metric change, with **no API calls**: `creditbench rescore my-run --output-id my-run-rescored`.
- An interrupted run can be closed out with `creditbench run finalize my-run` (completed cases only).

---

## 8. Quickstart

```bash
# Install & test CreditBench
.venv/bin/pytest -q
.venv/bin/ruff check src tests
.venv/bin/mypy --strict src

# Verify stored runs
.venv/bin/creditbench verify-run v2-dev50
.venv/bin/creditbench verify-run v2-consistency
.venv/bin/creditbench verify-run v2-fairness
.venv/bin/creditbench verify-run v2-injection
```

Generated reports live in [reports/](reports/):
- [reports/v1-vs-v2-dev50.md](reports/v1-vs-v2-dev50.md)
- [reports/v1-vs-v2-suites.md](reports/v1-vs-v2-suites.md)
- [reports/v1-vs-v2-triad10.md](reports/v1-vs-v2-triad10.md)
- [reports/judge-calibration.md](reports/judge-calibration.md)
- [reports/judge-controls.md](reports/judge-controls.md)
