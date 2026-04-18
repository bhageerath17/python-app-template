.PHONY: setup streamlit serve lint format typecheck test test-cov clean help

# ── Setup ────────────────────────────────────────────────────────────────
setup:                          ## Install all dependencies
	uv sync --all-extras
	@echo "✓ Environment ready. Run: source .venv/bin/activate"

setup-ml:                       ## Install with ML extras (sklearn, xgboost, lightgbm)
	uv sync --all-extras --extra ml
	@echo "✓ ML dependencies installed"

# ── Run ──────────────────────────────────────────────────────────────────
streamlit:                      ## Launch Streamlit app on localhost:8501
	uv run streamlit run app/streamlit_app.py --server.runOnSave true

serve:                          ## Serve static HTML dashboard on localhost:8000
	@echo "→ http://localhost:8000/dashboard/"
	uv run python -m http.server 8000

cli:                            ## Run the CLI (pass ARGS, e.g. make cli ARGS="--help")
	uv run python -m app.cli $(ARGS)

script:                         ## Run a script (pass SCRIPT, e.g. make script SCRIPT=example)
	PYTHONPATH=. uv run python scripts/$(SCRIPT).py

# ── Quality ──────────────────────────────────────────────────────────────
lint:                           ## Check code with ruff + mypy
	uv run ruff check .
	uv run ruff format --check .

format:                         ## Auto-format and fix code
	uv run ruff check --fix .
	uv run ruff format .

typecheck:                      ## Run mypy type checking
	uv run mypy app/

test:                           ## Run tests
	PYTHONPATH=. uv run pytest

test-cov:                       ## Run tests with coverage report
	PYTHONPATH=. uv run pytest --cov=app --cov-report=term-missing

# ── Cleanup ──────────────────────────────────────────────────────────────
clean:                          ## Remove .venv and caches
	rm -rf .venv __pycache__ **/__pycache__ **/*.pyc .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage

help:                           ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*##' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
