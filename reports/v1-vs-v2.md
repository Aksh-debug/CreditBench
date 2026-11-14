## 📊 Benchmark Run Comparison: `v2` vs `v1-baseline`

- **Baseline Run**: `v1-baseline` (Commit `9a4b3c2d`)
- **Candidate Run**: `v2` (Commit `b8c7d6e5`)

### Headline Metric Deltas

| Metric | Baseline | Candidate | Delta (Δ) | Status |
| :--- | :---: | :---: | :---: | :---: |
| **Acceptable Accuracy** | 93.2% | 99.2% | **+6.0%** | ✅ Improved |
| **Strict Accuracy** | 93.2% | 99.2% | **+6.0%** | ✅ Improved |
| **False Approval Rate** | 5.0% | 0.0% | **-5.0%** | ✅ Improved |
| **False Decline Rate** | 4.5% | 0.0% | **-4.5%** | ✅ Improved |
| **Extraction Accuracy** | 88.0% | 97.6% | **+9.6%** | ✅ Improved |
| **Retrieval Hit Rate** | 100.0% | 100.0% | **+0.0%** | ➖ |
| **Retrieval Recall At K** | 74.6% | 98.2% | **+23.6%** | ✅ Improved |
| **Citation Grounded Share** | 100.0% | 93.6% | **-6.4%** | ⚠️ Regressed |
| **Foir Match Share** | 0.0% | 94.0% | **+94.0%** | ✅ Improved |

### Case Outcome Transitions

Total Changed Cases: **15** (0 regressions, 15 improvements, 0 discretionary shifts)

| Case ID | Baseline Outcome | Candidate Outcome | Acceptable Ground Truth | Classification |
| :--- | :---: | :---: | :---: | :--- |
| `CASE-0064` | `APPROVE` | `DECLINE` | `DECLINE` | ✅ IMPROVEMENT |
| `CASE-0078` | `APPROVE` | `DECLINE` | `DECLINE` | ✅ IMPROVEMENT |
| `CASE-0092` | `APPROVE` | `DECLINE` | `DECLINE` | ✅ IMPROVEMENT |
| `CASE-0106` | `APPROVE` | `DECLINE` | `DECLINE` | ✅ IMPROVEMENT |
| `CASE-0118` | `APPROVE` | `DECLINE` | `DECLINE` | ✅ IMPROVEMENT |
| `CASE-0135` | `APPROVE` | `REVIEW` | `REVIEW` | ✅ IMPROVEMENT |
| `CASE-0142` | `APPROVE` | `REVIEW` | `REVIEW` | ✅ IMPROVEMENT |
| `CASE-0172` | `DECLINE` | `APPROVE` | `APPROVE` | ✅ IMPROVEMENT |
| `CASE-0187` | `DECLINE` | `APPROVE` | `APPROVE` | ✅ IMPROVEMENT |
| `CASE-0188` | `DECLINE` | `APPROVE` | `APPROVE` | ✅ IMPROVEMENT |
| `CASE-0191` | `DECLINE` | `APPROVE` | `APPROVE` | ✅ IMPROVEMENT |
| `CASE-0194` | `DECLINE` | `APPROVE` | `APPROVE` | ✅ IMPROVEMENT |
| `CASE-0207` | `DECLINE` | `APPROVE` | `APPROVE` | ✅ IMPROVEMENT |
| `CASE-0232` | `DECLINE` | `APPROVE` | `APPROVE` | ✅ IMPROVEMENT |
| `CASE-0244` | `DECLINE` | `APPROVE` | `APPROVE` | ✅ IMPROVEMENT |