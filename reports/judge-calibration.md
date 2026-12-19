# Judge Calibration Report

- **Annotator**: Claude (AI reference annotator) — not human calibration
- **Judge Model**: `gemini-helium`
- **Thinking Level**: `minimal`
- **Batch Size**: `20`
- **Prompt Version**: `v3-batch`
- **Predictions File**: `data/calibration/judge_predictions.json` (99 entries)
- **Labels File**: `data/calibration/reference_labels_claude.csv` (empty/EXCLUDE rows dropped)

| Metric | N | Raw Agreement | Cohen's κ | Label Balance (+ / -) | Dev κ | Held-Out κ | Reliability Note |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `answer_relevance` | 33 | 100.0% | 1.000 | 33 / 0 | 1.000 | 1.000 | kappa not reliable: too few negatives (<5) |
| `context_relevance` | 33 | 84.9% | 0.615 | 22 / 11 | 0.600 | 0.611 | ok |
| `groundedness` | 25 | 84.0% | -0.064 | 24 / 1 | 0.000 | -0.083 | kappa not reliable: too few negatives (<5) |

## Interpretation Notes
- `reference_labels_claude.csv` was written by an independent AI reference annotator without access to `judge_predictions.json`. Report this as **agreement with an AI reference annotator (judge: Gemini Helium)**.
- `answer_relevance` (0 negatives) and `groundedness` (1 negative) have fewer than 5 negatives, so Cohen's κ is not reliable for those two metrics.
- See `reports/judge-controls.md` for known-wrong negative control catch rates.
