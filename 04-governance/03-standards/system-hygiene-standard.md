---
Type: Standard
Status: ACTIVE
Version: 1.2
Owner: '@Board'
Created: '2026-02-15'
Updated: '2026-02-26'
Layer: L2
Authority: 04-governance/INDEX.md
---

# 🧹 SharedBrain System Hygiene Standard (AMP v1.2)

## 1. 概述 (Overview)
本标准定义了 SharedBrain 资产库的整洁、有序和可维护性规范。它结合了基础命名与结构要求，以及根据 **RFC-029** 建立的系统自发生态减负协议（AMP）。

## 2. 基础命名规范 (Naming Convention)
- **Kebab-case**: 所有文件名和目录名必须使用全小写字母和中划线 `-`。
  - ✅ `system-hygiene-standard.md`
  - ❌ `SystemHygieneStandard.md`, `system_hygiene.md`, `system hygiene.md`
- **角色前缀**: 角色 Profile 文件必须以 `@` 开头。
  - ✅ `@worker-claude.md`
- **系统文件**: 根目录下的核心系统文件使用全大写。
  - ✅ `SOUL.md`, `METAX.md`, `AGENTS.md`

## 3. 目录与位置规范 (Location & Structure)
- **语义归位**: 文件必须存放在与其 `SemanticLayer` 对应的支柱目录中。
- **禁止冗余索引**: 严禁在支柱根目录以外的深层目录中创建 `README.md`, `INDEX.md` 或 `AGENTS.md`。
- **禁止孤岛**: 任何新目录必须在所属支柱的 `.layermap.yaml` 中有明确定义，或继承自父目录。

## 4. 元数据规范 (Metadata)
- **Frontmatter**: 所有 Markdown 文件必须包含标准的 YAML Frontmatter。
- **必填字段**: `Type`, `Status`, `Version`, `Owner`, `Created`, `Layer`。

## 5. 语义过滤规范 (Semantic Ring - AMP)
任何文件可通过 Frontmatter 声明其“记忆生命周期”：
- **`Status: DEPRECATED`**: 已过时资产，Synapse 应立即停止索引。
- **`Type: ARTIFACT`**: 工具生成的中间产物，不进入知识图谱。
- **`Memory: EPHEMERAL`**: 瞬时意识，仅在当前会话有效，随代谢过程自动遗忘。

## 6. 物理契约规范 (Physical Ring - AMP)
基于文件后缀的自动忽略规则（针对非核心层级 L3-L4）：
- **数据库辅助文件**: `.db-shm`, `.db-wal`, `.sql.bak`。
- **运行环境碎屑**: `.log`, `.tmp`, `.coverage`, `.pyc`, `.DS_Store`。
- **例外规则**: 显式定义在 L0-L2 白名单中的文件不受后缀契约限制。

## 7. 进化降噪规范 (Evolutionary Ring - AMP)
- **熵增侦测**: 系统心跳每 10 次脉冲启动一次 `EntropyRadar`。
- **治理建议**: 凡 I/O 频率占比 > 30% 且不含结构化知识的目录，系统必须主动发出 `hygiene_suggestion` 提醒用户或 Agent。

## 8. 治理操作指令
- **`./brain hygiene`**: 生成全系统“减负报告”，对比已优化与现存噪音。
- **`./brain metabolize`**: 强制执行一次全域记忆清理与特质蒸馏。

---
*Status: MANDATORY | Compliance: ENFORCED BY AMP SERVICE*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
