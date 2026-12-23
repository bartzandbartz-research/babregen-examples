.DEFAULT_GOAL := help
.PHONY: help sync test regen-check regen-eval lint demo score guard

# `uv run` starts a command in the environment of this project. Set RUN= (empty) to use
# the babregen and pytest on the PATH.
RUN ?= uv run

help:  ## Show available targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

sync:  ## Resolve dependencies and install the dev environment
	uv sync

test: sync  ## Run the unit tests and the durable evaluations
	$(RUN) pytest tests/ -p no:cacheprovider

regen-check:  ## Check regen/ against the source tree
	$(RUN) babregen check --strict

regen-eval: sync  ## Run the durable evaluations only (pytest -m regen)
	$(RUN) pytest tests/ -m regen -p no:cacheprovider

lint:  ## ruff check and format check
	$(RUN) ruff check .
	$(RUN) ruff format --check .

demo: sync  ## Minimise the Rosenbrock function and print the result
	$(RUN) python scripts/demo.py

score: sync  ## Judge the candidates in candidates/ against the last commit
	$(RUN) babregen score recombination candidates/recombination_pairs.py
	$(RUN) babregen score recombination candidates/recombination_maximise.py; test $$? -eq 1
	$(RUN) babregen score update candidates/update_centred.py; test $$? -eq 1

guard: sync regen-check lint  ## Compliance checks before a push: regen spec and lint
