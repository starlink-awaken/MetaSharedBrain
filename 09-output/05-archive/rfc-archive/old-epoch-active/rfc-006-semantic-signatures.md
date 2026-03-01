---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
ID: RFC-006
Layer: L3
Authority: 06-context/INDEX.md
---


# RFC-006: AST-Native Semantic Logic Signatures

## 1. 摘要 (Summary)
废弃基于正则表达式的简单意图预测，引入“代码逻辑签名”机制。通过静态分析 Worker 生成的代码 AST，提取精确的“副作用清单”，并将其作为 `Governor` 的决策依据。

## 2. 动机 (Motivation)
- **伪装风险**: 代码可以通过字符串拼接绕过正则扫描。
- **语义偏差**: `Matrix` 目前无法区分“读取配置”与“读取并篡改配置”的逻辑差异。

## 3. 详细方案 (Detailed Design)

### 3.1. Logic Signature 提取
- **Node Analysis**: 识别 AST 中所有的 `Call`, `Assign`, `Attribute` 节点。
- **Reachability Mapping**: 追踪变量流向，确定操作是否涉及跨层级数据传输。

### 3.2. 签名对比规则
- **Whitelist**: 允许特定的方法调用链（如 `memory.commit`）。
- **Blacklist**: 严禁在 L3 以上代码中出现涉及 L0/L1 目录的 `Write` AST 节点。

### 3.3. 实施路径
1. 更新 `MatrixEngine.scan_semantic_compliance`。
2. 将 AST 结果封装为 `SemanticPayload`。
3. `InSituGovernor` 新增 `validate_logic_signature(payload)` 方法。

## 4. 验收标准 (Acceptance Criteria)
- [ ] 能够识别混淆后的写入操作（如 `getattr(os, "sy"+"stem")`）。
- [ ] 所有的 SkillForge 生成技能必须通过 AST 签名校验。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
