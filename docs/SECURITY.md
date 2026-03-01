# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 5.4.x   | ✅ Active support |
| 5.x.x   | ✅ Security fixes only |
| < 5.0   | ❌ End of life |

---

## Reporting a Vulnerability

**Please do NOT open a public GitHub issue for security vulnerabilities.**

### Private Disclosure

Report security vulnerabilities via one of these channels:

1. **GitHub Private Vulnerability Reporting** (preferred):
   Use [GitHub Security Advisories](https://github.com/starlink-awaken/SharedBrain/security/advisories/new) to submit a private report.

2. **Direct Contact**:
   Reach the maintainer through the project's GitHub profile with subject line: `[SECURITY] SharedBrain <brief description>`.

### What to Include

Please provide:
- A description of the vulnerability and its potential impact
- Steps to reproduce (PoC code if applicable)
- Affected versions / components
- Any suggested mitigations

---

## Response Timeline

| Stage | SLA |
|-------|-----|
| Acknowledgement | ≤ 72 hours |
| Initial triage | ≤ 7 days |
| Fix / workaround | ≤ 30 days (critical: ≤ 14 days) |
| Public disclosure | After fix is released + 7 days |

---

## Scope

### In Scope

- **Sovereign Key exposure** — any path that leaks `SHAREDBRAIN_SOVEREIGN_KEY` or `SHAREDBRAIN_S4_SECRET`
- **ZK-PoA bypass** — circumventing identity verification in `08-infrastructure/02-systems/sovereign/`
- **L0 audit tampering** — unauthorized modification of constitutional layer files
- **Privilege escalation** — bypassing `sudo` layer or ILS sandbox constraints
- **SQL injection** in HIVE_CORE.db or EventLog queries
- **Arbitrary code execution** via `code` command or `flow` SOP execution

### Out of Scope

- Issues in `07-memory/09-audit/` (nested git repo, separate project)
- Test database files (`test_*.db`)
- Theoretical attacks with no practical exploit path
- Issues requiring physical access to the machine

---

## Security Architecture Notes

SharedBrain employs several defense layers:

- **ZK-PoA 2.0** (RFC-003/011): Zero-knowledge proof of authority for core access
- **L0 Independent Auditor** (RFC-009): Autonomous monitoring of constitutional layer
- **ImmuneSubscriber** (RFC-032): Automated credential leak and suspicious code scanning
- **ILS Sandbox** (L4): Isolated execution environment for untrusted code
- **Sovereign Key** (32+ char minimum): Environment-injected, never hardcoded

---

## Known Security Limitations

- `HIVE_CORE.db` is a local SQLite file — protect it with filesystem permissions
- `ollama`-based semantic search is optional; the system degrades gracefully without it
- EventBus requires a running local service; without it, `bus` commands fail safely

---

*This policy follows [Responsible Disclosure](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html) best practices.*
