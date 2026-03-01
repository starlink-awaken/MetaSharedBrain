---
Type: RFC
ID: rfc--gene-factory-gep-protocol--20260228
Status: DRAFT
Version: 1.0
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L4
Tags: ["GEP", "Gene", "MEMRL", "Evolution", "Inheritance"]
---

# RFC: Gene Factory + GEP (Gene Exchange Protocol)

## 0. 元数据

- **RFC ID**: rfc--gene-factory-gep-protocol--20260228
- **提议者**: @Copilot / Architecture Review
- **状态**: DRAFT
- **影响层级**: L4 (Memory/Evolution), L3 (Actors)
- **优先级**: P2

## 1. 背景与动机 (Background)

当前 MEMRLEngine 已实现意图-经验-效用三元组 (Intent-Experience-Utility)，
并具备 `distill_gene()` 接口，但：

1. **Gene 无法跨 Worker 传播** — 新 Worker 实例从零开始学习，无法继承前代经验
2. **Gene 文件格式未标准化** — 缺乏统一的 `gene-*.qmd` schema
3. **无 crossover 机制** — 不同来源的高质量 Gene 无法融合繁殖
4. **进化闭环未闭合** — DreamEngine → genes.json → Worker 的路径缺失最后一环

这制约了数字生命体系从"单代学习"进化到"多代繁衍"。

## 2. 目标 (Goals)

1. 定义标准化 `gene-*.qmd` 文件格式（可被 QMDStore 索引）
2. 实现 `Gene.crossover(g1, g2)` — 融合两个高效用基因为新基因
3. 实现 `MEMRLEngine.distill_gene()` 写出标准 QMD 格式
4. 实现 GEP Loader — Worker 启动时按 `type_tag` 继承匹配基因
5. 全流程测试覆盖

## 3. 设计方案 (Design)

### 3.1 Gene 数据模型

```python
@dataclass
class Gene:
    id: str                       # gene-{uuid}
    type_tag: str                 # e.g. "rfc-review", "code-fix"
    origin_intent: str            # Intent.id that produced this gene
    distilled_actions: list[str]  # 高效用 action 列表
    utility_score: float          # 触发蒸馏时的效用均值 (>=0.7)
    version: int                  # 变异代数
    parent_genes: list[str]       # crossover 来源
    created_at: str               # ISO 8601
```

### 3.2 gene-*.qmd 文件格式

```yaml
---
Type: Gene
ID: gene-{uuid}
Status: ACTIVE
TypeTag: rfc-review
UtilityScore: 0.85
Version: 1
ParentGenes: []
Created: '2026-02-28'
Layer: L4
---

# Gene: {type_tag}

## Distilled Actions
1. {action_1}
2. {action_2}

## Origin
- Intent: {intent_id}
- Experiences: {exp_count} (utility >= 0.7)
```

存储路径: `07-memory/07-memrl/genes/gene-{uuid}.qmd`

### 3.3 crossover() 算法

```
crossover(g1, g2) -> g3:
  g3.distilled_actions = deduplicate(g1.actions + g2.actions)
  g3.utility_score = weighted_avg(g1, g2)
  g3.version = max(g1.version, g2.version) + 1
  g3.parent_genes = [g1.id, g2.id]
```

### 3.4 GEP Loader (Worker 继承)

```python
def load_genes_for_worker(type_tag: str) -> list[Gene]:
    """Worker 启动时按 type_tag 继承匹配基因."""
    genes = scan_gene_dir(GENE_DIR)
    return [g for g in genes if g.type_tag == type_tag]
```

## 4. 实施计划 (Implementation Plan)

| 步骤 | Todo ID | 描述 |
|------|---------|------|
| 1 | `m2-gep-gene-model` | 定义 Gene 数据模型 + QMD schema |
| 2 | `m2-gep-crossover` | 实现 Gene.crossover() + distill_gene() |
| 3 | `m2-gep-inherit` | 实现 GEP Loader (worker.inherit()) |
| 4 | `m2-gep-tests` | 测试覆盖 |

## 5. 影响评估 (Impact)

- **新增文件**: `08-infrastructure/02-systems/evolution/gene.py`, `gep_loader.py`
- **修改文件**: `memrl_engine.py` (distill_gene output), `memrl_autohook.py`
- **新增目录**: `07-memory/07-memrl/genes/`
- **向后兼容**: 是 — 现有 experiences.json / genes.json 不受影响

## 6. 验收标准 (Acceptance Criteria)

- [ ] `distill_gene()` 产出标准 `gene-*.qmd` 文件
- [ ] `crossover(g1, g2)` 生成融合基因，utility_score 正确加权
- [ ] 新 Worker 通过 GEP Loader 加载匹配 type_tag 的基因
- [ ] tests/test_gene_factory.py 全部通过

## 元机制参考 (EGMP Meta-Mechanisms)

- 本 RFC 遵循 EGMP 元机制协议: 06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md
