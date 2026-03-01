---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L4
Authority: 02-heaven/INDEX.md
---


# Trinity Kernel — 三位一体内核架构

> *"治理为骨，认知为脑，执行为手。三者合一，系统自洽。"*

---

## 0. 形式化摘要 ≝

```
TrinityKernel ≝ Kernel{GovernanceOS, CognitiveOS, ExecutionOS}
∀s ∈ {Gov, Cog, Exec}: coupled(s) ∧ constrained_by(Gov)
```

---

## 1. 概述

Trinity Kernel 是 SharedBrain 的操作系统内核，将系统的三个核心关注点统一为不可分割的整体：

| 子系统            | 职责       | 核心资产                          | 层级映射          |
| :---------------- | :--------- | :-------------------------------- | :---------------- |
| **Governance OS** | 约束与合规 | UCF规则引擎、evaluator.py         | L0-L2 (天道→治理) |
| **Cognitive OS**  | 知识与检索 | synapse.py (Protocol-M)、知识图谱 | L-2-L4 (全域)     |
| **Execution OS**  | 执行与闭环 | PCCP、LPP、task_scanner.py        | L3-L4 (角色→运营) |

### 1.1 为什么是"三位一体"

```
      ┌──────────────┐
      │  Governance   │  ← 约束: "什么不可以做"
      │     OS        │     UCF Rules, Layer Flow, Meta-Rules (R/T/I)
      └──────┬───────┘
             │ derives constraints
    ┌────────┴────────┐
    │                 │
┌───▼────┐     ┌──────▼──────┐
│Cognitive│     │  Execution  │
│   OS    │←──→│     OS      │
│         │     │             │
└─────────┘     └─────────────┘
  ↑ 知识检索         ↑ 任务执行
  "什么需要知道"      "什么需要做"
```

三个OS之间的关系：
- **Governance → Cognitive**: 治理规则约束知识图谱的结构完整性
- **Governance → Execution**: 治理规则约束执行流程的合规性
- **Cognitive ↔ Execution**: 知识检索为任务执行提供上下文，任务结果反馈到知识库

---

## 2. Governance OS (治理操作系统)

### 2.1 架构

```
04-governance/04-constraints/
├── rules/              ← UCF规则 (YAML配置)
│   ├── naming.yaml     ← 命名规范 (NC001-NC007)
│   ├── protocol-t.yaml ← 十柱覆盖验证 (PT001-PT005)
│   ├── meta-rules.yaml ← R/T/I元规则 (R001-RTI001)
│   ├── layer-flow.yaml ← 层级流向约束 (LF001-LF030)
│   └── bootstrap.yaml  ← 闭环验证 (BS001-BS004)
├── engine/             ← 规则引擎
│   ├── evaluator.py    ← 规则评估器
│   ├── loader.py       ← 图谱加载器
│   └── parser.py       ← 规则解析器
└── cli.py              ← 命令行接口
```

### 2.2 规则层级

| 层级      | 约束强度 | 违规后果   | 代表规则                 |
| :-------- | :------- | :--------- | :----------------------- |
| L0 (天道) | ⛔ 绝对   | 阻断执行   | R001, T001 (R/T/I)       |
| L1 (愿景) | 🔴 强约束 | 需豁免说明 | PT001-PT003 (Protocol-T) |
| L2 (治理) | 🟠 准则   | 警告+建议  | NC001-NC007, LF001-LF011 |

### 2.3 启动入口

```bash
python governance_sync.py           # 加载所有活跃规则
python governance_sync.py --output json  # JSON格式输出
```

---

## 3. Cognitive OS (认知操作系统)

### 3.1 架构

```
10-support/01-scripts/
├── synapse.py          ← 知识图谱引擎 (Synapse v2)
├── config.yaml         ← 搜索权重配置
└── .brain/             ← 编译产物
    ├── graph.json      ← 图谱数据
    ├── graph.md        ← 可读图谱
    ├── health.md       ← 健康报告
    ├── map.mermaid     ← 可视化
    └── meta.json       ← 元数据
```

### 3.2 Protocol-M (混合搜索协议)

搜索配置从 `config.yaml` 加载：

```yaml
search:
  hybrid_ratio:
    vector: 0.7    # 语义相似度权重
    bm25: 0.3      # 关键词匹配权重
  rerank: true     # 基于图连接的重排序
  top_k: 10        # 返回结果数
```

