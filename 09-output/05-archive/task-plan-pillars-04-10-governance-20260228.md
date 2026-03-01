---
Type: Archive
Status: COMPLETE
Owner: '@Prime'
Created: '2026-02-28'
Layer: L4
---

# 支柱目录治理 (04-10) — 完成状态

## Goal
修复 04-10 目录的编号冲突、语义重复和逻辑混乱。

## Status: ✅ COMPLETE

---

## 04-governance ✅
```
01-constitution  02-protocols  03-standards
04-policies      05-sops       06-hive-org
```
修复：合并重复 policies，消除 04/05 编号冲突，迁移 RFC 到 06-context

## 05-actors ✅
```
01-board  02-executives  03-workers  04-council  05-hci
```
修复：迁移 tasks 到 06-context，重编号 council/hci

## 06-context ✅
```
01-inbox  01-registry.md  02-projects  03-areas  09-archives
```
修复：10/20/30/90 跳跃编号改为连续

## 07-memory ✅
```
02-state  03-vector  04-sqlite  05-knowledge  06-feedback
07-memrl  08-cache   09-audit   10-evidence   11-qmd
12-archive 13-backups 14-dialectic 15-log     16-trials
```
修复：删除重复 06-qmd（11-qmd 是超集），合并 05-state 到 02-state

## 08-infrastructure ✅ (无需修改)
```
01-hive  02-systems  03-core  04-operators  05-archive  06-messages
```

## 09-output ✅
```
01-reports  02-proposals  03-releases  04-visuals  05-archive
```
修复：02-archive 改为 05-archive，消除与 02-proposals 的冲突

## 10-support ✅
```
01-scripts  02-tools  03-bridge  04-templates  05-daemons  06-sandbox
```
修复：合并重复 templates，消除 02/04 编号冲突
