---
Type: Knowledge
Status: ACTIVE
Version: 1.1.0
Owner: '@Prime'
Authority: README.md
Created: '2026-02-28'
Updated: '2026-02-28'
Layer: L4
Maturity: 82
Constraint: REQUIRED
---

<!-- AUTO-GENERATED: DO NOT EDIT -->
# 07-memory — Index

## OVERVIEW
Memory Layer - Feedback, Knowledge and State

SharedBrain 的持久化记忆层。包含全知审计链 (Omniscient Chain)、长期知识库以及系统运行状态数据。

## STRUCTURE
- [**02-state/**](./02-state/) — Runtime state
- [**03-vector/**](./03-vector/) — Vector embeddings
- [**04-sqlite/**](./04-sqlite/) — SQLite stores
- [**05-knowledge/**](./05-knowledge/) — Long-term knowledge base
- [**06-feedback/**](./06-feedback/) — Feedback & terminology reports (merged from former 01-feedback + 06-feedback)
- [**07-memrl/**](./07-memrl/) — Skill reinforcement learning: experiences, genes, intents, learnings (merged from former 06-memrl + 06-learnings + 07-memrl)
- [**08-cache/**](./08-cache/) — Ephemeral cache
- [**09-audit/**](./09-audit/) — Omniscient audit chain (nested git repo — do not modify)
- [**10-evidence/**](./10-evidence/) — Evidence store (merged from former 10-evidence + 12-evidence)
- [**14-dialectic/**](./14-dialectic/) — Dialectic reasoning records
- [**11-qmd/**](./11-qmd/) — Episodic & thematic QMD memory (canonical; former 06-qmd removed as subset)
- [**12-archive/**](./12-archive/) — Long-term archive (merged from former 12-archive + 14-archive)
- [**13-backups/**](./13-backups/) — System backups
- [**15-log/**](./15-log/) — Operation logs
- [**16-trials/**](./16-trials/) — Experimental trials

## Directory
- [AGENTS.md](./AGENTS.md)
- [INDEX.md](./INDEX.md)
- [manifest.json](./manifest.json)
- [fingerprints.json](./fingerprints.json)
- [experiences.json](./experiences.json)
- [elevations.json](./elevations.json)
- [system-whitepaper-general-20260221.md](./system-whitepaper-general-20260221.md)
- [system-whitepaper-general-20260223.md](./system-whitepaper-general-20260223.md)
- [system-whitepaper-governance-20260221.md](./system-whitepaper-governance-20260221.md)
- [system-whitepaper-governance-20260223.md](./system-whitepaper-governance-20260223.md)
- [system-whitepaper-world-20260221.md](./system-whitepaper-world-20260221.md)
- [system-whitepaper-world-20260223.md](./system-whitepaper-world-20260223.md)
- [governance-models-for-multi-level-organizations-20260217.md](./governance-models-for-multi-level-organizations-20260217.md)
- [p0-governance-remediation-plan-20260216.md](./p0-governance-remediation-plan-20260216.md)
- [20260216-external-articles-analysis.md](./20260216-external-articles-analysis.md)
- [20260216-total-unification-strategy.md](./20260216-total-unification-strategy.md)
- [vaults-distillation-summary.md](./vaults-distillation-summary.md)
- [-primitives.md](./-primitives.md)
- [file-rule.md](./file-rule.md)
- [file-system.md](./file-system.md)

## Merge History (2026-02-28)
| Removed | Merged Into | Reason |
|---------|-------------|--------|
| 01-feedback/ | 06-feedback/ | Duplicate; 06 is canonical (newer) |
| 06-memrl/ | 07-memrl/ | Empty duplicate |
| 06-qmd/ | 11-qmd/ | Subset; 11-qmd is superset (more nodes/thematic) |
| 06-learnings/ | 07-memrl/ | MEMRL skill-learning artifacts belong here |
| 12-evidence/ | 10-evidence/ | Duplicate number; 10 was empty shell |
| 14-archive/ | 12-archive/ | Duplicate; 12 was empty shell |