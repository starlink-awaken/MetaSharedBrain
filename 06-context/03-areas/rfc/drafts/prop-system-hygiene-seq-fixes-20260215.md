---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
---

## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 提案：系统卫生修复（按序执行）

## 0. 摘要
针对当前系统的通信、路径、标准文件缺失与文档规范问题，执行一轮按序修复，并以公告同步全局。

## 1. 目标
1. 恢复最小可用通信路径（Bulletin/Inbox）。
2. 统一标准与协议路径策略，降低断链风险。
3. 恢复缺失标准文件到权威目录。
4. 规范 Bulletin 路径大小写。
5. 修复 DocumentStandard 重复 Frontmatter。
6. 处理 orphans 中的关键标准文件。

## 2. 范围
仅修改非归档目录中的核心运行文件；历史归档保持不动，避免重写历史。

## 3. 执行顺序
1. 重建 Inbox 最小结构
2. 路径策略与索引修复
3. 恢复标准文件
4. Bulletin 路径统一
5. DocumentStandard 清理
6. orphans 关键文件迁移

## 4. 风险控制
避免批量替换历史文档；对关键路径变更发布公告。

## 5. 自检 (L0)
- [x] 任务对齐（来自 @Prime 指令）
- [x] 范围未漂移（仅系统卫生）
- [x] 修改可回溯（通过提案 + 公告）
