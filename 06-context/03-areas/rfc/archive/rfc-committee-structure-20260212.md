---
Type: "Governance Infrastructure (\u6CBB\u7406\u57FA\u7840\u8BBE\u65BD)"
ID: RFC-COMMITTEE
Status: ACTIVE
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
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



# 🏛️ RFC: Committee 目录结构标准化

**Approved by**: @Prime
**Compatible With**: 所有现有 L0 文件, RFC Architecture v2 Genesis

---

## 0. Abstract (摘要)

本 RFC 提出 `Agents/Committee/` 目录的标准化重构方案。

当前 `Agents/Committee/RFC_Feedback/` 目录存在以下问题：
- **命名规范不统一** — 多种命名风格并存 (Feedback/Review/by_Claude/opencode)
- **结构扁平混乱** — 所有反馈文件在同一层级，难以按 RFC 组织
- **原始文件混杂** — `*_opencode.md` 原始 RFC 文件不应与反馈混杂
- **缺少索引** — 无法快速定位特定 RFC 的所有反馈
- **缺少基础设施** — 无 README、INDEX、模板

本 RFC 提出分层目录结构、统一命名规范、RFC 缩写对照表、以及完整的运营保障机制，为 Board 成立后的正式审议奠定基础。

---

## 1. 当前状态分析 (Current State)

### 1.1 目录结构现状

```
Agents/Committee/
├── RFC_Feedback/          # 20 个反馈文件，命名混乱
├── Discussion/            # 1 个讨论文件
├── Voting/                # 空目录
└── [缺 INDEX.md, README.md, Templates/]
```

### 1.2 命名规范混乱统计

| 命名风格               | 数量 | 示例                                                         | 问题         |
| :--------------------- | :--- | :----------------------------------------------------------- | :----------- |
| `RFC_..._Feedback_...` | ~6   | `RFC_Architecture_v2_Genesis_Feedback_20260211_v2_pai.md`    | 较长         |
| `RFC_..._Review_...`   | ~3   | `RFC_Role_Runtime_Infrastructure_Review_20260212.md`         | 变体         |
| `RFC_..._opencode.md`  | 2    | `RFC_Architecture_v2_Genesis_20260211_opencode.md`           | 原始文件混入 |
| `RFC_..._v2/v3_...`    | ~4   | `RFC_Architecture_v2_Genesis_20260211_v2.2_review_*.md`      | 版本号混乱   |
| `by_Claude`            | 2    | `RFC_Architecture_v2_Genesis_Feedback_by_Claude_20260211.md` | 不规范       |

### 1.3 识别的具体问题

| 问题                      | 严重度 | 影响                        |
| :------------------------ | :----- | :-------------------------- |
| 原始 RFC 文件混入反馈目录 | 高     | 反馈目录职责不清            |
| 命名不统一                | 中     | 难以快速定位和过滤          |
| 扁平结构                  | 中     | 多 RFC 反馈混杂             |
| 缺少索引                  | 高     | 无法按 RFC 快速查找所有反馈 |
| 缺少基础设施              | 高     | 新反馈提交无标准            |

---

## 2. 提议方案 (Proposed Solution)

### 2.1 新目录结构

```
Agents/Committee/
├── README.md                           # Committee 用途说明 (新增)
├── INDEX.md                            # RFC 反馈全局索引 (新增)
├── ABBREVIATIONS.md                     # RFC 缩写对照表 (新增)
├── Templates/                          # 反馈模板 (新增)
│   ├── RFC_FEEDBACK_TEMPLATE.md        # 反馈提交模板
│   └── RFC_SUMMARY_TEMPLATE.md         # RFC 议题汇总模板
├── Active/                             # 活跃 RFC 的反馈 (新增)
│   ├── RFC_RRI_20260212/               # 按 RFC 分组
│   │   ├── README.md                   # RFC 简要说明
│   │   ├── RFC_RRI_Claude_REVIEW_20260212.md
│   │   ├── RFC_RRI_Gemini_REVIEW_20260212.md
│   │   └── SUMMARY.md                  # 该 RFC 的审议汇总 (待创建)
│   └── RFC_ARCH_v2_20260211/
│       └── ...
├── Archive/                            # 已归档的 RFC 反馈 (新增)
│   ├── RFC_VISION_20260211/
│   │   └── ...
│   └── RFC_FGA_20260211/               # Formalizing Agent Governance
│       └── ...
├── Discussion/                         # 保持不变
│   └── RFC_VISION_MAP_Discussion_20260211.md
└── Voting/                             # 保持为空，待 Board 成立启用
    └── [Placehold for future voting records]
```

