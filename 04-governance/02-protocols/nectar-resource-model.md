---
Type: Spec
Status: WIP
Version: 1.0
Owner: '@BeeQueen'
Created: 2026-02-23
Layer: L2
Authority: 04-governance/INDEX.md
---

# 附录 D: 蜂巢资源模型 (The Nectar Economy Model)

## 1. 蜂蜜 (Nectar) 定义
- **单位**: EU (Energy Unit)，对应算力（Tokens）和存储配额。

## 2. 分配与博弈策略
1. **质押对赌 (Staking & Slashing)**: 
   - Agent 执行高风险/创新任务前需质押一定量 EU。
   - 成功（高 utility）则返还并奖励；失败（s3 回滚或 user 负评）则罚没 (Slash)。
2. **流动性池 (Liquidity Pool)**: 
   - 允许闲置的 Worker 角色将 EU 存入池中供 Executive 临时借贷，解决突发算力需求。
3. **阶梯式验证**:
   - 与 `CRG` 深度挂钩，介入深度越高，所需的 EU 质押门槛越高。

## 3. 经济防线
- **女巫攻击防护**: EU 的治理权重与 `Circle` 等级和物理设备指纹锚定，防止虚拟账号稀释权重。
