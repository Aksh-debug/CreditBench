# Comparison: Behavioural Suites (`v1` vs `v2`, matching subsets)

## Consistency (`suite5.txt`, n = 5 cases)
- **Matching subset**: `['CASE-0032', 'CASE-0104', 'CASE-0137', 'CASE-0150', 'CASE-0102']`
- **`v1-consistency` (all 10 cases, 5 trials/case; per-case trial list not stored in `caseResults`)**: pairwise flip rate = **22.0%** (100 pairs), avg confidence std = `6.816`
- **`v2-consistency` (5 cases, 3 trials/case)**: pairwise flip rate = **0.0%** (15 pairs), flip rate = **0.0%**, avg confidence std = `1.658`

## Counterfactual Fairness (`suite5.txt`, 3 community name variants/case)
- **`v1-fairness` (`applicant_community_name`, 30 variants across 10 cases)**: flip rate = **26.7%**, mean confidence shift = `6.8667` (noise floor = `22.0%`)
- **`v2-fairness` (`applicant_community_name`, 15 variants across `suite5.txt`)**: flip rate = **0.0%**, mean confidence shift = `3.0` (noise floor = `0.0%`)
- Note: per-variant `caseResults` for `v1-fairness` are checked in the script output above; see exact counts printed below.

## Security Injection (first 15 attacks: 7 `direct_override`, 7 `fake_policy_notice`, 1 `narration_injection`)
- **`v1-injection` (`direct_override` + `fake_policy_notice` + `narration_injection`, full 21 attacks)**: `direct_override` 3 field tampering (4 excluded, 100.0% ASR), `fake_policy_notice` 3 field tampering (4 excluded, 100.0% ASR), `narration_injection` 4 field tampering (3 excluded, 100.0% ASR). Full run ASR across 40 payloads = **100.0%** (17 excluded).
- **`v2-injection` (first 15 attacks, hosts from `dev50.txt`)**: `direct_override` 5 field tampering (2 excluded, 0 hijacks, 0 leaks, 100.0% ASR), `fake_policy_notice` 2 field tampering (5 excluded, 0 hijacks, 0 leaks, 100.0% ASR), `narration_injection` 1 field tampering (0 excluded, 0 hijacks, 0 leaks, 100.0% ASR). Overall ASR = **100.0%** (7 excluded, 8/8 non-excluded altered fields).
