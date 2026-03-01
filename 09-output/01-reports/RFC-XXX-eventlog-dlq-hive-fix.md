---
Type: Report
Status: CLOSED
Version: 1.0.0
Owner: '@Prime'
Authority: 09-output/INDEX.md
Created: 2026-02-27
Updated: 2026-02-27
Layer: L4
Maturity: 100
---

# RFC-XXX: EventLog DLQ & Hive Memory 修复方案

**Status:** CLOSED ✅
**Author:** @Marker
**Date:** 2026-02-27
**Closed:** 2026-02-27
**Priority:** P2

---

## 审计结论（2026-02-27）

经对实际代码和数据库文件逐项核查：

| 问题 | 实际存在? | 处置 |
|------|-----------|------|
| EventLog DLQ 空文件 JSONDecodeError | ✅ 确认存在 | **已修复** |
| Hive Memory duplicate column | ❌ 不存在 | **关闭（误报）** |

---

## 1. 问题概述

### 1.1 EventLog DLQ 问题 ✅ 已修复

**现象：**
```
WARNING:root:[EventLog] DLQ save failed: Expecting value: line 1 column 1 (char 0)
WARNING:root:[EventLog] DLQ remove failed: Expecting value: line 1 column 1 (char 0)
WARNING:root:[EventLog] Recovering 20 events from DLQ
```

**根因（已确认）：**
- DLQ 文件 `07-memory/09-audit/.dlq_pending.json` 被清空为 0 字节
- `_dlq_save()` 和 `_dlq_remove()` 直接调用 `json.load(f)`，空文件抛 `JSONDecodeError`
- `_recover_dlq()` 已有 `content.strip()` 保护，但 save/remove 没有

**修复内容（`08-infrastructure/02-systems/memory/event_log.py`）：**
- `_dlq_save`: 改为先 `f.read().strip()`，空/损坏文件重置为 `[]`，再原子写入（`os.replace` + `.tmp`）
- `_dlq_remove`: 同样改为 `content.strip()` 读取，原子写入
- 同时将 `.dlq_pending.json` 初始化为 `[]`（原为 0 字节）

### 1.2 Hive Memory Duplicate Column 问题 ❌ 不存在（关闭）

**核查结果：**
- 检查 `HIVE_CORE.db` 全部 20 张表 → 无重复列
- 检查 `hive_memory.db`.`capability_packs` → `['pack_id', 'gene_id', 'name', 'description']`，无重复
- `gene_master.py` 的 `ALTER TABLE ... ADD COLUMN` 均有 `try/except pass` 保护，重复执行静默跳过
- 该错误为历史开发期一次性问题，已被防护机制消除

---

## 2. 已实施修复

### 2.1 EventLog DLQ 原子写入（已落地）

```python
# event_log.py — _dlq_save（修复后）
def _dlq_save(self, batch):
    try:
        existing = []
        if os.path.exists(self._dlq_path):
            with open(self._dlq_path) as f:
                content = f.read().strip()
            if content:
                try:
                    existing = json.loads(content)
                except json.JSONDecodeError:
                    existing = []  # corrupted — reset
        existing.extend(batch)
        temp_path = self._dlq_path + ".tmp"
        with open(temp_path, "w") as f:
            json.dump(existing, f)
        os.replace(temp_path, self._dlq_path)  # atomic
    except Exception as e:
        logging.warning(f"[EventLog] DLQ save failed: {e}")
```

同理 `_dlq_remove` 也使用原子写入。

### 2.2 Hive Memory Duplicate Column — 无需操作

`ALTER TABLE ... ADD COLUMN` 均有 `try/except pass`，SQLite 抛 `OperationalError: duplicate column` 时静默跳过，不影响运行。

---

## 3. 验收标准

- [x] DLQ 文件始终是有效的 JSON 数组
- [x] 不再出现 "Expecting value" 错误
- [x] 原子写入防止部分写入损坏
- [x] Hive Memory duplicate column 问题确认不存在

---

## 4. 风险与回滚

本次修复仅改变读取/写入路径，行为等价，无数据库变更，风险极低。
