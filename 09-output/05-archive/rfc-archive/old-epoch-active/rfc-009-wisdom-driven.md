---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
ID: RFC-009
Layer: L3
Authority: 06-context/INDEX.md
---


# RFC-009: Wisdom-Driven Architecture (Neural-Symbolic & Metacognition)

## 1. 摘要 (Summary)
本 RFC 旨在吸收 DeepSeek-R1、OpenViking 以及 SKILLRL 等前沿理念，将 SharedBrain 从“规则约束”驱动进化为“智慧与品味”驱动。核心提议包括建立三层记忆架构（viking://）、引入系统 2 审慎思考陷阱、以及基于符号感知的递归自修正闭环。

## 2. 战略对齐 (Strategic Alignment)

| 提炼理念 | 对应层级 | 物理实现机制 |
| :--- | :--- | :--- |
| 品味优先 (Taste) | L-2 Origin | 引入 `ArchitecturalSymmetry` 评价指标 |
| 系统 2 思维 (System-2) | L2 Governance | `DeliberateThinking` 拦截器 (先模拟后执行) |
| 三层记忆 (Viking Context) | L4 Infrastructure | `viking_vfs` (Abstract/Overview/Detail) |
| 经验驱动演化 (SKILLRL) | L3 Actors | `SkillExperienceDistiller` (成功/失败教训提取) |
| 符号级 RAG | L4 Memory | 基于 LSP 的 `SymbolGraphIndexer` |

## 3. 核心设计变更

### 3.1. Viking 记忆协议 (Viking VFS)
在 `07-memory` 引入虚拟文件系统协议。不再随机检索 JSON，而是根据意图层级（L0 摘要 -> L2 源码）进行级联 disclosure。

### 3.2. 系统 2 审慎陷阱 (System-2 Trap)
更新 `Neural Pulsar` 的 P1 (Sensing) 阶段。当检测到高熵增（Energy > 50 或 Coherence Gain < 0.1）的提议时，自动进入 **"Slow Mode"**：
1.  强制调用 `EvolutionSimulator` 进行 10 次不同参数的蒙特卡洛预演。
2.  由两个不同载体的 Agent（如 Antigravity 与 Claude）进行对抗性辩论（Council）。

### 3.3. 符号感知引擎 (Matrix V3)
从文件级扫描降维至符号级扫描。
- 建立 `Symbol-Interaction-Graph`。
- 任何 Action 若修改了具有高出度（High Out-degree）的底层符号（如 `builtins.open`），自动触发最高级拦截。

## 4. 实施路径 (T-Minus Gamma Peak)
1.  **[T0]**: 部署 `viking_vfs.py` 核心协议。
2.  **[T1]**: 在 `cortex` 中集成 `deliberate_thinking.py`。
3.  **[T2]**: 升级 `matrix.py` 为符号索引模式。

## 5. 验收标准
- [ ] 记忆检索的 Token 消耗降低 40% 以上（通过符号 RAG）。
- [ ] 高风险操作的平均决策时间增加 200%（系统 2 特征）。
- [ ] 技能库自动实现 1% 的“坏技能”注销率（SKILLRL 闭环）。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