### 2.2 统一命名规范

#### 2.2.1 RFC 反馈文件命名

```
格式: RFC_{RFC缩写}_{Worker标识}_REVIEW_{日期}.md

示例:
  RFC_RRI_Claude_REVIEW_20260212.md
  RFC_ARCH_v2_Gemini_REVIEW_20260211.md
  RFC_VISION_Sage_REVIEW_20260211.md
```

#### 2.2.2 Worker 标识对照表

| Worker               | 文件标识    | 说明            |
| :------------------- | :---------- | :-------------- |
| @Worker-Claude / PAI | Claude      | 统一使用 Claude |
| @Worker-Gemini       | Gemini      | -               |
| @Worker-Kiro         | Kiro        | -               |
| @Worker-Codex        | Codex       | -               |
| @Worker-OpenCode     | OpenCode    | -               |
| @Worker-Antigravity  | Antigravity | -               |
| @Prime               | Prime       | 用户直接反馈    |

#### 2.2.3 RFC 缩写对照表 (ABBREVIATIONS.md)

| RFC 全名                     | 缩写   | 版本 | 用途     |
| :--------------------------- | :----- | :--- | :------- |
| Architecture v2 Genesis      | ARCH   | v2.3 | 文件命名 |
| Role Runtime Infrastructure  | RRI    | -    | 文件命名 |
| VISION MAP                   | VISION | -    | 文件命名 |
| Formalizing Agent Governance | FGA    | -    | 文件命名 |
| Structure Refactoring        | SR     | -    | 文件命名 |

### 2.3 新增基础设施文件

#### 2.3.1 README.md 结构

```markdown
# Committee — RFC 审议与反馈中心


## 快速导航
- [INDEX.md](../../../../03-vision/INDEX.md) — 按浏览所有 RFC 反馈
- ABBREVIATIONS.md（历史链接：`ABBREVIATIONS.md`） — RFC 缩写对照
- Templates/（历史链接：`10-support/03-templates/`） — 反馈提交模板

## 目录说明
- `Active/` — 活跃/审议中 RFC 的反馈
- `Archive/` — 已关闭/归档的 RFC 反馈
- `Discussion/` — RFC 讨论记录
- `Voting/` — Board 投票记录 (待 Board 成立启用)

## 运营保障
依据 `Standards/GovernanceOps.md` 执行。
```

#### 2.3.2 INDEX.md 结构

```markdown
# RFC 反馈索引

更新时间: {timestamp}

## 活跃 RFC (Active)

| RFC                         | 缩写 | 状态          | 反馈数量 | 最新日期   | 目录                                                         |
| :-------------------------- | :--- | :------------ | :------- | :--------- | :----------------------------------------------------------- |
| Role Runtime Infrastructure | RRI  | DRAFT         | 2        | 2026-02-12 | Active/RFC_RRI_20260212/（历史链接：`Active/RFC_RRI_20260212/`）         |
| Architecture v2 Genesis     | ARCH | APPROVED v2.3 | 8        | 2026-02-11 | Active/RFC_ARCH_v2_20260211/（历史链接：`Active/RFC_ARCH_v2_20260211/`） |

## 已归档 (Archive)

| RFC        | 缩写   | 最终状态 | 归档日期   | 目录                                                                      |
| :--------- | :----- | :------- | :--------- | :------------------------------------------------------------------------ |
| VISION MAP | VISION | APPROVED | 2026-02-11 | Archive/RFC_VISION_20260211/（历史链接：`09-output/02-archive/RFC_VISION_20260211/`） |
```

---

## 3. 迁移计划 (Migration Plan)

### 3.1 迁移分类

| 操作       | 源文件          | 目标位置                                                       | 数量 |
| :--------- | :-------------- | :------------------------------------------------------------- | :--- |
| **移除**   | `*_opencode.md` | ~~移至 `Context/RFC_Active/`~~ 重命名为标准格式 (实为反馈文件) | 2    |
| **重命名** | `by_Claude`     | 标准格式                                                       | 2    |
| **归档**   | `RFC_VISION_*`  | `Archive/RFC_VISION_20260211/`                                 | ~2   |
| **分组**   | `RFC_RRI_*`     | `Active/RFC_RRI_20260212/`                                     | 2    |
| **分组**   | `RFC_ARCH_*`    | `Active/RFC_ARCH_v2_20260211/`                                 | ~8   |
| **分组**   | `RFC_FAG_*`     | `Archive/RFC_FGA_20260211/`                                    | ~1   |

