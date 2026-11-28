.DEFAULT_GOAL := help
.PHONY: help sync test regen-check regen-eval lint score guard

# `uv run` starts a command in the environment of this project. Set RUN= (empty) to use
# the babregen and pytest on the PATH, for instance before babregen 0.0.1 is on PyPI.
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

# babregen score needs regen/ at the top of a git repository. This directory lies inside
# the repository babregen-examples, so the target scores in a copy with a repository of
# its own, in a new directory under $TMPDIR that is left for the system to clean up.
# The first candidate must be accepted, the second one rejected.
score:  ## Score candidates/ in a copy with its own git repository
	tmp=$$(mktemp -d) && echo "copy: $$tmp" && \
	git ls-files -z --cached --others --exclude-standard | tar --null -T - -cf - | tar -xf - -C "$$tmp" && \
	cd "$$tmp" && git init -q && git add . && \
	git -c user.name=score -c user.email=score@example.org commit -q -m copy && \
	$(RUN) babregen score fibonacci candidates/fibonacci_doubling.py && \
	! $(RUN) babregen score fibonacci candidates/fibonacci_binet.py

guard: sync regen-check lint  ## Compliance checks before a push: regen spec and lint
