---
Type: RFC
ID: RFC-021
Status: DRAFT
Strategy: Evolution
Pack: SKILLFORGE-v1
Depends-On:
  - RFC-019
Version: 1.0.0
Owner: '@Worker-Carrier'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-22'
Updated: '2026-02-22'
Layer: L3
---

# RFC-021: Bio-SkillForge (Autonomous Strategy Distillation)

## 1. 愿景 (Vision)
SharedBrain 的每一个动作都不应被遗忘。当前的 `event_log.db` 记录了数千条轨迹，但它们是原始数据。**Bio-SkillForge** 旨在将这些原始经验“消化”为可重复使用的“**策略基因 (Genes)**”。

## 2. 技术设计 (Technical Design)

### 2.1 IEU 效用模型
为每个事件标记 `Intent (意图)`, `Experience (轨迹)`, `Utility (效用/Q值)`。
- **High Q (>0.8)**: 成功解决复杂问题的轨迹。
- **Low Q (<0.3)**: 触发治理违规或任务失败的轨迹。

### 2.2 蒸馏流程 (Distillation)
1. **收集**：从 `event_log.db` 提取特定 Task 的完整节点链。
2. **压缩**：教师模型 (o3/R1) 分析链条，移除中间冗余步骤，提取核心逻辑。
3. **固化**：生成 `L3: GENE` 文件，存入 `07-memory/06-learnings/`。

### 2.3 GEP 协议兼容性
基因格式符合 Genome Evolution Protocol：
```json
{
  "gene_id": "sha256",
  "name": "refactor-dir-pattern",
  "logic": "steps...",
  "precedents": ["event_id_1", "event_id_2"]
}
```

## 3. 任务清单 (Action Items)
- [ ] **Task 3.1**: 实现 `07-memory/06-learnings/skillforge_distiller.py`。
- [ ] **Task 3.2**: 建立 Q-value 标记规则集。
- [ ] **Task 3.3**: 在 `Neural Pulsar` 中集成“梦境模式”复盘任务。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
