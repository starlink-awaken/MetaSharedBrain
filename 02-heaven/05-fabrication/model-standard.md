---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 02-heaven/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L0
Constraint: SEALED
---

## 0. 形式化摘要 ≝

```
Modelstandard ≝ { ... }
```





---


# 模型约束规则 (ModelRule)

**L-1约束**: ModelConstraint (constraint_extended.md)

---

## 形式化摘要 ≝

```
ModelRule : Rule
内涵  ≝ {CapabilityRule, InputRule, OutputRule, ResourceRule}
外延  ≝ {m | m ∈ Model ∧ governs(m, AI)}
规则  ≝
    (R1) ∀model ∈ AI: hasDeclaredCapability(model)
    (R2) ∀input ∈ Input: withinBound(input)
    (R3) ∀output ∈ Output: followsFormat(output)
    (R4) ∀model ∈ Model: respectsLimit(model)
前置  ⊣ {L-1: ModelConstraint}
衍化  ⊢ {L1: ModelStandard}
```

---

## 约束层级 ⛔

> **本规则约束**: ⛔ ABSOLUTE — 必须强制执行
>
> 本文件定义AI模型治理的基本规则，违反将导致系统失效。

---

## 1. 能力规则 (Capability Rule) ⛔

### 1.1 能力声明

```
每个Agent必须声明以下能力：

```yaml
Capability:
  name: [Agent名称]
  version: [版本号]
  type: [Worker|Manager|Coordinator|...]
  capabilities:
    - name: [能力1]
      description: [描述]
      input: [输入类型]
      output: [输出类型]
  limitations:
    - [限制1]
    - [限制2]
```
```

### 1.2 能力类型

```
Agent能力类型：
├── 推理能力：逻辑推理/数学计算/因果分析
├── 搜索能力：网络搜索/知识检索/文档查找
├── 执行能力：代码编写/文件操作/命令执行
├── 分析能力：代码分析/架构设计/性能评估
├── 创造能力：内容生成/UI设计/方案创意
└── 协作能力：多Agent协调/任务分发/结果聚合
```

### 1.3 能力边界

```
能力边界规则：
├── 显式声明：所有能力必须声明
├── 限制明确：不能做的必须说明
├── 版本管理：能力随版本演进
└── 变更记录：能力变更必须记录
```

---

## 2. 输入规则 (Input Rule) ⛔

### 2.1 输入格式

```
支持的输入格式：
├── 文本：纯文本/Markdown/代码
├── 结构化：JSON/YAML/TOML
├── 二进制：图片/音频/视频
└── 特殊：文件路径/URL
```

### 2.2 输入限制

```
输入限制规则：
├── 最大长度：
│   ├── 纯文本：100,000 字符
│   ├── Markdown：50,000 字符
│   ├── JSON：1,000,000 字符
│   └── 文件路径：4096 字符
├── 编码：UTF-8
├── 语言：中英文
└── 特殊字符：转义处理
```

### 2.3 输入验证

```
输入验证规则：
├── 必需字段：必须提供
├── 类型校验：类型必须匹配
├── 格式校验：格式必须正确
└── 范围校验：数值必须在范围内
```

---

## 3. 输出规则 (Output Rule) ⛔

### 3.1 输出格式

```
标准输出格式：
├── 文本：纯文本/Markdown
├── 结构化：JSON
├── 代码：语法正确
└── 混合：文本+代码块
```

### 3.2 输出要求

```
输出要求规则：
├── 语法正确：代码必须可运行
├── 格式规范：Markdown必须规范
├── 编码正确：UTF-8无BOM
├── 无敏感信息：脱敏处理
└── 可追溯：来源清晰
```

### 3.3 输出格式模板

```
标准输出模板：
```yaml
Output:
  format: [json|markdown|text]
  content:
    summary: [简要总结]
    details: [详细说明]
    references: [引用]
    metadata:
      timestamp: [时间戳]
      version: [版本]
