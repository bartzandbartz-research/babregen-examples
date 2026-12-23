# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later

# `make check` runs, in every folder that has a pyproject.toml, the static check of the
# records, a comparison of the schema files with the output of babregen, and pytest.
# `make docs` builds and verifies the unified Quarto + quartodoc documentation into `_site/`.
# `make docs-publish` publishes `_site/` to GitHub Pages (`gh-pages` branch, DRY_RUN=1 to preview).
#
# BABREGEN is a requirement for uv: the name on PyPI, a pinned version, a git URL or a
# local checkout.
#
#   make check
#   make check BABREGEN=babregen==0.1.0
#   make check BABREGEN=git+https://github.com/bartzandbartz-research/babregen
#   make check BABREGEN=/path/to/babregen
BABREGEN       ?= babregen
UV_FLAGS       ?=

EXAMPLES       := $(patsubst %/pyproject.toml,%,$(wildcard */pyproject.toml))
KINDS          := architecture unit decision

SITE           := _site
QUARTO_VERSION := 1.11.9
PAGES_REMOTE   ?= origin
PAGES_BRANCH   ?= gh-pages
PAGES_URL      ?= https://bartzandbartz-research.github.io/babregen-examples/

# Use bash so `set -eo pipefail` works reliably on macOS (GNU Make 3.81 ignores .SHELLFLAGS).
SHELL          := /bin/bash

# An environment that is made for one call: babregen, pytest and the example itself.
UVRUN = uv run $(UV_FLAGS) --no-project --with "$(BABREGEN)" --with pytest --with-editable .

# Ephemeral documentation environment: keeps example pyproject.toml / uv.lock untouched.
UVDOCS = uv run $(UV_FLAGS) --no-project \
	--with "quartodoc>=0.9.1" \
	--with "ipykernel>=7.1.0" \
	--with "jupyter>=1.1.1" \
	--with "nbformat>=5.10.4" \
	--with "pyyaml>=6.0" \
	--with "cma>=4.0.0" \
	--with "matplotlib>=3.9.0" \
	--with "$(BABREGEN)" \
	--with-editable mathregen \
	--with-editable spanregen \
	--with-editable cmaregen

.DEFAULT_GOAL := help
.PHONY: help check check-quarto docs docs-preview docs-publish docs-clean

help:  ## Show the targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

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

check-quarto:  ## Verify Quarto CLI is installed and check audited version pin
	@set -eo pipefail; \
	if ! command -v quarto >/dev/null 2>&1; then \
	  echo "FAILED: quarto CLI not found in PATH."; \
	  exit 1; \
	fi; \
	have=$$(quarto --version); \
	if [ "$$have" != "$(QUARTO_VERSION)" ]; then \
	  echo "WARNING: quarto $$have found, $(QUARTO_VERSION) is the audited pin"; \
	else \
	  echo "==> quarto $$have (matches audited pin)"; \
	fi

docs: check-quarto  ## Build API reference stubs, render Quarto site into _site/, and verify
	@set -eo pipefail; \
	$(UVDOCS) python docs/quartodoc_build.py && \
	($(UVDOCS) quartodoc interlinks || echo "WARNING: quartodoc interlinks skipped (offline or unreachable)") && \
	$(UVDOCS) bash -c 'export QUARTO_PYTHON="$$(command -v python)"; quarto render --no-cache' && \
	touch "$(SITE)/.nojekyll" && \
	$(UVDOCS) python docs/check_api_coverage.py && \
	python3 docs/check_site.py "$(SITE)"
	@echo ""
	@echo "==> Rendered: $(SITE)/index.html"
	@echo "    Preview locally      : make docs-preview"
	@echo "    Preview Pages deploy : make docs-publish DRY_RUN=1"
	@echo "    Publish GitHub Pages : make docs-publish"

docs-preview: check-quarto  ## Serve the Quarto documentation locally with live reload
	$(UVDOCS) bash -c 'export QUARTO_PYTHON="$$(command -v python)"; quarto preview'

docs-publish: docs  ## Render, verify, and publish _site/ to GitHub Pages (DRY_RUN=1 to preview)
	@set -eo pipefail; \
	sha=$$(git rev-parse --short HEAD); \
	if [ -n "$(DRY_RUN)" ]; then \
	  echo "[DRY_RUN] Would publish $(SITE)/ to $(PAGES_REMOTE)/$(PAGES_BRANCH) (source commit $$sha):"; \
	  echo "  1. Create temporary git worktree for branch '$(PAGES_BRANCH)'"; \
	  echo "  2. Replace worktree contents with $(SITE)/ (including .nojekyll)"; \
	  echo "  3. Commit 'docs: publish GitHub Pages site ($$sha)' and push to $(PAGES_REMOTE) $(PAGES_BRANCH)"; \
	  echo "[DRY_RUN] Target URL: $(PAGES_URL)"; \
	else \
	  tmpdir=$$(mktemp -d); \
	  cleanup() { git worktree remove --force "$$tmpdir" >/dev/null 2>&1 || rm -rf "$$tmpdir"; }; \
	  trap cleanup EXIT; \
	  git fetch "$(PAGES_REMOTE)" "$(PAGES_BRANCH)" >/dev/null 2>&1 || true; \
	  if git show-ref --verify --quiet "refs/remotes/$(PAGES_REMOTE)/$(PAGES_BRANCH)"; then \
	    git worktree add --detach "$$tmpdir" "$(PAGES_REMOTE)/$(PAGES_BRANCH)"; \
	    (cd "$$tmpdir" && git checkout -B "$(PAGES_BRANCH)"); \
	  elif git show-ref --verify --quiet "refs/heads/$(PAGES_BRANCH)"; then \
	    git worktree add "$$tmpdir" "$(PAGES_BRANCH)"; \
	  else \
	    git worktree add --orphan -b "$(PAGES_BRANCH)" "$$tmpdir"; \
	  fi; \
	  find "$$tmpdir" -mindepth 1 -maxdepth 1 ! -name '.git' -exec rm -rf {} +; \
	  cp -a "$(SITE)/." "$$tmpdir/"; \
	  (cd "$$tmpdir" && \
	    git add -A && \
	    if git diff --cached --quiet; then \
	      echo "==> $(PAGES_BRANCH) is already up to date — nothing to push"; \
	    else \
	      git commit -m "docs: publish GitHub Pages site ($$sha)" && \
	      git push "$(PAGES_REMOTE)" "$(PAGES_BRANCH)"; \
	      echo "Published: $(PAGES_URL)"; \
	    fi); \
	fi

docs-clean:  ## Remove rendered site and temporary Quarto caches (keeps _freeze/)
	rm -rf "$(SITE)" .quarto _variables.yml _inv objects.json
