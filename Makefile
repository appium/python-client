.PHONY: Commands for developers

.PHONY: check-all
check-all: check unittest

.PHONY: check
check: check-lint check-types check-format

.PHONY: check-lint
check-lint:
	uv run ruff check .
	uv run lint-imports
	uv run python script/check_modules.py

.PHONY: check-types
check-types:
	uv run mypy src testkit/src examples/acme_driver/src $(wildcard drivers/*/src plugins/*/src)

.PHONY: check-format
check-format:
	uv run ruff format --check .

.PHONY: fix
fix: fix-lint fix-format

.PHONY: fix-lint
fix-lint:
	uv run ruff check --fix .

.PHONY: fix-format
fix-format:
	uv run ruff format .

.PHONY: install-uv
install-uv:
	@command -v uv >/dev/null 2>&1 || { \
		echo "Installing uv"; \
		curl -LsSf https://astral.sh/uv/install.sh | sh; \
		if [ -n "$$GITHUB_PATH" ]; then \
			echo "PATH=$$HOME/.local/bin:$$PATH" >> $$GITHUB_PATH; \
		else \
			echo "Please restart your shell or run 'exec $$SHELL'"; \
		fi; \
	}

.PHONY: sync-dev
sync-dev:
	uv sync --dev

.PHONY: unittest
unittest: ## Run unittest
	uv run pytest $(ARGS)

.PHONY: audit-tests
audit-tests: ## List the public methods no unit test asserts on the wire
	uv run python script/audit_unit_tests.py

.PHONY: unittest-core
unittest-core: ## Run the core unit tests only (sync with `uv sync --no-group modules` first)
	uv run --no-sync pytest $(ARGS) test/unit

.PHONY: help
help: ## Display this help screen
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

DOCS_RUN = uv run --no-project --with-requirements docs/requirements.txt
# the API reference pages and the config that lists the workspace source roots are generated first
DOCS_GENERATE = python3 script/docs_api.py

.PHONY: docs-serve
docs-serve: ## Preview the documentation site
	$(DOCS_GENERATE)
	$(DOCS_RUN) zensical serve -f mkdocs.build.yml

.PHONY: docs-check
docs-check: ## Check the docs samples and build the site (CI runs this on every docs change)
	uv run ruff check docs-snippets
	uv run ruff format --check docs-snippets
	uv run mypy docs-snippets
	uv run python script/docs_check.py
	$(MAKE) docs-build

.PHONY: docs-build
docs-build: ## Build the documentation site the way CI does (strict)
	$(DOCS_GENERATE)
	@mkdir -p build
	@$(DOCS_RUN) zensical build --clean --strict -f mkdocs.build.yml > build/docs-build.log 2>&1 || { cat build/docs-build.log; exit 1; }
	@cat build/docs-build.log
	@! grep -q '^griffe: \(src\|drivers\|plugins\)/' build/docs-build.log || { echo 'The docstrings of the client above have warnings (not fatal for Zensical): fix them'; exit 1; }

.PHONY: docs-default
docs-default: ## Make a docs version the one the site root redirects to (CI only): make docs-default VERSION=latest
	$(DOCS_GENERATE)
	$(DOCS_RUN) mike set-default --push --branch docs-site --config-file mkdocs.build.yml $(VERSION)

.PHONY: docs-deploy
docs-deploy: ## Publish a docs version with mike (CI only): make docs-deploy VERSION=dev [ALIAS=latest]
	$(DOCS_GENERATE)
	$(DOCS_RUN) mike deploy --push --branch docs-site --config-file mkdocs.build.yml $(if $(ALIAS),--update-aliases) $(VERSION) $(ALIAS)
