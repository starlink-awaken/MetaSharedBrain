---
Type: RFC
Status: SUPERSEDED
Version: 1.0.0
Owner: '@Prime'
Authority: 06-context/INDEX.md
Created: '2026-02-26'
Updated: '2026-02-26'
Layer: L3
Maturity: 60
Constraint: RECOMMENDED
Superseded-By: "RFC-020 (PDD Engine — more comprehensive solution)"
---

# RFC-0XX: 治理工具统一与增强方案

## 摘要

本 RFC 提议通过三阶段渐进式方法，将 SharedBrain 现有的两个治理脚本（`governance-check.py` 与 `governance_check.py`）统一为一套一致的治理基础设施。第一阶段即时增强违规输出格式（升级为 `file:line` 精确定位），并为主脚本引入 `--fix` 自动修复能力；第二阶段提取共享配置（`.governance-config.json`）与核心逻辑（`lib/governance_core.py`），并通过 `GovernanceRegistry` 将运行事件持久化至 `HIVE_CORE.db`；第三阶段在第二阶段稳定运行不低于两周后，有条件地合并两脚本，彻底消除重复。

---

## 背景与动机

### 现状问题

SharedBrain 当前并行维护两个功能高度重叠的治理脚本：

| 脚本 | 调用入口 | 能力差异 |
|---|---|---|
| `governance-check.py` | `brain check`、`Makefile` | 仅输出违规文件路径，无 `--fix` |
| `governance_check.py` | CI 流水线、部分直接调用 | 独立配置，部分逻辑分叉 |

两者采用不同的命名规范（连字符 vs 下划线），维护各自的忽略目录列表与有效状态枚举，随着时间推移已出现配置漂移。当前违规输出仅提供文件路径，缺乏行号信息，导致工程师定位问题时需要手动二次检索，增加了不必要的摩擦成本。

### 技术债务风险

若任一脚本独立演进，两者的行为差异将随需求增长而扩大：相同的业务规则在两处维护，任何逻辑修正必须同步到两个文件，极易产生遗漏。Council 复盘会议（2026-02-25）确认此问题已达到值得正式 RFC 介入的阈值，并同意采用渐进式统一策略，以避免大规模重写带来的风险。

---

## 设计方案

### Phase 1 — 即时增强

**时间线**：当前冲刺（Day 1–3）

1. **`file:line` 输出格式**：修改 `governance-check.py` 的违规报告逻辑，将现有的 `path/to/file.md` 格式升级为 `path/to/file.md:42`，使输出可直接被编辑器和 CI 工具解析。
2. **`--fix` 标志**：为 `governance-check.py` 添加 `--fix` 命令行参数，支持对常见可修复违规（如缺失 `Updated` 字段、状态枚举修正）执行原地自动修复，修复前备份原始内容。
3. **双脚本调用桥接**：`brain check` 在 Phase 1 期间同时调用两个脚本，取两者结果的并集输出，确保无遗漏，同时为 Phase 2 的统一做准备。

### Phase 2 — 配置统一

**时间线**：第 2–3 周

1. **`.governance-config.json`**：将两脚本共用的 `ignored_dirs`、`valid_statuses`、`required_fields` 提取至 `10-support/01-scripts/.governance-config.json`，两脚本均从此文件读取配置，消除漂移根源。
2. **`lib/governance_core.py`**：抽取两脚本的公共扫描逻辑、frontmatter 解析、违规数据结构至共享库模块，两脚本作为薄调用层引用此库。
3. **`GovernanceRegistry`**：在 `HIVE_CORE.db` 新建 `governance_events` 表，通过 `GovernanceRegistry` 接口将每次扫描的运行元数据（时间戳、脚本 ID、违规数量、修复数量）持久化，支持历史趋势查询与审计追踪。

### Phase 3 — 有条件合并

**时间线**：Phase 2 稳定运行 ≥ 2 周后

评估标准满足后，将 `governance_check.py` 的剩余独立逻辑迁移至 `lib/governance_core.py`，保留 `governance_check.py` 作为向后兼容的薄包装（仅转发调用），并在下一个主版本周期正式弃用。合并须通过完整的 CI 绿灯验证，并在 `CHANGELOG.md` 中记录迁移路径。

---

## GovernanceRegistry 设计

`GovernanceRegistry` 作为治理事件的统一记录与查询接口，设计为轻量级 Python 类，依赖 `HIVE_CORE.db`（SQLite）：

```python
class GovernanceRegistry:
    def register(self, script_id: str, meta: dict) -> None:
        """注册脚本身份与元数据（版本、调用入口、维护者）。"""

    def emit(self, event_type: str, payload: dict) -> None:
        """将治理事件（scan_complete、fix_applied、violation_found）
        写入 HIVE_CORE.db 的 governance_events 表。"""

    def query(self, filter: dict) -> list[dict]:
        """按条件查询历史事件记录，支持按 script_id、
        event_type、时间范围过滤，返回结构化列表。"""
```

`emit` 写入的事件结构包含：`event_id`（UUID）、`script_id`、`event_type`、`payload`（JSON）、`created_at`（ISO-8601）。所有写入操作使用事务保证原子性。

---

## SOUL 对齐

本提案与 SharedBrain SOUL 文档的核心原则高度对齐：

- **主权与一致性（L-2 层权威）**：治理基础设施作为 L-2 层系统规范的执行臂，其内部一致性直接影响整个 Brain 的规范执行质量。两个脚本的行为漂移是对主权边界的侵蚀，统一是恢复一致性的必要手段。
- **活的治理（Living Governance）**：通过 `GovernanceRegistry` 将运行数据持久化，使治理行为从"一次性扫描"升级为"可观测、可追溯的持续过程"，符合 SharedBrain 关于治理即文化实践的核心主张。
- **渐进演进原则**：三阶段方案拒绝大爆炸式重写，每个阶段交付可验证的独立价值，与 SharedBrain 的增量演化哲学一致。
- **最小摩擦**：`file:line` 输出与 `--fix` 能力直接降低工程师的治理合规成本，使"做正确的事"比"绕过规则"更容易。

---

## 元机制族引用

本 RFC 遵循 SharedBrain 元机制族规范，相关参考文档如下：

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
- RFC 讨论转协议机制：`06-context/30-areas/rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md`

---

*本文档依据 RFC 生命周期规范，状态为 ACTIVE，待 Council 复盘后可升级为 SEALED 或转入 ARCHIVED。*
