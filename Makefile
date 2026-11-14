.PHONY: setup lint format typecheck test run-smoke run-full report clean

VENV := .venv
BIN := $(VENV)/bin
PYTHON := $(BIN)/python
UV := uv

setup:
	$(UV) venv --python 3.12
	$(UV) pip install -e ".[dev]"

lint:
	$(BIN)/ruff check src tests

format:
	$(BIN)/ruff format src tests

typecheck:
	$(BIN)/mypy src tests

test:
	$(BIN)/pytest --cov=src/creditbench --cov-report=term-missing tests

run-smoke:
	$(BIN)/creditbench ping

run-full:
	$(BIN)/creditbench ping

report:
	@echo "Reports are generated following suite runs in reports/"

clean:
	rm -rf .pytest_cache .coverage htmlcov .mypy_cache .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