### 3.2 迁移执行步骤

```
[Phase 1] 基础设施创建
  □ 创建 README.md
  □ 创建 ABBREVIATIONS.md
  □ 创建 INDEX.md (初始版本)
  □ 创建 Templates/ 目录
  □ 创建 RFC_FEEDBACK_TEMPLATE.md

[Phase 2] 目录结构创建
  □ 创建 Active/ 目录
  □ 创建 Archive/ 目录
  □ 创建 RFC_RRI_20260212/ 子目录
  □ 创建 RFC_ARCH_v2_20260211/ 子目录
  □ 创建 RFC_VISION_20260211/ 子目录 (Archive)

[Phase 3] 文件迁移
  □ 重命名 `*_opencode.md` 为标准格式 (实为反馈文件，不移走)
  □ 重命名 `by_Claude` 文件
  □ 迁移 RFC_RRI_* → Active/RFC_RRI_20260212/
  □ 迁移 RFC_ARCH_* → Active/RFC_ARCH_v2_20260211/
  □ 迁移 RFC_VISION_* → Archive/RFC_VISION_20260211/
  □ 迁移 RFC_FGA_* → Archive/RFC_FGA_20260211/

[Phase 4] 清理与验证
  □ 验证所有文件已迁移
  □ 更新 INDEX.md
  □ 删除空的 RFC_Feedback/ (或保留为重定向)
```

---

## 4. 运营保障 (Operationalization)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

### 4.1 七项必答 (Seven Must-Answers)

| #    | 维度     | 声明                                                                                                                 |
| :--- | :------- | :------------------------------------------------------------------------------------------------------------------- |
| O-1  | 执行者   | @Keeper — 负责维护 INDEX.md 和目录结构一致性                                                                         |
| O-2  | 监督者   | @GM Patrol — Sprint 巡检时检查 Committee 结构合规性                                                                  |
| O-3  | 触发条件 | **事件驱动**: 新 RFC 反馈提交时<br>**定期**: 每 Sprint 结束时                                                        |
| O-4  | 违规后果 | V-1: 提醒修正命名<br>V-2: 记录违规日志<br>V-3: 拒绝非标准格式反馈                                                    |
| O-5  | 资源需求 | Token: ~2K/次 (INDEX 更新)<br>时间: ~5min/次 (维护检查)                                                              |
| O-6  | 权限需求 | 读取/写入 `Agents/Committee/` 所有子目录                                                                             |
| O-7  | 过渡方案 | **Pre-Genesis**: @Worker-Claude (创建) + @Worker-Kiro (维护)<br>**Post-Genesis**: @Keeper (执行) + @GM Patrol (监督) |

---

## 5. 模板文件 (Templates)

### 5.1 RFC 反馈提交模板

```markdown
# RFC Feedback: {RFC Title}


---

## 1. 总体评价 (Executive Summary)

[一句话总结你的整体意见]

### 综合评分

| 维度       | 评分       | 说明       |
| :--------- | :--------- | :--------- |
| **完整性** | ⭐⭐⭐⭐⭐ X/10 | [简短说明] |
| **一致性** | ⭐⭐⭐⭐⭐ X/10 | [简短说明] |
| **可行性** | ⭐⭐⭐⭐⭐ X/10 | [简短说明] |

---

## 2. 详细分析

[展开你的具体分析...]

---

## 3. 关键优点

- [优点 1]
- [优点 2]

---

## 4. 需要改进的问题

| 优先级 | 问题   | 建议   |
| :----- | :----- | :----- |
| P0     | [问题] | [建议] |
| P1     | [问题] | [建议] |

---

## 5. 结论

[最终建议和理由]

---
*Reviewed by @Worker-{Name} | YYYY-MM-DD*
```

---

## 6. 兼容性声明 (Compatibility)

### 6.1 与现有系统的兼容性

| 组件                        | 兼容方式                                                            |
| :-------------------------- | :------------------------------------------------------------------ |
| Charter.md                  | 完全兼容 — 不涉及 Board 结构变更                                    |
| GovernanceOps.md            | 完全兼容 — 遵循运营保障清单                                         |
| RFC Architecture v2 Genesis | 完全兼容 — 不涉及架构变更                                           |
| Protocols/C-Hive.md §5      | 完全兼容 — RFC 反馈存储位置与 C-Hive §5.4 一致，本 RFC 细化目录结构 |
| Soul Interface v1.0         | 无关联                                                              |

