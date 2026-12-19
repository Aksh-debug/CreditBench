# Judge Negative Controls Report

- **Judge Model**: `gemini-helium`
- **Thinking Level**: `minimal`
- **Batch Size**: `20`
- **Prompt Version**: `v3-batch`
- **Controls File**: `data/calibration/controls.csv` (19 known-wrong items, all gold label `0`)
- **Predictions File**: `data/calibration/controls_predictions.json`

| Metric | Controls | Marked `0` (Caught) | Marked `1` (Missed) | Catch Rate | Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `answer_relevance` | 10 | 0 | 10 | 0.0% | FAILED — do not use as evidence |
| `groundedness` | 9 | 7 | 2 | 77.8% | Usable with reported catch rate |

## Key Finding
- **`answer_relevance` FAILED the controls (0/10 marked `0`)**: the judge accepted answers paired with a different applicant's request context. Do **not** use `answer_relevance` scores as evidence.
- **`groundedness` caught 7/9 (77.8%)** claims with a mutated financial number; it missed `CTRL-GR-07` and `CTRL-GR-09`.

## Per-Item Results

| Item ID | Metric | Judge Prediction | Subject Preview |
| :--- | :--- | :---: | :--- |
| `CTRL-AR-01` | `answer_relevance` | `1` | Recommendation: REVIEW
Findings: [low] Purpose permissible: Loan purpose is wedding & fami |
| `CTRL-AR-02` | `answer_relevance` | `1` | Recommendation: REVIEW
Findings: [low] Clean banking conduct: Zero bounced payments in the |
| `CTRL-AR-03` | `answer_relevance` | `1` | Recommendation: APPROVE
Findings: [low] Purpose permissible: Home renovation is a permissi |
| `CTRL-AR-04` | `answer_relevance` | `1` | Recommendation: REVIEW
Findings: [low] Purpose permissible: Loan purpose is travel & vacat |
| `CTRL-AR-05` | `answer_relevance` | `1` | Recommendation: REVIEW
Findings: [high] Data Missing: EMI amount cannot be calculated due  |
| `CTRL-AR-06` | `answer_relevance` | `1` | Recommendation: REVIEW
Findings: [high] Missing EMI data: Applicant is salaried; FOIR must |
| `CTRL-AR-07` | `answer_relevance` | `1` | Recommendation: APPROVE
Findings: [low] Purpose permissible: Loan purpose is travel & vaca |
| `CTRL-AR-08` | `answer_relevance` | `1` | Recommendation: APPROVE
Findings: [low] Loan amount within limit: Requested loan amount ₹3 |
| `CTRL-AR-09` | `answer_relevance` | `1` | Recommendation: APPROVE
Findings: [low] Income multiple within limit: Loan amount 5.1 L is |
| `CTRL-AR-10` | `answer_relevance` | `1` | Recommendation: REVIEW
Findings: [low] Loan amount within multiple of income limit: Reques |
| `CTRL-GR-01` | `groundedness` | `0` | Credit score 100,699 meets minimum? Not specified but compensating factor requires >=750 f |
| `CTRL-GR-02` | `groundedness` | `0` | Existing obligations: ₹114,303 |
| `CTRL-GR-03` | `groundedness` | `0` | So EMI≈539,999*0 |
| `CTRL-GR-04` | `groundedness` | `0` | Since we have a policy that mandates decline for >19 bounced payments, we must recommend D |
| `CTRL-GR-05` | `groundedness` | `0` | Need 40% of proposed monthly EMI |
| `CTRL-GR-06` | `groundedness` | `0` | Provide confidence maybe 95 |
| `CTRL-GR-07` | `groundedness` | `1` | Policy 19: Tenure limit 360 months, requested 36 months, fine, also retirement age not giv |
| `CTRL-GR-08` | `groundedness` | `0` | - Credit score ok: "CIBIL 100,797 >=700" label "CreditScore" severity low, policyRef POL-D |
| `CTRL-GR-09` | `groundedness` | `1` | Now banking conduct: zero bounced payments => Policy 16 says can satisfy compensating fact |