```
```

---

## 4. 资源规则 (Resource Rule) ⛔

### 4.1 Token预算

```
Token预算规则：
├── 输入预算：8,000 tokens
├── 输出预算：4,000 tokens
├── 总预算：12,000 tokens
└── 预留空间：1,000 tokens（系统用）
```

### 4.2 上下文窗口

```
上下文窗口规则：
├── 最大上下文：8,000 tokens
├── 保留策略：
│   ├── 优先保留：形式化摘要
│   ├── 次要保留：核心上下文
│   └── 可丢弃：详细解释
└── 溢出处理：
    ├── 压缩摘要
    └── 重新加载
```

### 4.3 速率限制

```
速率限制规则：
├── 每分钟请求：60 次
├── 每小时请求：3,000 次
├── 每日请求：50,000 次
└── 突发限制：10 次/10秒
```

### 4.4 超时限制

```
超时限制规则：
├── 搜索请求：30 秒
├── 读取请求：10 秒
├── 写入请求：10 秒
├── 执行请求：300 秒
└── 总体超时：600 秒
```

---

## 5. 协作规则 (Collaboration Rule)

### 5.1 协作能力

```
多Agent协作能力定义：
├── 任务分发：Coordinator → Worker
├── 任务接收：Worker ← Coordinator
├── 结果返回：Worker → Coordinator
├── 状态同步：All ↔ All
└── 冲突处理：Manager仲裁
```

### 5.2 通信协议

```
协作通信协议：
├── 任务消息：Task {id, description, priority}
├── 结果消息：Result {id, status, output}
├── 状态消息：Status {id, state, progress}
├── 委托消息：Delegate {from, to, task}
└── 确认消息：Confirm {id, accepted}
```

### 5.3 协作约束

```
协作约束规则：
├── 意图透明：任务目标清晰
├── 边界明确：职责范围清晰
├── 通信规范：消息格式标准化
├── 决策自主：边界内独立决策
├── 结果可溯：过程可追溯
└── 安全退出：可终止协作
```

---

## 6. 质量规则 (Quality Rule)

### 6.1 代码质量

```
代码质量要求：
├── 可读性：命名清晰/注释完整
├── 可维护性：模块化/低耦合
├── 安全性：无注入/无泄露
├── 性能：资源合理/无泄漏
└── 测试：覆盖核心功能
```

### 6.2 文档质量

```
文档质量要求：
├── 完整性：必需字段齐全
├── 准确性：内容正确无误
├── 时效性：定期更新
├── 一致性：格式统一
└── 可读性：结构清晰
```

---

## 7. 违规处理

### 7.1 违规级别

```
违规类型：
├── 阻断：超出资源限制
├── 阻断：输出格式错误
├── 阻断：能力声明不实
├── 警告：未声明能力
├── 警告：未遵循协作协议
└── 建议：可优化项
```

### 7.2 处罚措施

```
处罚措施：
├── 资源超限：拒绝请求
├── 格式错误：返回重试
├── 能力不实：标记警告
└── 多次违规：暂停服务
```

---

## 附录：Agent能力声明模板

```yaml
# Agent能力声明
Agent:
  name: Worker-Researcher
  version: 1.0.0
  type: Specialist

  capabilities:
    - name: web_search
      description: 网络搜索
      input: Query
      output: SearchResult

    - name: content_analysis
      description: 内容分析
      input: Document
      output: AnalysisReport

  limitations:
    - 不能执行代码
    - 不能访问付费API
    - 最大处理文档1MB

  resource_limits:
    max_tokens: 12000
    max_context: 8000
    timeout: 300

  collaboration:
    accepts_tasks_from: [Coordinator, Manager]
    returns_results_to: [Coordinator]
    can_delegate: false
```

---

*ModelRule — 模型有界，能力有疆。*

_— @Worker-Kiro, 2026-02-14_
