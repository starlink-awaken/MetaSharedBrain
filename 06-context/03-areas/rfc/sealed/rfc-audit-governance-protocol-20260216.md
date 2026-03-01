---
Type: RFC
ID: RFC-AUDIT
Status: DRAFT
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


## 0. 形式化摘要 ≝

```
Rfcauditgovernanceprotocol20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
AGP ≝ {Scope, Evidence, Boundary, Process, Result}
∀f ∈ Doc: audited(f) ⇒ verifiable(f)
∃e: EvidenceChain(e) ∧ binds(e, f)
□(authority_chain(f) ∧ boundary_respected(f))
AGP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Audit Governance Protocol (AGP)

## 0. 摘要 (Abstract)
AGP 是 EGMP 的“证据与边界执行子协议”。它将审计提升为制度性约束，定义审计触发、证据链、授权链验证、异常修复与结果反馈机制，用于保障系统演化的可验证性与可控性。

## 1. 上层锚定 (L-2/L-1/L0)
- **L-2**: 演化必须可验证。
- **L-1**: 证据优先、闭环可证明。
- **L0**: 权限边界与审计链不可缺失。

## 2. 范围 (Scope)
- 默认覆盖 L-2 ~ L4（可按 RFC 指定裁剪）。
- 默认对象：非代码文件；可选包含脚本与配置。
- 默认排除：`node_modules/`、外部备份与临时目录（除非特别声明）。

## 3. 审计标准 (Audit Standards)
1. **元数据完整性**: 必含 `Status/Version/Owner/Authority/Created/Layer/Constraint`。
2. **结构完整性**: 必含“形式化摘要”“约束层级”。
3. **语义一致性**: Authority 指向应符合所在层级 INDEX。
4. **格式可解析**: Frontmatter 可被解析器读取。
5. **链接健全性**: 校验文件存在性与路径一致性（可扩展）。

## 4. 证据链要求 (Evidence Chain)
### 4.1 最小证据字段集
- Source
- Decision
- Output
- Authority
- Timestamp

### 4.2 证据链结构
```
EvidenceChain := {Source, Decision, Output, Authority, Timestamp}
```

## 5. 权限边界审计 (Authority & Boundary)
- Authority 必须归属当前层级 INDEX。
- 跨层审计允许，但跨层修改必须触发例外审议。

## 6. 审计流程 (Process)
1. **准备**: 选定范围与排除规则，创建备份。
2. **审计**: 自动审计 + 抽样人工复核。
3. **修复**: 自动修复 + 人工确认异常。
4. **校验**: 再次审计确认 issues=0。
5. **发布**: 报告归档 + 公告同步。

## 7. 异常与修复
- 审计失败 → 进入修复流程。
- 修复失败 → 回滚或进入争议分支。

## 8. 结果反馈与权重
- 审计结果应影响 Worker 权重：
  - 反复缺失证据或越权修改 → 权重下降
  - 高质量修复与闭环 → 权重上升

## 9. 与 EGMP 关系
AGP 为 EGMP 的 Evidence + Authority 子协议，必须遵守 EGMP 证据链与边界约束。

## 10. 附录
- 元协议：`06-context/30-areas/rfc/active/rfc--egmp-meta-protocol--20260216.md`
- 旧提案：`06-context/30-areas/rfc/active/rfc--audit-framework--20260216.md`
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`