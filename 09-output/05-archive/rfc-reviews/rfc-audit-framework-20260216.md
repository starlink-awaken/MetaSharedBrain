---
Type: RFC
Status: WIP
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


## 0. 形式化摘要 ≝

```
Rfcauditframework20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
AuditProposal ≝ {Scope, Standard, Process, Evidence}
∀f ∈ Doc: compliant(f, Standard) ⇒ verifiable(f)
∃r: Report(r) ∧ covers(r, Scope)
□ enforce(Standard) ∧ ◇ evolve(Process)
Proposal ⊢ AuditPlan ∧ Findings ⊣ Proposal ⊕ Exceptions
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — 审计框架提案 (Audit Framework Proposal)

## 1. 背景
当前系统已完成多轮文档修复与语义审计，但缺少统一、可复用的**审计框架**。这导致审计流程依赖临时脚本与个人经验，难以形成稳定的治理闭环。

## 2. 目标
- 形成**统一审计标准**与**可重复流程**。
- 明确审计范围、层级、证据与输出格式。
- 将审计结果与治理协议联动，形成持续改进机制。

## 3. 范围
- **覆盖层级**: L-2 ~ L4（默认），可按 RFC 指定缩放。
- **覆盖对象**: 非代码文件为默认对象；可选包含脚本与配置。
- **排除项**: `node_modules/`、外部备份与临时目录（除非 RFC 特别声明）。

## 4. 审计标准 (Standard)
1. **元数据完整性**: 必含 `Status/Version/Owner/Authority/Created/Layer/Constraint`。
2. **结构完整性**: 必含“形式化摘要”“约束层级”。
3. **语义一致性**: Authority 指向应符合所在层级 INDEX。
4. **格式可解析**: Frontmatter YAML 可被解析器读取。
5. **链接健全性**: 仅校验**文件存在性**与**路径拼写一致**（可选扩展为引用解析与双链验证）。

## 4.1 授权链说明 (Authority Chain)
本 RFC 的 Authority 为 `06-context/INDEX.md`，跨层审计的合法性由以下链路支撑：  
`06-context/INDEX.md` ⊣ `04-governance/INDEX.md` ⊣ `02-heaven/03-constraint/meta-rules.md`。  
如审计涉及 02-heaven，需先确认是否触发“不可修改”豁免流程。  
**审计可跨层，修改不得越权**：跨层审计不代表跨层修改权限，修改必须遵守各层约束与封印规则。

## 5. 流程 (Process)
1. **自审**: 提案人先进行一次自评审并记录结论；如需修订，先修订完成再进入评审阶段。
2. **准备**: 选定范围与排除规则，创建备份。
3. **审计**: 运行自动审计 + 抽样人工复核。
4. **修复**: 自动修复 + 人工确认异常。
5. **校验**: 再次审计确认 issues=0。
6. **发布**: 报告归档 + 公告同步。

## 5.1 抽样复核规则
- **默认比例**: 5%
- **最小覆盖**: 每个一级目录至少抽样 1 份
> 注：本规则建议在 L2 标准中固化，避免仅停留在 RFC 级别。

## 5.2 自审门槛 (Self-Review Gate)
- 提案人必须提交一份自审记录，格式与评审一致，结论可为 `APPROVED` 或 `APPROVE_WITH_CONDITIONS`。
- 若为 `APPROVE_WITH_CONDITIONS`，须先完成修订并更新自审记录后，方可进入正式评审。

## 6. 证据与产出
- **审计报告**: `09-output/01-09-output/01-reports/YYYYMMDD-semantic-audit-*.md`
- **变更记录**: `09-output/01-09-output/01-reports/YYYYMMDD-audit-changelog.md`（新增，见模板）
- **公告同步**: `08-infrastructure/01-hive/Bulletin.md`

## 6.1 变更记录模板 (Audit Changelog Template)
```
# Audit Changelog — YYYYMMDD

- Scope:
- Exclusions:
- Summary:
- Files Changed:
- Notes:
```
模板可作为参考格式，后续可固化为 `10-support/02-templates/audit-changelog.md`。

## 7. 风险与对策
- **风险**: 批量修复可能引入结构噪声或误判。
- **对策**: 保留备份、使用白名单、分批执行与复核。

## 8. 决策请求
请求批准建立审计框架并纳入 L2 治理标准，作为所有层级审计的统一入口。

## 9. 影响评估
- **正向**: 提高一致性、减少返工、降低认知成本。
- **成本**: 增加一次性规范梳理与维护成本。

## 10. 附录
- 关联标准：`04-governance/03-standards/document-standard.md`
- 相关协议：`04-governance/02-protocols/rfc-protocol.md`
- 命名参考：`06-context/30-areas/rfc/README.md`
  - 本 RFC 命名采用 `RFC-YYYYMMDD-AF-##` 规范。

## 11. 审计例外与记录
- **部分通过**: 允许 issues>0，但必须标注“可忽略项清单”与理由。
- **排除项记录**: 报告中必须列出排除目录，保证可追溯。
 - **时间戳一致性**: 建议纳入审计标准（Updated ≥ Created）。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`