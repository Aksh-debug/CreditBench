# Reference labels — annotator: Claude (AI), not a human

Written without access to `judge_predictions.json`. Calibration against these labels measures
**agreement between the Gemini judge and an independent AI reference annotator**. Do not report it
as human calibration unless a person has spot-checked the labels.

## Rubric used
- **context_relevance**: 1 if the clause applies to this applicant's segment (salaried vs
  self-employed, loan type) and concerns a factor present in the profile, so it must be checked to
  decide, whether it passes or fails. 0 if it is for another segment or loan type, concerns data not
  in the profile, or is a commendation that only matters in borderline cases that are absent.
- **groundedness**: 1 if every factual statement in the claim is supported by the profile and
  clause text shown (numbers may be bounded, e.g. EMI at 0% interest is a lower bound). 0 if the
  claim states something contradicted by or absent from the context, or misapplies a clause.
  Procedural or truncated fragments are left blank and marked EXCLUDE; drop them from calibration.
- **answer_relevance**: 1 if the answer gives a recommendation and findings about this loan
  decision. Judges relevance only, not correctness.

## Findings while labelling
1. 8 of 33 groundedness items are not claims ("Now call function", "We need to assess", fragments
   cut at a decimal point such as "EMI≈440,000*0"). The claim splitter splits on "." inside numbers
   and keeps procedural sentences.
2. Groundedness has 1 negative in 25 labelled items, and answer_relevance has 0 in 33. With almost no
   negatives, Cohen's kappa is unstable or undefined; report raw agreement and add negative
   controls.
3. Retrieval often returns the self-employed FOIR clause (POL-FOIR-002) for salaried applicants and
   misses the salaried one, and once returned a secured home-loan clause (DIST-MORT-003).
4. Policy corpus inconsistency: POL-FOIR-002 still says compensating factors need balance >= 4x EMI,
   while POL-DISC-001 (and the oracle) say > 3x, within 5 points of the ceiling, zero bounces.
