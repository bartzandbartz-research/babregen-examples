# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later

# `make check` runs, in every folder that has a pyproject.toml, the static check of the
# records, a comparison of the schema files with the output of babregen, and pytest.
#
# BABREGEN is a requirement for uv: the name on PyPI, a pinned version, a git URL or a
# local checkout.
#
#   make check
#   make check BABREGEN=babregen==0.1.0
#   make check BABREGEN=git+https://gitlab.git.nrw/thomas.bartz-beielstein/babregen
#   make check BABREGEN=/path/to/babregen
BABREGEN ?= babregen

EXAMPLES := $(patsubst %/pyproject.toml,%,$(wildcard */pyproject.toml))
KINDS    := architecture unit decision

# An environment that is made for one call: babregen, pytest and the example itself.
UVRUN = uv run --no-project --with "$(BABREGEN)" --with pytest --with-editable .

.DEFAULT_GOAL := help
.PHONY: help check

help:  ## Show the targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

check:  ## Check every example: babregen check --strict, schema files, pytest
	@for d in $(EXAMPLES); do \
	  echo "== $$d"; \
	  (cd $$d && \
	    $(UVRUN) babregen check --strict && \
	    for k in $(KINDS); do \
	      $(UVRUN) babregen help schema $$k | diff - regen/schemas/$$k.schema.json || exit 1; \
	    done && \
	    $(UVRUN) pytest -q -p no:cacheprovider) || exit 1; \
	done
