---
Type: Archive
Status: COMPLETE
Owner: '@Prime'
Created: '2026-02-28'
Layer: L4
---

# 支柱目录治理 (04-10) 整理方案

## Goal
修复 04-10 目录的编号冲突、语义重复和逻辑混乱，使目录结构清晰一致。

## Current Phase
Phase 1: 04-governance — pending

## 状态总览
- Phase 1: 04-governance — pending
- Phase 2: 05-actors — pending
- Phase 3: 06-context — pending
- Phase 4: 07-memory — pending
- Phase 5: 09-output — pending
- Phase 6: 10-support — pending
- Phase 7: INDEX.md 更新 — pending

---

## Phase 1: 04-governance
**Status:** pending

问题：01-rfc 已迁走残留空目录；04-policies/04-sops 编号冲突；05-hive-org/05-policies 编号冲突

操作：
- [ ] 删除空的 01-rfc 目录（如果存在）
- [ ] 05-policies 内容合并到 04-policies
- [ ] mv 04-sops → 05-sops
- [ ] mv 05-hive-org → 06-hive-org
- [ ] governance-handbook.md 保留原位

整理后结构：
```
01-constitution
02-protocols
03-standards
04-policies (合并了原 05-policies)
05-sops (原 04-sops)
06-hive-org (原 05-hive-org)
```

---

## Phase 2: 05-actors
**Status:** pending

问题：04-tasks 放在 actors 下语义错误（任务不是角色）

操作：
- [ ] mv 04-tasks → 06-context/20-projects/tasks (迁移到上下文层)
- [ ] mv 05-council → 04-council
- [ ] mv 06-hci → 05-hci

整理后结构：
```
01-board
02-executives
03-workers
04-council (原 05-council)
05-hci (原 06-hci)
```

---

## Phase 3: 06-context
**Status:** pending

问题：编号跳跃(10/20/30/90)；rfc_active 与 30-areas/rfc 重复

操作：
- [ ] mv 10-inbox → 01-inbox
- [ ] mv 20-projects → 02-projects
- [ ] mv 30-areas → 03-areas
- [ ] mv 90-archives → 09-archives
- [ ] 合并 02-projects/rfc_active/ 内容到 03-areas/rfc/active/
- [ ] 清理 wild-gathering-squirrel-agent-* 散文件到 02-projects/archive/

整理后结构：
```
01-inbox (原 10-inbox)
01-registry.md (保留)
02-projects (原 20-projects)
03-areas (原 30-areas)
09-archives (原 90-archives)
```

---

## Phase 4: 07-memory
**Status:** pending

问题最严重：大量编号重复(05x2, 06x3, 07x2)和语义重叠

操作：
- [ ] 05-state 内容合并到 02-state，删除 05-state
- [ ] 06-feedback 内容合并到 01-feedback，删除 06-feedback
- [ ] mv 06-learnings → 保留为 06-learnings（唯一的06）
- [ ] 删除 06-memrl（检查是否有内容）
- [ ] 删除 06-qmd（检查是否有内容）
- [ ] 删除 07-ideas（检查是否有内容）或合并到 05-knowledge
- [ ] 14-trials 如果空则删除

整理后结构：
```
01-feedback
02-state (合并了 05-state)
03-vector
04-sqlite
05-knowledge
06-learnings
07-cache
08-dialectic
09-audit
10-evidence
11-backups
12-archive
13-log
```

---

## Phase 5: 09-output
**Status:** pending

问题：02-archive/02-proposals 编号冲突；散落无编号目录

操作：
- [ ] 02-proposals 保留为 02-proposals
- [ ] mv 02-archive → 05-archive
- [ ] mv age-summaries → 06-age-summaries
- [ ] mv governance-reports → 07-governance
- [ ] mv work-sessions → 08-work-sessions
- [ ] 散落文件(audit-graph.json, project-apex-*.md)归入对应子目录

整理后结构：
```
01-reports
02-proposals
03-releases
04-visuals
05-archive (原 02-archive)
06-age-summaries (原 age-summaries)
07-governance (原 governance-reports)
08-work-sessions (原 work-sessions)
```

---

## Phase 6: 10-support
**Status:** pending

问题：02-templates/02-tools 冲突；04-daemons/04-sandbox 冲突；06-templates 与 02-templates 重复

操作：
- [ ] 02-templates + 06-templates 合并为 04-templates
- [ ] 02-tools 保留为 02-tools
- [ ] mv 04-daemons → 05-daemons
- [ ] mv 04-sandbox → 06-sandbox
- [ ] scripts/ 内容并入 01-scripts/，删除 scripts/

整理后结构：
```
01-scripts
02-tools
03-bridge
04-templates (合并 02-templates + 06-templates)
05-daemons (原 04-daemons)
06-sandbox (原 04-sandbox)
```

---

## Phase 7: INDEX.md 更新
**Status:** pending
- [ ] 更新各目录的 INDEX.md 反映新结构

---

## Decisions Made
| Decision | Rationale | Date |
|----------|-----------|------|
| RFC 统一归 06-context | 避免 04 和 06 双重管理 | 2026-02-28 |
| tasks 从 05 迁到 06 | 任务是上下文不是角色 | 2026-02-28 |
| 07-memory 合并重复目录 | 消除编号冲突和语义重叠 | 2026-02-28 |
| 06-context 改连续编号 | 10/20/30/90 跳跃不规范 | 2026-02-28 |

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
