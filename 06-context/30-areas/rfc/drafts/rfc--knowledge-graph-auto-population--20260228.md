---
Type: RFC
ID: rfc--knowledge-graph-auto-population--20260228
Status: DRAFT
Version: 1.0
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L4
Tags: ["KnowledgeGraph", "QMD", "Memory", "Learn", "RFC"]
---

# RFC: Knowledge Graph 自增长机制

## 0. 元数据

- **RFC ID**: rfc--knowledge-graph-auto-population--20260228
- **提议者**: @Copilot / Architecture Review
- **状态**: DRAFT
- **影响层级**: L4 (Memory), L3 (Context)
- **优先级**: P2

## 1. 背景与动机 (Background)

当前 QMD 知识图谱有 14 个节点，全部为手动创建。现有系统中有大量知识产生事件：

- `./brain learn <topic> <content>` — 明确的学习输入
- RFC 关闭/完成事件 — 系统级知识结晶
- DreamEngine 梦境蒸馏 — 自动生成的洞察

但这些事件均未自动写入知识图谱，导致：
1. 知识碎片化，散落在 event_log.db / markdown 文件中
2. 图谱密度极低（14 节点），无法提供有意义的图关联检索
3. `brain recall` 的图模式 (mode=graph) 无节点可扩展

目标：**让系统在正常运作中有机生长知识图谱，无需人工干预。**

## 2. 目标 (Goals)

1. `brain learn` 调用时自动创建 QMD 节点
2. RFC 完成/封存时自动创建 QMD 节点 + 与相关节点建立边
3. DreamEngine 产出时自动创建摘要节点
4. 健康面板展示图谱指标（节点数、边数、密度）
5. 阶段目标：有机增长至 100+ 节点

## 3. 设计方案 (Design)

### 3.1 QMD Auto Writer

新建 `08-infrastructure/02-systems/memory/qmd_auto_writer.py`：

```python
class QMDAutoWriter:
    """自动将系统事件转化为 QMD 知识节点."""

    def write_learning(self, topic: str, content: str, source: str) -> str:
        """将 learn() 调用写入 QMD 节点."""

    def write_rfc_node(self, rfc_id: str, title: str, summary: str, links: list[str]) -> str:
        """将 RFC 完成事件写入 QMD 节点，建立与关联 RFC 的边."""

    def write_dream_insight(self, insight: str, gene_ids: list[str]) -> str:
        """将 DreamEngine 洞察写入 QMD 节点."""
```

节点存储路径: `07-memory/11-qmd/`
边关系: QMD frontmatter 的 `Links: []` 字段

### 3.2 learn() 钩子

修改 `BrainMemoryMixin.learn()`:

```python
# 现有: 写 markdown 文件
# 新增: 同时调用 QMDAutoWriter.write_learning()
auto_writer = QMDAutoWriter()
auto_writer.write_learning(topic, content, source="brain_learn")
```

### 3.3 RFC 关闭钩子

修改 `rfc_retro_hook.py` 或 EventLog 订阅器：

```python
# 监听 rfc.closed / rfc.sealed 事件
# 调用 QMDAutoWriter.write_rfc_node()
```

### 3.4 图谱密度指标

```python
# 在 health 命令中展示
node_count = store.get_index_size()['node_count']
edge_count = sum(len(n.get('links', [])) for n in store.get_all_nodes())
density = edge_count / (node_count * (node_count - 1)) if node_count > 1 else 0
```

## 4. 节点 Schema

```yaml
---
Type: Knowledge
ID: kg-{slug}-{yyyymmdd}
Status: ACTIVE
Source: brain_learn | rfc_close | dream_engine
Tags: ["{topic}", "auto-generated"]
Links: ["{related_node_id}"]
Created: '{date}'
Layer: L4
Authority: 04-governance/INDEX.md
---

# {topic}

{content_summary}

## 来源
- 事件类型: {source}
- 原始引用: {source_ref}
```

## 5. 实施计划 (Implementation Plan)

| 步骤 | Todo ID | 描述 |
|------|---------|------|
| 1 | `m2-kg-qmd-writer` | 实现 QMDAutoWriter + learn()/RFC close 钩子 |
| 2 | `m2-kg-graph-density` | 健康面板增加图谱密度指标 |
| 3 | `m2-kg-tests` | 测试覆盖 |

## 6. 影响评估 (Impact)

- **新增文件**: `08-infrastructure/02-systems/memory/qmd_auto_writer.py`
- **修改文件**: `brain_memory_mixin.py` (learn hook), `rfc_retro_hook.py`
- **向后兼容**: 是 — QMD 节点仅追加，不修改现有节点
- **副作用**: `07-memory/11-qmd/` 目录将持续增长（预期每日数节点）

## 7. 验收标准 (Acceptance Criteria)

- [ ] `brain learn "测试主题" "内容"` 后 `brain qmd index` 节点数 +1
- [ ] RFC 关闭后 QMD 中出现对应节点，且与相关节点有边
- [ ] `brain health` 输出图谱密度指标
- [ ] 30 天内有机增长至 50+ 节点（无人工干预）
- [ ] tests/test_knowledge_graph.py 全部通过

## 元机制参考 (EGMP Meta-Mechanisms)

- 本 RFC 遵循 EGMP 元机制协议: 06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md
