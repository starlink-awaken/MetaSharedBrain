---
Status: ACTIVE
Version: 1.0.0
Owner: '@Board'
Authority: 04-governance/INDEX.md
Created: '2026-02-20'
Updated: '2026-02-21'
Layer: L4
Constraint: REQUIRED
Type: Standard
---

# Contributing to SharedBrain

> **"How to evolve the Digital Species"**

SharedBrain is a constitutional system. All changes must follow the established governance protocols.

## 📜 RFC Process (Request for Comments)

Any architectural, strategic, or high-level protocol change **must** be proposed via an RFC.

1.  **Draft**: Use the [RFC Template](./06-context/30-areas/rfc/templates/rfc-template.md).
2.  **Review**: Submit to the [Active RFCs](./06-context/30-areas/rfc/active/) directory.
3.  **Approve**: Requires B.D.S.K. board consensus.

## 🛠️ Developer Workflow

- **Coding Standard**: Follow [Document Standard](./04-governance/03-standards/document-standard.md).
- **Testing**: Ensure all changes pass existing `tests/`.
- **Governance**: Run `./brain check` before committing.

---

## 💻 Development Setup

```bash
# Prerequisites
python3 --version    # 3.11+ required

# Install dev dependencies
pip install ruff pytest

# Verify tooling
ruff --version
pytest --version
```

---

## 🪝 Pre-commit Hooks

Install the hook once per clone:

```bash
# The hook lives at .git/hooks/pre-commit (already present in this repo)
chmod +x .git/hooks/pre-commit
```

The hook runs four gates in order on every `git commit`:

| Gate | Tool | What it checks |
|------|------|----------------|
| 1 | `ruff` | Lint all staged `.py` files (zero violations required) |
| 2 | File size | Warns `>400` lines, blocks `>800` lines per `.py` file |
| 3 | Governance | Structural integrity via `governance_check.py` |
| 4 | Resonance | Propagates INDEX.md updates via `resonance_engine.py` |

To run the hook manually without committing:

```bash
bash .git/hooks/pre-commit
```

---

## 🧪 Testing Requirements

- **All PRs must maintain or increase test count** — test regressions are not accepted.
- Run the full suite before pushing:

```bash
python3 -m pytest tests/ -v
```

- New features require corresponding tests (TDD preferred: write tests first).
- Use `tmp_path` fixtures for I/O tests; avoid touching production databases.
- Integration tests against real SQLite databases are preferred over mocks (Article IX).

---

## 📝 Commit Message Convention

Use the following prefixes for all commit messages:

| Prefix | When to use |
|--------|-------------|
| `feat` | New feature or capability |
| `fix` | Bug fix |
| `refactor` | Code restructuring without behaviour change |
| `test` | Adding or updating tests |
| `docs` | Documentation only |
| `style` | Formatting, whitespace (no logic change) |
| `chore` | Build system, dependencies, CI config |

**Format**: `<prefix>(<scope>): <short description>`

```
feat(memory): add WAL-mode concurrency support
fix(governance): handle missing INDEX.md gracefully
test(concurrency): add parallel write stress tests
```

---

## 📏 File Size Policy

| Lines | Outcome |
|-------|---------|
| ≤ 400 | ✅ Clean pass |
| 401–800 | ⚠️ Warning logged (commit proceeds) |
| > 800 | ❌ Commit blocked — split into modules |

Large files indicate a missing abstraction boundary. Refactor by extracting cohesive classes or functions into new modules before committing.

---

## 🔍 Ruff Policy

- **Zero violations required** on all staged `.py` files.
- Exceptions: `E701` (multiple statements on one line) and `E702` (statement ends with semicolon) may be suppressed with an explicit `# noqa: E701` or `# noqa: E702` comment when genuinely justified.
- Auto-fix most issues with:

```bash
ruff check . --fix
```

- Never use bare `# noqa` without specifying the rule code.

---

## 🔗 Key Protocols

- [**Creation Protocol**](./04-governance/02-protocols/creation-protocol.md)
- [**RFC Protocol**](./06-context/30-areas/rfc/active/rfc-protocol.md)
- [**Layer Promotion Protocol (LPP)**](./04-governance/02-protocols/lpp-protocol.md)

---
*SharedBrain enforces strict adherence to these protocols to maintain structural integrity.*
