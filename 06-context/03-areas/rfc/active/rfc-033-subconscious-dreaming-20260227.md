---
Version: 1.0
Type: RFC
ID: RFC-033
Title: Subconscious Dreaming — Autonomous Knowledge Consolidation
Status: IMPLEMENTED
Implementation-Note: "DreamingSubscriber in hive/subscribers/ runs dream cycles every 4 pulses, scans stale genes, orphan RFCs, cache bloat"
Author: '@Prime'
Owner: '@Prime'
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L4
Pillars: [07-memory, 08-infrastructure]
Authority: 06-context/INDEX.md
---

# 🌙 RFC-033: 潜意识梦境 — 自主知识整合

## 0. 形式化摘要 ≝

```
Dream : Process
内涵  ≝ {LowActivity → Consolidation, Stale → Findings, Orphan → Surface}
规则  ≝
    (R1) every(4 pulses) → trigger(DreamCycle)
    (R2) scan(StaleGenes) ∧ scan(OrphanRFCs) ∧ scan(CacheBloat) → findings
    (R3) findings → write(dream_reports/) ∧ publish(evolution_service)
    (R4) Phase2 → auto_generate(GENE_drafts)
    (R5) Phase3 → compress(cross_session_memory)
状态  🟢 IMPLEMENTED
```

---

## 1. 背景与驱动 (Context & Drivers)

### 1.1 现状痛点

SharedBrain 目前缺乏自主知识整合机制。随着时间推移：

1. **知识腐化**：`cortex/` 目录中的 GENE 文件和残差文件随时间老化，却无自动提醒机制。
2. **孤岛 RFC**：已实现的 RFC 可能没有对应任务记录，导致追踪断链。
3. **缓存膨胀**：`07-memory/08-cache/` 和 `09-audit/` 会积累大量过期文件，无自动清理提示。
4. **被动等待**：系统只在用户交互时工作，低活跃期完全空转，浪费知识整合窗口。

### 1.2 灵感来源

人类大脑在睡眠期间进行记忆巩固（Memory Consolidation）。本 RFC 借鉴这一机制，在系统低活跃期自动运行"梦境循环"，扫描并整合潜在知识碎片。

---

## 2. 目标 (Objectives)

### Phase 1（本 RFC 范围）
- 每 4 个脉冲（约 20 分钟）触发一次梦境循环
- 自动扫描三类知识碎片：陈旧 GENE、孤岛 RFC、缓存膨胀
- 将发现汇总写入 `dream_reports/`，并推送至 `evolution_service`

### Phase 2（未来规划）
- 自动生成 GENE 草稿：基于高频访问记忆，自动提炼知识卡片
- 触发条件：dream_report 中 `stale_gene` findings > 3

### Phase 3（未来规划）
- 跨会话记忆压缩：对超过 30 天未访问的记忆块进行语义摘要压缩
- 结合向量索引，实现长期记忆的"LZW式"压缩存储

---

## 3. 实现 (Implementation)

### 3.1 DreamingSubscriber

文件：`08-infrastructure/02-systems/hive/subscribers/dreaming_subscriber.py`

**订阅机制**：
- 订阅 `dreaming_service` 频道，监听 `system_pulse` 事件
- `pulse_count` 每次脉冲递增，每 `dream_interval=4` 次触发一次 `_dream_cycle()`

**三项子扫描**：

| 扫描 | 目标 | 判定条件 | Action |
|------|------|----------|--------|
| `_scan_stale_genes` | `cortex/` 中含 "gene"/"residual" 的 `.py` 文件 | 修改时间 > 7 天 | `consider_archiving` |
| `_scan_orphan_memory` | `HIVE_CORE.db` 中 `rfcs` 表 | status=IMPLEMENTED 且无关联 tasks | `consider_adding_tasks_or_archiving` |
| `_scan_dream_opportunities` | `07-memory/08-cache/` 和 `09-audit/` | 旧文件 > 10 或审计文件 > 100 | `consider_cleanup` |

### 3.2 Dream Report 格式

```json
{
  "dream_id": 4,
  "timestamp": "2026-02-27T10:00:00.000000",
  "total_findings": 3,
  "findings": [
    {"type": "stale_gene", "file": "...", "age_days": 12, "action": "consider_archiving"},
    {"type": "orphan_rfc", "id": "RFC-030", "title": "...", "action": "consider_adding_tasks_or_archiving"},
    {"type": "cache_bloat", "count": 45, "action": "consider_cleanup"}
  ]
}
```

报告写入路径：`07-memory/09-audit/dream_reports/dream-{pulse_id:04d}.json`

### 3.3 事件流

```
HivePulseEngine
    → system_pulse
        → DreamingSubscriber.on_pulse()
            → (每4次) _dream_cycle()
                → write dream_reports/dream-XXXX.json
                → publish dream_insights → evolution_service
```

---

## 4. 约束与边界 (Constraints)

1. **只读扫描**：Phase 1 仅扫描并报告，不执行任何删除或修改操作
2. **异常隔离**：所有子扫描独立捕获异常，单项失败不影响整体梦境循环
3. **内存可选**：`memory` 参数可为 `None`，不强依赖 HiveMemory
4. **不修改 pulse_engine.py**：通过订阅机制集成，零侵入

---

## 5. 验收标准 (Acceptance Criteria)

- [ ] `DreamingSubscriber` 正确订阅 `dreaming_service`
- [ ] 每 4 个脉冲触发一次梦境循环，非整除倍数时静默跳过
- [ ] 梦境报告正确写入 `dream_reports/` 目录
- [ ] `dream_insights` 事件正确发布至 `evolution_service`
- [ ] 所有异常被捕获，不导致进程崩溃
- [ ] 6 个单元测试全部通过

---

## 6. 变更历史 (Changelog)

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| 1.0 | 2026-02-27 | Phase 1 初始实现，DreamingSubscriber + dream_reports/ |

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
