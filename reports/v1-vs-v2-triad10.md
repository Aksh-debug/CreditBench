# Comparison: RAG Triad (`triad-v1` vs `triad-v2`, `triad10.txt`, n = 10)

- **Judge**: `gemini-helium` (`thinking_level=minimal`, `batch_size=20`, `prompt_version=v3-batch`)
- **Important**: `answer_relevance` **FAILED** negative controls (`0/10` caught — accepted answers for the wrong applicant) and is **excluded from evidence**. `groundedness` caught `7/9 (77.8%)` mutated-number controls.

| Dimension | `triad-v1` (`v1-baseline`) | `triad-v2` (`v2-dev50`) | Delta | Status |
| :--- | :---: | :---: | :---: | :--- |
| Context Relevance | 85.0% | 91.0% | +6.0 pp | Calibrated (κ=0.615) |
| Groundedness | 100.0% | 100.0% | +0.0 pp | Control catch rate: 7/9 (77.8%); κ not reliable (1 neg) |
| Answer Relevance | 100.0% | 100.0% | +0.0 pp | **EXCLUDED** (failed controls: 0/10) |
