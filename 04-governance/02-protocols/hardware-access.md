---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L2
Authority: 04-governance/INDEX.md
---


## 0. 形式化摘要 ≝

```
Document(hardware-access) ⊢ Integrated
```

# 🛡️ 硬件访问治理协议 (Hardware Access Protocol)

## 1. 触发条件
- 任何通过 ZeroClaw 发起的物理动作请求。

## 2. 机制 (Mechanisms)
- **等级验证**: 请求方必须具备 SENIOR 或更高等级。
- **共识检查**: 涉及功率变更的操作必须经过 2/3 多数派共识。
- **审计留痕**: 所有物理操作必须强制记入 memory.db。

## 3. 约束 (Constraints)
- 禁止在能量低于 10% 时执行物理动作。