搜索流程：
1. **BM25 评分**: 基于词频的关键词匹配
2. **向量评分**: 基于词集重叠的语义相似度
3. **混合加权**: `score = bm25_weight × BM25 + vector_weight × Vector`
4. **层级增益**: 高层级文档获得优先权 (L-2: ×1.5, L0: ×1.3)
5. **连通增益**: 高连接度文档获得 ×1.1 增益
6. **重排序**: 基于Top-K候选集内的图连接关系

### 3.3 使用

```bash
python synapse.py build                           # 完整编译
python synapse.py search --query "治理规则"        # Protocol-M搜索
python synapse.py retrieve --task "创建标准"       # 任务检索
python synapse.py health                          # 健康报告
```

---

## 4. Execution OS (执行操作系统)

### 4.1 架构

```
10-support/01-scripts/
├── task_scanner.py     ← 任务发现 (GLOBAL_TODO → Bulletin)
├── pccp_check.py       ← PCCP闭环验证
├── lpp_promote.py      ← 层级晋升执行器
├── lpp.py              ← 层级晋升扫描器
└── kernel_boot.py      ← 统一引导器
```

### 4.2 PCCP 生命周期

```
Plan → Check → Close → Promote
 ⏳      🔄      ✅      📤

每个RFC/Task必须经历完整生命周期：
  Plan:    草案/提议阶段
  Check:   审核/执行阶段
  Close:   完成并总结
  Promote: 归纳到更高层级 (via LPP)
```

### 4.3 LPP 晋升链

```
L4 (Feedback)  →  L3 (Knowledge)  →  L2 (Standard)  →  L1 (Vision)
   M-Extract        P-Promote          S-Promote
   min: 5条          min: 3条           min: 2条
```

### 4.4 使用

```bash
python pccp_check.py scan                         # 扫描未闭环项
python pccp_check.py check --file <path>          # 检查单项
python lpp_promote.py status                      # 查看晋升管线
python lpp_promote.py promote --from <f> --to L3  # 执行晋升
python task_scanner.py --update-bulletin           # 更新任务索引
```

---

## 5. 统一引导 (Kernel Boot)

`kernel_boot.py` 是 Trinity Kernel 的统一入口，启动时执行：

```
[1] Governance Sync   → 加载规则到上下文
[2] Task Scan         → 发现活跃任务
[3] Knowledge Health  → 检查知识图谱健康度
[4] PCCP Check        → 检查未闭环项
[5] Summary           → 输出系统状态摘要
```

```bash
python kernel_boot.py              # 完整引导
python kernel_boot.py --quick      # 快速模式 (仅Governance+Task)
```

---

## 6. 与十柱架构的映射

| 十柱              | Trinity OS             | 交互方式                   |
| :---------------- | :--------------------- | :------------------------- |
| 00-origin         | Cognitive              | 元架构定义被图谱索引       |
| 01-philosophy     | Cognitive              | 哲学维度被检索引用         |
| 02-heaven         | Governance             | 天道层约束被规则引擎执行   |
| 03-vision         | Governance + Cognitive | 愿景被治理约束、被认知检索 |
| 04-governance     | Governance             | 治理规则的物理存储         |
| 05-actors         | Execution              | 角色/任务的执行调度        |
| 06-context        | Execution + Cognitive  | RFC生命周期 + 知识索引     |
| 07-memory         | Cognitive + Execution  | 知识存储 + LPP晋升源       |
| 08-infrastructure | Execution              | Hive通信、系统基建         |
| 09-output         | Execution              | 产出归档                   |
| 10-support        | 全部                   | 脚本/工具的物理位置        |

---

## 7. 演化路径

### 7.1 当前 (Pre-Genesis v1.0)
- UCF规则引擎: YAML配置 + Python评估器
- Protocol-M: BM25 + 关键词重叠 (无真正向量化)
- PCCP: 基于正则的状态检测
- LPP: 手动触发晋升

### 7.2 Genesis (v2.0)
- 规则引擎: 支持复合条件、自动修复建议
- Protocol-M: 接入真正的embedding模型
- PCCP: 自动状态流转 + Hive通知
- LPP: 基于阈值的自动触发

### 7.3 Post-Genesis (v3.0)
- 全自动治理闭环
- 知识图谱实时更新
- 跨Worker协作编排

---

*Authority: @Prime | Layer: L-2 | SEALED*