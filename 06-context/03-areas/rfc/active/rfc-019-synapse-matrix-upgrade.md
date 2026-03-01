---
Type: RFC
ID: RFC-019
Status: ACTIVE
Strategy: Evolution
Pack: SKILLFORGE-v1
Version: 2.1.0
Owner: '@Worker-Carrier'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-22'
Updated: '2026-02-22'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Matrix_V2_Core ≝ {
    Schema: Relational-Graph (SQLite),
    Engine: BFS-Spreading-Activation,
    Memory_Model: xMemory (4-Layer Decoupling),
    Consistency: 3PC-Event-Log
}
```

# RFC-019: Matrix-Graph Architecture & Recursive SkillForge (Detailed Spec)

## 1. 详细架构设计 (Detailed Architecture)

### 1.1 存储引擎：Relational-Graph (SQLite)
为了兼顾检索性能与本地主权，我们放弃复杂的外部图数据库，直接在 SQLite 上构建符号关系层。

```sql
-- 节点表：存储原子记忆
CREATE TABLE nodes (
    id TEXT PRIMARY KEY,
    type TEXT CHECK(type IN ('episodic', 'semantic', 'theme', 'gene')),
    content TEXT NOT NULL,
    embedding_id TEXT, -- 关联外部向量库
    utility_q REAL DEFAULT 0.5,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 关系边表：定义逻辑链路
CREATE TABLE edges (
    source_id TEXT,
    target_id TEXT,
    predicate TEXT, -- CAUSAL_OF, PART_OF, ASSOCIATED_WITH, SEQUENTIAL
    weight REAL DEFAULT 1.0,
    PRIMARY KEY (source_id, target_id, predicate),
    FOREIGN KEY (source_id) REFERENCES nodes(id),
    FOREIGN KEY (target_id) REFERENCES nodes(id)
);
```

### 1.2 检索算法：扩散激活 (Spreading Activation)
系统不再仅仅执行 Top-K 向量搜索，而是以搜索结果为“种子”，在图谱中进行能量扩散。

1.  **Seed Injection**: 向量搜索返回 Top-3 节点，每个分配能量 $E_0 = 1.0$。
2.  **Activation Loop (BFS)**:
    - 遍历种子节点的 `edges`。
    - 邻居节点能量计算：$E_{neighbor} = \sum (E_{source} \cdot w_{edge} \cdot \lambda)$，其中 $\lambda$ 为衰减因子（建议 0.7）。
3.  **Context Selection**: 最终按 $E$ 值排序，选择总和不超过 2000 tokens 的节点集合。

### 1.3 SkillForge 自动化管道
```python
def distill_skill(trajectory_id):
    """
    1. 获取执行轨迹中的所有 Episodic 节点。
    2. 如果该任务 Utility (Q) > 0.8:
       - 调用 Teacher 模型抽象出 'General Principle' (Gene)。
       - 建立 Gene 与 Task-Intention 的 CAUSAL 边。
    3. 如果 Q < 0.3:
       - 标记为 'Precedent Warning'。
    """
```

---

## 2. 多角色内部审议记录 (Review Log)

### 🧑‍💻 Builder (建造者) - APPROVED
> “SQLite 方案极具工程品味，避免了引入外部数据库的复杂度。我建议在 `edges` 表上增加索引以应对 BFS 的深度遍历开销。”

### ⚡️ Devil (批判者) - CONDITIONALLY APPROVED
> “**风险提示**：扩散激活可能导致非线性的 Token 消耗。必须在算法中加入 `Max_Hops=3` 和 `Token_Budget_Cap` 的硬限制，防止由于关系过于稠密导致的上下文溢出。”

### 🧹 Gardener (园丁) - APPROVED
> “我将在 `Evolution Engine` 中增加一个 `Prune` 任务，定期清理 `nodes` 中能量极低且 30 天未被激活的陈旧节点，保持图谱低熵。”

### 🧠 Sage (贤者) - APPROVED
> “这实现了知识的结构化生长。我们终于从‘记录者’变成了‘理解者’。”

---

## 3. 实施任务分解 (Action Items)

- [ ] **Task 1.1**: 实现 `08-infrastructure/02-systems/matrix/graph_db.py` 核心 Schema 迁移。
- [ ] **Task 1.2**: 编写 BFS 扩散激活检索原型并进行 Benchmark。
- [ ] **Task 1.3**: 集成 `qmd` 作为底层高性能 Embedding 过滤器。
- [ ] **Task 1.4**: 更新 `./brain recall` 命令以支持 `--depth` 参数。

---

## 4. 价值与品味评估 (Value & Taste)
*   **极致本地化**: 100% 运行于 Prime 的本地环境，无数据外泄风险。
*   **自举进化**: 系统通过 `SkillForge` 实现能力的指数级积累。
*   **架构美学**: 利用关系型数据库模拟神经网络的激活动力学，体现了“大道至简”的工程审美。

**请审阅 RFC-019 v2.1.0 深度规格。若无修订意见，请回复“批准实施”，我将立即启动 Task 1.1。**

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
