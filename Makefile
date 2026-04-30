PY    := $(shell pyenv which python3 2>/dev/null || python3)
VENV  := .venv
BIN   := $(VENV)/bin

.DEFAULT_GOAL := run

$(VENV)/pyvenv.cfg: pyproject.toml
	$(PY) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip -q
	$(BIN)/pip install -e ".[dev]" -q
	@touch $(VENV)/pyvenv.cfg

install: $(VENV)/pyvenv.cfg   ## Create .venv and install all dependencies

run: install                  ## Launch the GUI (default)
	$(BIN)/python -m ytdl

cli: install                  ## Run the CLI  — usage: make cli ARGS="URL [options]"
	$(BIN)/ytdl $(ARGS)

test: install                 ## Run the test suite
	$(BIN)/pytest tests/ -v

lint: install                 ## Lint with ruff
	$(BIN)/ruff check src tests

clean:                        ## Remove .venv and caches
	rm -rf $(VENV) dist *.egg-info src/*.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

.PHONY: install run cli test lint clean