---

## 7. 实施时间线 (Timeline)

| 阶段        | 行动           | 负责人                  | 预计时间 |
| :---------- | :------------- | :---------------------- | :------- |
| **Phase 0** | RFC 审议与批准 | @Prime                  | 1-2 天   |
| **Phase 1** | 基础设施创建   | @Worker-Claude          | 1 小时   |
| **Phase 2** | 目录结构创建   | @Worker-Claude          | 30 分钟  |
| **Phase 3** | 文件迁移       | @Worker-Kiro            | 2-3 小时 |
| **Phase 4** | 清理与验证     | @Worker-Claude + @Prime | 1 小时   |

**总预计时间**: RFC 批准后 ~1 天

---

## 8. 风险评估 (Risk Assessment)

| 风险         | 等级 | 缓解措施                          |
| :----------- | :--- | :-------------------------------- |
| 文件迁移遗漏 | 低   | 迁移后验证文件数量 (应有 20 → 20) |
| 命名冲突     | 低   | 建立缩写对照表避免冲突            |
| 破坏现有链接 | 中   | 保留重定向或更新所有引用          |
| 迁移过程中断 | 低   | 分阶段执行，每阶段可独立验证      |

---

## 9. 开放问题 (Open Questions)

| #    | 问题                                  | 影响       | 建议处理时机  |
| :--- | :------------------------------------ | :--------- | :------------ |
| OQ-1 | 是否保留旧 RFC_Feedback/ 作为重定向？ | 用户习惯   | Phase 4 决定  |
| OQ-2 | Voting/ 目录是否需要提前创建模板？    | 未来 Board | Phase 2 决定  |
| OQ-3 | 是否需要自动化脚本生成 INDEX.md？     | 运营效率   | Phase 3+ 考虑 |

---

## 10. 附录 (Appendix)

### 附录 A: 当前 RFC_Feedback/ 文件清单

```
当前文件列表 (20 个):
├── RFC_Architecture_v2_Genesis_20260211_opencode.md              [重命名 — 实为 OpenCode 反馈]
├── RFC_Architecture_v2_Genesis_20260211_v2.2_review_xiamingxing.md
├── RFC_Architecture_v2_Genesis_Feedback_20260211_v2_pai.md
├── RFC_Architecture_v2_Genesis_Feedback_20260211_v2_codex.md
├── RFC_Architecture_v2_Genesis_Feedback_20260211_v3_codex.md
├── RFC_VISION_Feedback_20260211.md                              [归档]
├── RFC_Architecture_v2_Genesis_20260211_v2_antigravity.md
├── RFC_Architecture_v2_Genesis_Feedback_by_Claude_20260211.md    [重命名]
├── RFC_Role_Runtime_Infrastructure_Review_20260212.md           [重命名]
├── RFC_Architecture_v2_Genesis_20260211_v3_antigravity.md
├── RFC_Formalizing_Agent_Governance_Feedback_20260211.md        [归档]
├── RFC_Architecture_v2_Genesis_20260211_v2.2_review_sisyphus_r3.md
├── RFC_Architecture_v2_Genesis_Feedback_20260211_v3_pai.md
├── RFC_Architecture_v2_Genesis_Feedback_20260211_codex.md
├── RFC_Architecture_v2_Genesis_20260211_v2_sisyphus.md
├── RFC_RRI_Worker-Claude_REVIEW_20260212.md                     [已是标准格式]
├── RFC_Architecture_v2_Genesis_Feedback_20260211_claude_code.md
├── RFC_Architecture_v2_Genesis_Feedback_Round3_by_Claude_20260212.md [重命名]
├── RFC_Review_Architecture_v2_Genesis_antigravity.md
└── RFC_Role_Runtime_Infrastructure_20260212_opencode.md          [重命名 — 实为 OpenCode 反馈]
```

### 附录 B: RFC 缩写建议

| RFC 全名                     | 建议缩写 | 理由                             |
| :--------------------------- | :------- | :------------------------------- |
| Architecture v2 Genesis      | ARCH     | Architecture 标准缩写            |
| Role Runtime Infrastructure  | RRI      | RFC 原文使用                     |
| VISION MAP                   | VISION   | Vision 简洁                      |
| Formalizing Agent Governance | FGA      | Formalizing → Governance → Agent |
| Structure Refactoring        | SR       | Structure Refactoring            |

---

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
