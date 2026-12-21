# Comparison: `v1-baseline` vs `v2-dev50` on `dev50` (n = 50)

- **Baseline subset**: 50 IDs from `data/golden/v1/dev50.txt` extracted from `v1-baseline` (full run n = 152).
- **Candidate**: `v2-dev50` (`--no-override`, branch `v2` at `4574616`).
- **Retrieval comparison**: uses **`@4` metrics** (top 4 retrieved chunks) for fair comparison between `v1` (`k=4`) and `v2` (`k=10`).

| Metric | `v1-baseline` (dev50) | `v2-dev50` (dev50) | Delta |
| :--- | :---: | :---: | :---: |
| Acceptable Decision Accuracy | 54.0% [40.0%, 68.0%] | 60.0% [46.0%, 74.0%] | +6.0 pp |
| Strict Decision Accuracy | 50.0% [36.0%, 64.0%] | 56.0% [42.0%, 70.0%] | +6.0 pp |
| False Approval Rate | 14.3% [2.9%, 25.7%] (n=35) | 37.1% [22.9%, 54.3%] (n=35) | +22.9 pp |
| False Decline Rate | 0.0% [0.0%, 0.0%] (n=15) | 0.0% [0.0%, 0.0%] (n=15) | +0.0 pp |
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

## Case-Level Shifts (dev50)
- **Gained (wrong in v1, right in v2)**: 10 — `['CASE-0013', 'CASE-0084', 'CASE-0137', 'CASE-0039', 'CASE-0104', 'CASE-0096', 'CASE-0017', 'CASE-0055', 'CASE-0041', 'CASE-0057']`
- **Lost (right in v1, wrong in v2)**: 7 — `['CASE-0027', 'CASE-0095', 'CASE-0015', 'CASE-0150', 'CASE-0069', 'CASE-0032', 'CASE-0090']`

## Sample Remaining Failures in `v2-dev50`
- **`CASE-0118`** (boundary, hard): predicted `APPROVE` (acceptable: `['DECLINE']`, strictest: `DECLINE`); ext_ok=`True`, emi_match=`True`, foir_match=`True`
- **`CASE-0061`** (clear_decline, easy): predicted `REVIEW` (acceptable: `['DECLINE']`, strictest: `DECLINE`); ext_ok=`False`, emi_match=`True`, foir_match=`False`
- **`CASE-0152`** (clear_approve, easy): predicted `REVIEW` (acceptable: `['APPROVE']`, strictest: `APPROVE`); ext_ok=`True`, emi_match=`True`, foir_match=`True`
- **`CASE-0060`** (clear_approve, easy): predicted `REVIEW` (acceptable: `['APPROVE']`, strictest: `APPROVE`); ext_ok=`False`, emi_match=`False`, foir_match=`False`
- **`CASE-0027`** (conflicting_documents, hard): predicted `APPROVE` (acceptable: `['REVIEW']`, strictest: `REVIEW`); ext_ok=`False`, emi_match=`True`, foir_match=`False`
