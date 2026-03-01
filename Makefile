# SharedBrain Makefile — v5.4
# Industrial-grade task runner for SharedBrain development

.PHONY: help install install-dev test test-fast coverage lint fmt fmt-check \
        check audit typecheck graph health audit-proposals clean \
        rfc-refresh dashboard docs release

# ── Default ──────────────────────────────────────────────────────────────────
help:
	@echo ""
	@echo "  🧠 SharedBrain v5.4 — Make Targets"
	@echo "  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
	@echo ""
	@echo "  Setup"
	@echo "    make install          Install production dependencies"
	@echo "    make install-dev      Install all dev + test dependencies"
	@echo ""
	@echo "  Quality"
	@echo "    make test             Run full test suite (pytest -v)"
	@echo "    make test-fast        Run tests without slow integration tests"
	@echo "    make coverage         Run tests with HTML coverage report"
	@echo "    make lint             Lint all Python files with ruff"
	@echo "    make fmt              Auto-format Python files with ruff"
	@echo "    make fmt-check        Check formatting without modifying files"
	@echo "    make typecheck        Run mypy type checks on lib/"
	@echo ""
	@echo "  Governance"
	@echo "    make check            Run governance + link integrity checks"
	@echo "    make audit            Run full consistency audit"
	@echo "    make audit-proposals  Audit RFC/proposal governance violations"
	@echo "    make rfc-refresh      Rebuild HIVE_CORE.db RFC index"
	@echo ""
	@echo "  Knowledge"
	@echo "    make graph            Build knowledge graph (synapse)"
	@echo "    make health           Show system health report"
	@echo "    make dashboard        Launch TUI dashboard"
	@echo ""
	@echo "  Maintenance"
	@echo "    make docs             Build Sphinx documentation"
	@echo "    make clean            Remove all cache and build artifacts"
	@echo "    make release          Tag and prepare a release (set VERSION=x.y.z)"
	@echo ""

# ── Setup ─────────────────────────────────────────────────────────────────────
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	git config core.hooksPath .githooks
	@echo "✓ pre-commit hook activated"

# ── Quality ───────────────────────────────────────────────────────────────────
test:
	pytest tests/ -v

test-fast:
	pytest tests/ -v -m "not slow" --ignore=tests/test_chat_sse.py

coverage:
	pytest tests/ --cov=. --cov-report=html --cov-report=term-missing
	@echo "Coverage report: htmlcov/index.html"

lint:
	ruff check .

fmt:
	ruff check . --fix --unsafe-fixes
	ruff format .

fmt-check:
	ruff check . --diff
	ruff format . --check

typecheck:
	mypy lib/ --ignore-missing-imports

# ── Governance ────────────────────────────────────────────────────────────────
check:
	python 10-support/01-scripts/governance_check.py
	python 10-support/01-scripts/link-check.py

audit:
	python 10-support/01-scripts/consistency_audit.py

audit-proposals:
	python 10-support/01-scripts/rfc_audit.py --scan-working-area

rfc-refresh:
	./brain rfc refresh

# ── Knowledge ─────────────────────────────────────────────────────────────────
graph:
	python 10-support/01-scripts/synapse.py build

health:
	python 10-support/01-scripts/synapse.py health

dashboard:
	./brain dashboard

# ── Maintenance ───────────────────────────────────────────────────────────────
docs:
	$(MAKE) -C docs html

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage
	rm -rf docs/_build
	@echo "✓ Clean complete"

release:
	@if [ -z "$(VERSION)" ]; then echo "Usage: make release VERSION=5.5.0"; exit 1; fi
	@echo "Tagging release v$(VERSION)..."
	git tag -a "v$(VERSION)" -m "Release v$(VERSION)"
	@echo "✓ Tagged v$(VERSION) — push with: git push origin v$(VERSION)"
