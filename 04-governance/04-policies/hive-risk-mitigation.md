---
Type: Policy
Status: WIP
Version: 1.0
Owner: '@Devil'
Created: 2026-02-23
Layer: L2
Authority: 04-governance/INDEX.md
---

# 🐝 蜂巢风险缓解策略 (Risk Mitigation)

针对 Council Report V5 提出的风险敞口，建立以下防御协议。

## 1. 针对 S-01 (极端人格化)
- **人格断路器**: 当子体输出的“惊喜”采纳率连续 5 次 < 10% 时，强制重置其熵种子到安全基线。
- **元指令强制**: L0 基因中包含 `Never_Override_Prime_Directives` 硬约束。

## 2. 针对 S-02 (主权握手 MITM)
- **双向主权验证**: 
  - 握手前必须通过 `Sovereign Bridge` 进行物理环境指纹比对。
  - 使用端到端非对称加密，私钥存储在 `HSM (硬件安全模块)` 模拟层中。

## 3. 针对 S-03 (EU 女巫攻击)
- **声誉加权**: 治理权重 = `EU_Amount * Trust_Circle_Multiplier`。
- **物理锚定**: 每个 SharedBrain 实例必须绑定唯一的 `Device_UID`。

## 4. 针对 S-07 (矩阵组合爆炸)
- **类集继承**: 仅维护 5-7 个核心基类（Base-Role Classes），个性化部分作为瞬时上下文处理，不进入持久化 PROFILE。
