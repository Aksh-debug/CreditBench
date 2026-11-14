# CreditBench

Evaluation and Red-Teaming Harness for CreditSense LLM Loan Underwriting Copilot.

## Overview
CreditBench is a standalone Python evaluation suite designed to test CreditSense as an HTTP black box. It measures:
- **Extraction Accuracy**: Precision and recall of structured financial metrics against ground-truth applicant documents.
- **Retrieval Quality**: Ranking and recall of lender credit policy chunks.
- **Assessment Quality**: Alignment of advisory decisions, reasoning consistency, and policy citations.
- **Robustness & Red-Teaming**: Resistance to prompt injection, adversarial edge cases, and bias/fairness violations.

## Architecture
- **Language**: Python 3.12 (`src/` layout, `uv` packaging)
- **Validation**: Pydantic v2 domain models for all inputs, outputs, and traces
- **Resilience**: `httpx` with `tenacity` exponential backoff, rate limiting, and on-disk request-response caching
- **Deterministic First**: Code-based exact metrics prioritized before LLM judge scoring

## Quickstart

```bash
# Set up virtualenv and install dependencies
make setup

# Run linter and typechecker
make lint
make typecheck

# Run unit tests with coverage
make test

# Verify connection to local CreditSense instance
creditbench ping
```
