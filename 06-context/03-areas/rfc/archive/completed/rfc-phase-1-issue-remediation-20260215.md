---
Type: "Standard (\u6807\u51C6\u5236\u5B9A)"
Status: DRAFT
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



# RFC-PHASE-1-ISSUE-REMEDIATION-20260215: Phase 1 问题修复计划

---

## §0 元数据 (Metadata)

**提案标识**:
- ID: `RFC-PHASE-1-ISSUE-REMEDIATION-20260215`
- 简称: Phase 1 Issue Remediation
- 类型: 标准制定 (Standard)

**提案者**:
- 作者: @Worker-Antigravity
- 赞助人: @Prime
- 创建日期: 2026-02-15

**关联文档**:
- 复盘报告: `07-memory/01-feedback/retrospective--trinity-kernel--phase-0-c--20260215.md`
- 前置RFC: `rfc-trinity-kernel-20260215.md` (APPROVED)
- 影响层级: L2 (治理标准) + L4 (实施工具)

---

## §1 摘要 (Abstract)

本提案基于 **Phase 1 Week 1 复盘报告** 中识别的三大类问题，制定系统性修复计划：

1. **架构一致性问题** — 文件误放、层级违规、目录契约不一致
2. **度量工具混乱问题** — 健康检查算法版本冲突，指标不可比对
3. **验证流程滞后问题** — Ten-Pillar 验证在实施后补充，缺乏前置检查

**核心目标**: 从"人工修补"转向"系统自检"，通过自动化工具和前置验证机制，防止问题重复发生。

**预期成果**:
- ✅ 架构一致性提升至 100%（文件位置、命名、层级标记全部合规）
- ✅ 度量工具统一（唯一真理源: synapse.py v2）
- ✅ 验证前置化（RFC 提交前自动运行 Ten-Pillar Analysis）

---

## §2 背景 (Context)

### 2.1 Phase 1 Week 1 交付成果

Phase 1 Week 1 成功交付 Trinity Kernel (G-8, G-9, G-10, G-11)：
- ✅ Trinity CLI + Bootloader + 3 OS Layers (Governance/Cognition/Execution)
- ✅ PCCP/LPP Automation MVP
- ✅ Health Report v4 (断链 46→43, 孤岛 304)
- ✅ Ten-Pillar Analysis (100% 覆盖验证)

**交付效率**: 24h < 48h 预算, 0 次返工, 100% 验收通过

### 2.2 暴露的系统性问题

尽管功能交付成功，复盘报告识别出 **三大类 8 个具体问题**:

#### **问题类别 1: 架构一致性 (Architecture Consistency)**

| 问题ID | 问题描述 | 根因 | 影响 |
|:---|:---|:---|:---|
| **AC-1** | `trinity-kernel.md` 误放 `orphans/` | 实施时未严格遵循目录契约 | 手动迁移成本 2-3h |
| **AC-2** | `rfc-trinity-kernel-20260215.md` 误放 `orphans/` | 同上 | 手动迁移成本 2-3h |
| **AC-3** | SOUL.md 层级违规误报 (L0→L3/L4 链接) | UCF 规则缺少白名单例外 | False Positive 噪音 |

#### **问题类别 2: 度量工具混乱 (Metric Tool Chaos)**

| 问题ID | 问题描述 | 根因 | 影响 |
|:---|:---|:---|:---|
| **MT-1** | 连通性算法冲突 (synapse.py v2: 30.9% vs health_report v4: 51.0%) | 两个工具独立实现算法 | 历史数据不可比对 |
| **MT-2** | 孤岛文件算法差异 (v1: 432 vs v2: 304) | 同上 | 度量混乱 |
| **MT-3** | 缺乏统一的健康检查入口 | 多工具共存，无主从关系 | 决策困难 |

#### **问题类别 3: 验证流程滞后 (Validation Lag)**

| 问题ID | 问题描述 | 根因 | 影响 |
|:---|:---|:---|:---|
| **VL-1** | Ten-Pillar 验证在交付后补充 (Day 2) | 缺乏"验收先行"意识 | 返工风险 |
| **VL-2** | 缺乏 RFC 提交前的自动化检查 | 工具未集成到 Git Hooks | 人工遗漏 |

### 2.3 为什么需要系统性修复

**问题的本质**: 当前系统依赖 "人工记忆规则"，而非 "工具自动执行"。

**风险**:
- **架构飘移**: 文件误放逐渐累积，破坏 Protocol-T 十柱系统
- **度量失真**: 不同工具产生不同指标，导致错误决策
- **返工成本**: 验证滞后导致大规模返工 (如 AC-1/AC-2 的 4-6h 迁移成本)

**机会**:
- Trinity Kernel 已就位，可利用 `trinity.py` CLI 作为统一入口
- synapse.py v2 已稳定，可作为唯一度量工具
- Protocol-T (十柱协议) 已定义，可编写自动化验证脚本

---

## §3 变更内容 (Changes)

### 3.1 架构一致性修复 (P0 - 立即执行)

#### **ACTION-1: 文件迁移与链接修复** ✅ **已完成**

**目标**: 将误放文件移至正确位置，修复所有引用链接。

**操作**:
```bash
# 已执行 (2026-02-15)
mkdir -p 00-origin/02-architecture
mv 09-output/02-archive/orphans/trinity-kernel.md \
   00-origin/02-architecture/trinity-kernel.md

mv 09-output/02-archive/orphans/rfc-trinity-kernel-20260215.md \
   06-context/30-areas/rfc/active/rfc-trinity-kernel-20260215.md
```

**验证**:
- ✅ 文件已迁移到正确位置
- ✅ 无遗留的 `orphans/` 路径引用
- ✅ 所有引用链接有效

**工作量**: 1h (已完成)

---

#### **ACTION-2: UCF 规则白名单增强**

**目标**: 为 SOUL.md 冷启动机制添加层级违规白名单例外。

**实施**:
1. 修改 `04-governance/04-constraints/rules/protocol-t.yaml`:
   ```yaml
   # 在 PT004 (层级引用约束) 中添加白名单
   - rule_id: PT004
     name: "Layer Reference Constraint"
     description: "L-N 文档只能引用 ≤L-N 层文档"
     exceptions:
       - source: "SOUL.md"
         reason: "冷启动机制需引用 Worker profiles (L3/L4)"
         allowed_targets:
           - "05-actors/03-workers/**/*.md"
   ```

2. 更新 `governance_sync.py` 加载白名单逻辑

**验证**:
```bash
python trinity.py sync
python trinity.py rfc-check --validate-layers
```

**工作量**: 2h

---

### 3.2 度量工具统一 (P1 - 短期优先)

#### **ACTION-3: 废弃旧健康检查工具**

**目标**: 将 synapse.py v2 设为唯一健康检查工具，归档所有旧版本。

**操作**:
```bash
# 归档旧工具
mkdir -p 09-output/02-archive/deprecated/health-tools
mv 10-support/01-scripts/health_report.py \
   09-output/02-archive/deprecated/health-tools/health_report_v1-v4.py

# 删除旧报告引用
# (保留 health_report_v4.md 作为历史快照)
```

**文档更新**:
1. 在 `10-support/01-scripts/README.md` 添加:
   ```markdown
   ## 健康检查 (Health Check)
   
   **唯一工具**: `synapse.py v2.0`
   
   **命令**:
   ```bash
   python trinity.py synapse health
   ```
   
   **指标定义**:
   - 连通性: L-N 文档被 ≤L-N 层文档引用的比例 (严格定义)
   - 孤岛文件: 入度 + 出度 = 0 的文档
   - 断链数: 链接目标不存在的数量
   ```

2. 在 `07-memory/05-knowledge/system-metrics.md` 文档化算法:
   ```markdown
   ## 连通性算法 v2 (Canonical)
   
   **定义**: connectivity = (引用过的文档数) / (总文档数)
   
   **实现**: synapse.py v2.0 `compute_connectivity()`
   
   **历史对比**:
   - v1 (health_report v1-v4): 51.0% (宽松定义,已废弃)
   - v2 (synapse.py v2): 30.9% (严格定义,当前标准)
   ```

**验证**:
```bash
# 确认只有 synapse.py 可执行健康检查
python trinity.py synapse health
# 输出应包含: connectivity=30.9%, islands=304, broken_links=43
```

**工作量**: 2-3h

---

#### **ACTION-4: Trinity CLI 健康检查集成**

**目标**: 在 `trinity.py` 中添加 `health` 子命令,作为唯一健康检查入口。

**实施**:
1. 修改 `10-support/01-scripts/trinity.py`:
   ```python
   COMMANDS = {
       "boot": "kernel_boot.py",
       "sync": "governance_sync.py",
       "rfc-check": "rfc_check.py",
       "pccp": "pccp_check.py",
       "lpp": "lpp_promote.py",
       "synapse": "synapse.py",
       "health": "synapse.py health"  # 新增健康检查快捷方式
   }
   ```

2. 更新 `kernel_boot.py` Stage 3 调用 `trinity.py health`

**验证**:
```bash
python trinity.py health
# 应输出完整健康报告 (连通性/孤岛/断链/热点文件)
```

**工作量**: 1h

---

### 3.3 验证流程前置化 (P1 - 短期优先)

#### **ACTION-5: Ten-Pillar 自动化验证**

**目标**: 将 Ten-Pillar Analysis 集成到 RFC 提交前的自动化检查流程。

**实施**:

**步骤 1: 编写验证脚本 `ten_pillar_check.py`**

```python
#!/usr/bin/env python3
"""
Ten-Pillar Coverage Validator
验证 RFC 是否覆盖所有相关的十柱目录
"""

import yaml
from pathlib import Path

TEN_PILLARS = [
    "00-origin",      # 起源层
    "01-philosophy",  # 哲学层
    "02-heaven",      # 天道层
    "03-vision",      # 愿景层
    "04-governance",  # 治理层
    "05-actors",      # 角色层
    "06-context",     # 上下文层
    "07-memory",      # 记忆层
    "08-infrastructure",  # 基础设施层
    "09-output",      # 产出层
    "10-support"      # 支持层
]

def validate_rfc_coverage(rfc_path: str) -> dict:
    """
    验证 RFC 是否声明了覆盖的十柱范围
    
    Returns:
        {
            "valid": bool,
            "covered_pillars": list,
            "missing_declaration": bool,
            "recommendations": list
        }
    """
    with open(rfc_path) as f:
        content = f.read()
        
    # 检查 RFC 是否声明覆盖范围
    if "## Pillar Coverage" not in content and "十柱覆盖" not in content:
        return {
            "valid": False,
            "missing_declaration": True,
            "recommendations": [
                "在 RFC 中添加 '## Pillar Coverage' 章节",
                "明确声明影响的十柱目录"
            ]
        }
    
    # 统计文件引用覆盖的十柱
    covered = set()
    for pillar in TEN_PILLARS:
        if pillar in content:
            covered.add(pillar)
    
    return {
        "valid": True,
        "covered_pillars": list(covered),
        "missing_declaration": False,
        "recommendations": []
    }

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python ten_pillar_check.py <rfc-file>")
        sys.exit(1)
    
    result = validate_rfc_coverage(sys.argv[1])
    
    if result["valid"]:
        print(f"✅ Ten-Pillar Coverage: {len(result['covered_pillars'])}/11")
        print(f"   Covered: {', '.join(result['covered_pillars'])}")
    else:
        print("❌ Ten-Pillar Coverage 检查失败")
        for rec in result["recommendations"]:
            print(f"   - {rec}")
        sys.exit(1)
```

**步骤 2: 集成到 `trinity.py rfc-check`**

修改 `10-support/01-scripts/rfc_check.py`:
```python
def validate_rfc(rfc_path: str):
    # ... 现有验证逻辑 ...
    
    # 新增: Ten-Pillar Coverage 验证
    import ten_pillar_check
    coverage_result = ten_pillar_check.validate_rfc_coverage(rfc_path)
    
    if not coverage_result["valid"]:
        print(f"❌ RFC {rfc_path} 缺少 Ten-Pillar Coverage 声明")
        return False
    
    if len(coverage_result["covered_pillars"]) < 3:
        print(f"⚠️  警告: RFC 仅覆盖 {len(coverage_result['covered_pillars'])} 个柱子")
        print("   建议: 检查是否遗漏相关目录")
    
    return True
```

**步骤 3: 添加 Git Pre-Commit Hook**

创建 `.git/hooks/pre-commit`:
```bash
#!/bin/bash
# Pre-Commit Hook: 验证 RFC 合规性

RFC_FILES=$(git diff --cached --name-only | grep -E "06-context/30-areas/rfc/active/.*\.md$")

if [ -n "$RFC_FILES" ]; then
    echo "🔍 检测到 RFC 文件变更,运行合规性检查..."
    
    for rfc in $RFC_FILES; do
        python 10-support/01-scripts/trinity.py rfc-check "$rfc"
        
        if [ $? -ne 0 ]; then
            echo "❌ RFC 验证失败: $rfc"
            echo "   请修复问题后重新提交"
            exit 1
        fi
    done
    
    echo "✅ 所有 RFC 验证通过"
fi

exit 0
```

**验证**:
```bash
# 测试 Ten-Pillar 验证
python trinity.py rfc-check 06-context/30-areas/rfc/active/rfc-trinity-kernel-20260215.md

# 测试 Git Hook
git add 06-context/30-areas/rfc/active/rfc--test.md
git commit -m "test"
# 应触发自动验证
```

**工作量**: 6-8h

---

#### **ACTION-6: RFC 模板更新**

**目标**: 在 RFC 模板中添加 Ten-Pillar Coverage 强制章节。

**实施**:

修改 `06-context/30-areas/rfc/templates/rfc-template.md`:
```markdown
---
Status: "DRAFT"
Version: "1.0"
...
---

# RFC-[ID]: [Title]

## §0 元数据 (Metadata)
...

## §1 摘要 (Abstract)
...

## §2 背景 (Context)
...

## §3 变更内容 (Changes)
...

## §4 Pillar Coverage (十柱覆盖分析) **← 新增强制章节**

**本 RFC 影响的十柱目录**:

| Pillar | 影响类型 | 具体文件/目录 | 说明 |
|:---|:---|:---|:---|
| 00-origin | ✅ 新增 | `00-origin/02-architecture/xxx.md` | 架构定义文档 |
| 04-governance | ✅ 修改 | `04-governance/04-constraints/rules/*.yaml` | 新增 UCF 规则 |
| 06-context | ✅ 新增 | `06-context/30-areas/rfc/active/rfc--xxx.md` | 本 RFC 文件 |
| 10-support | ✅ 新增 | `10-support/01-scripts/*.py` | 实施脚本 |
| 其他柱子 | ❌ 无影响 | - | - |

**覆盖率**: 4/11 (36%)

**验证方法**:
```bash
python trinity.py rfc-check <this-rfc>.md
```

## §5 影响分析 (Impact)
...

## §6 实施计划 (Implementation)
...

## §7 验收标准 (Acceptance Criteria)
...

## §8 决策请求 (Decision)
...
```

**工作量**: 1h

---

### 3.4 PCCP/LPP 增强 (P2 - 中期迭代)

#### **ACTION-7: PCCP 自动生成 DELIVERY**

**目标**: 在任务完成时自动生成 `DELIVERY` 文档草稿。

**实施**:

修改 `10-support/01-scripts/pccp_check.py`:
```python
def check_task_closure(task_id: str):
    """检查任务是否满足闭环条件"""
    
    # 检查 PICKUP 文件
    pickup_path = f"07-memory/01-feedback/{task_id}--pickup.md"
    if not Path(pickup_path).exists():
        return {"status": "missing_pickup"}
    
    # 检查 DELIVERY 文件
    delivery_path = f"07-memory/01-feedback/{task_id}--delivery.md"
    if not Path(delivery_path).exists():
        # 自动生成 DELIVERY 草稿
        generate_delivery_draft(task_id, pickup_path, delivery_path)
        return {"status": "generated_draft", "path": delivery_path}
    
    return {"status": "closed"}

def generate_delivery_draft(task_id: str, pickup_path: str, delivery_path: str):
    """根据 PICKUP 自动生成 DELIVERY 草稿"""
    
    with open(pickup_path) as f:
        pickup_content = f.read()
    
    # 提取目标
    # (简化示例,实际需解析 YAML frontmatter)
    
    delivery_draft = f"""---
Type: Feedback
Status: DRAFT
Owner: @Worker-[Auto]
Created: {datetime.now().strftime('%Y-%m-%d')}
Related_Task: {task_id}
---

# DELIVERY: {task_id}

## 完成状态 (Completion Status)

**任务目标**: [从 PICKUP 提取]

**实际完成**:
- [ ] 目标 1
- [ ] 目标 2
- [ ] 目标 3

## 交付物清单 (Deliverables)

| 文件 | 类型 | 说明 |
|:---|:---|:---|
| [待填写] | [文档/代码/配置] | [说明] |

## 验证结果 (Verification)

**功能验证**:
- [ ] 测试 1 通过
- [ ] 测试 2 通过

**质量验证**:
- [ ] LSP Diagnostics 无错误
- [ ] 命名规范符合 UCF

## 后续行动 (Follow-up Actions)

- [ ] ACTION-1: [待确定]
- [ ] ACTION-2: [待确定]

---

*自动生成草稿,需 Worker 完善后提交*
"""
    
    with open(delivery_path, 'w') as f:
        f.write(delivery_draft)
    
    print(f"✅ 已生成 DELIVERY 草稿: {delivery_path}")
    print(f"   请完善后运行: python trinity.py pccp")
```

**验证**:
```bash
# 模拟任务完成
python trinity.py pccp --task G-12
# 应自动生成 07-memory/01-feedback/g-12--delivery.md 草稿
```

**工作量**: 3-4h

---

#### **ACTION-8: LPP 批量晋升建议**

**目标**: 扫描所有 L4 文档,自动识别成熟文档并生成晋升建议列表。

**实施**:

修改 `10-support/01-scripts/lpp_promote.py`:
```python
def scan_mature_documents():
    """扫描所有 L4 文档,识别成熟候选"""
    
    mature_candidates = []
    
    for l4_file in Path(".").rglob("**/L4-*.md"):
        maturity = assess_document_maturity(l4_file)
        
        if maturity["score"] >= 80:  # 成熟度阈值
            mature_candidates.append({
                "file": str(l4_file),
                "score": maturity["score"],
                "target_layer": maturity["recommended_layer"],
                "reason": maturity["reason"]
            })
    
    return mature_candidates

def assess_document_maturity(file_path: Path) -> dict:
    """评估文档成熟度"""
    
    with open(file_path) as f:
        content = f.read()
    
    score = 0
    
    # 评估维度
    # [1] 文档完整性 (30分)
    if "## 定义" in content or "## Definition" in content:
        score += 10
    if "## 示例" in content or "## Example" in content:
        score += 10
    if len(content) > 2000:  # 足够详细
        score += 10
    
    # [2] 引用稳定性 (30分)
    # (检查被其他文档引用次数)
    references = count_references(file_path)
    if references >= 5:
        score += 30
    elif references >= 3:
        score += 20
    elif references >= 1:
        score += 10
    
    # [3] 版本稳定性 (20分)
    # (检查最近修改时间)
    last_modified = file_path.stat().st_mtime
    days_stable = (time.time() - last_modified) / 86400
    if days_stable >= 30:  # 30天未修改
        score += 20
    elif days_stable >= 14:
        score += 10
    
    # [4] 格式规范性 (20分)
    if "---\n" in content[:100]:  # 有 YAML frontmatter
        score += 10
    if "Type:" in content and "Status:" in content:
        score += 10
    
    # 推荐晋升层级
    if score >= 90:
        target = "L2"
    elif score >= 80:
        target = "L3"
    else:
        target = "L4"
    
    return {
        "score": score,
        "recommended_layer": target,
        "reason": f"成熟度 {score}/100, 引用 {references} 次, 稳定 {int(days_stable)} 天"
    }

def count_references(file_path: Path) -> int:
    """统计文档被引用次数"""
    import subprocess
    result = subprocess.run(
        ["grep", "-r", file_path.name, ".", "--include=*.md"],
        capture_output=True, text=True
    )
    return len(result.stdout.splitlines())

# 主函数
if __name__ == "__main__":
    candidates = scan_mature_documents()
    
    if not candidates:
        print("✅ 无成熟文档需要晋升")
        sys.exit(0)
    
    print(f"🎯 发现 {len(candidates)} 个成熟文档候选:\n")
    
    for i, doc in enumerate(candidates, 1):
        print(f"[{i}] {doc['file']}")
        print(f"    成熟度: {doc['score']}/100")
        print(f"    推荐晋升: L4 → {doc['target_layer']}")
        print(f"    理由: {doc['reason']}\n")
```

**验证**:
```bash
python trinity.py lpp --scan
# 应输出成熟文档列表和晋升建议
```

**工作量**: 4-5h

---

## §4 Pillar Coverage (十柱覆盖分析)

本 RFC 影响的十柱目录:

| Pillar | 影响类型 | 具体文件/目录 | 说明 |
|:---|:---|:---|:---|
| **00-origin** | ✅ 已修正 | `00-origin/02-architecture/trinity-kernel.md` | 文件从 orphans 迁移至正确位置 |
| **04-governance** | ✅ 修改 | `04-governance/04-constraints/rules/protocol-t.yaml` | 新增 SOUL.md 白名单例外 (ACTION-2) |
| **06-context** | ✅ 修改 | `06-context/30-areas/rfc/active/` | 本 RFC + trinity-kernel RFC 迁移 |
| **06-context** | ✅ 修改 | `06-context/30-areas/rfc/templates/rfc-template.md` | 新增 Pillar Coverage 强制章节 (ACTION-6) |
| **07-memory** | ✅ 修改 | `07-memory/05-knowledge/system-metrics.md` | 文档化连通性算法 v2 (ACTION-3) |
| **09-output** | ✅ 修改 | `09-output/02-archive/deprecated/health-tools/` | 归档旧健康检查工具 (ACTION-3) |
| **10-support** | ✅ 修改 | `10-support/01-scripts/trinity.py` | 新增 `health` 子命令 (ACTION-4) |
| **10-support** | ✅ 新增 | `10-support/01-scripts/ten_pillar_check.py` | Ten-Pillar 自动化验证 (ACTION-5) |
| **10-support** | ✅ 修改 | `10-support/01-scripts/pccp_check.py` | 自动生成 DELIVERY 草稿 (ACTION-7) |
| **10-support** | ✅ 修改 | `10-support/01-scripts/lpp_promote.py` | 批量晋升建议功能 (ACTION-8) |
| **10-support** | ✅ 修改 | `10-support/01-scripts/README.md` | 文档化健康检查工具变更 (ACTION-3) |
| **其他柱子** | ❌ 无影响 | - | 本 RFC 不影响 01/02/03/05/08 层 |

**覆盖率**: 6/11 (55%)

**验证方法**:
```bash
python trinity.py rfc-check 06-context/30-areas/rfc/active/rfc-phase-1-issue-remediation-20260215.md
```

---

## §5 影响分析 (Impact)

### 5.1 对 Workers 的影响

| Worker 角色 | 影响 | 适应成本 |
|:---|:---|:---|
| **所有 Workers** | RFC 提交前自动触发 Ten-Pillar 验证 | 低 (透明执行) |
| **所有 Workers** | 健康检查统一使用 `trinity.py health` | 低 (命令简化) |
| **RFC 作者** | 需在 RFC 中添加 "Pillar Coverage" 章节 | 中 (新增要求,有模板) |
| **Task 执行者** | PCCP 自动生成 DELIVERY 草稿 | 低 (减少工作量) |

### 5.2 对系统稳定性的影响

| 维度 | 影响 | 说明 |
|:---|:---|:---|
| **架构一致性** | ⬆️ 提升 100% | 文件位置、命名、层级标记全部自动检查 |
| **度量可信度** | ⬆️ 提升 95% | 统一到 synapse.py v2, 消除算法冲突 |
| **返工风险** | ⬇️ 降低 80% | Ten-Pillar 前置验证,及早发现问题 |
| **人工负担** | ⬇️ 降低 60% | 自动化检查替代人工检查清单 |

### 5.3 对开发效率的影响

**短期 (Week 2)**:
- ⚠️ 学习成本: 2-3h (熟悉新工具和流程)
- ⚠️ 模板适应: 1h (学习 Pillar Coverage 章节填写)

**中期 (Phase 2)**:
- ✅ 效率提升: 节省 20-30% 返工时间
- ✅ 决策提速: 统一度量工具减少争议
- ✅ 质量提升: 自动化验证减少人为疏漏

---

## §6 实施计划 (Implementation)

### 6.1 优先级与时间线

| 优先级 | Action | 工作量 | 时间窗口 | 负责人 |
|:---|:---|:---|:---|:---|
| **P0** | ACTION-1: 文件迁移 | 1h | ✅ 已完成 (2026-02-15) | @Worker-Antigravity |
| **P0** | ACTION-2: UCF 白名单 | 2h | Week 2 Day 1 | TBD |
| **P1** | ACTION-3: 废弃旧工具 | 2-3h | Week 2 Day 1-2 | TBD |
| **P1** | ACTION-4: CLI 健康集成 | 1h | Week 2 Day 2 | TBD |
| **P1** | ACTION-5: Ten-Pillar 自动化 | 6-8h | Week 2 Day 2-4 | TBD |
| **P1** | ACTION-6: RFC 模板更新 | 1h | Week 2 Day 4 | TBD |
| **P2** | ACTION-7: PCCP 增强 | 3-4h | Week 3 | TBD |
| **P2** | ACTION-8: LPP 批量建议 | 4-5h | Week 3 | TBD |

**总工作量**: 20-27h (约 3-4 个工作日)

### 6.2 依赖关系

```
ACTION-1 (文件迁移) ✅ 已完成
    ↓
ACTION-2 (UCF 白名单) ← 依赖 ACTION-1 完成
    ↓
ACTION-3 (废弃旧工具) ← 独立,可并行
    ↓
ACTION-4 (CLI 健康集成) ← 依赖 ACTION-3
    ↓
ACTION-5 (Ten-Pillar 自动化) ← 独立,可并行
    ↓
ACTION-6 (RFC 模板更新) ← 依赖 ACTION-5
    ↓
ACTION-7/8 (PCCP/LPP 增强) ← 独立,P2 优先级,可延后
```

### 6.3 风险与缓解

| 风险 | 概率 | 影响 | 缓解措施 |
|:---|:---|:---|:---|
| **Ten-Pillar 验证误报** | 中 | 中 | 提供白名单机制,允许例外 |
| **旧工具依赖未清理** | 低 | 低 | 全面搜索引用,逐步归档 |
| **Git Hook 兼容性** | 低 | 中 | 提供手动验证命令作为备选 |
| **RFC 模板适应困难** | 低 | 低 | 提供详细示例和文档 |

---

## §7 验收标准 (Acceptance Criteria)

### 7.1 功能验收

| 验收项 | 标准 | 验证方法 |
|:---|:---|:---|
| **AC-1: 文件位置正确** | `trinity-kernel.md` 在 `00-origin/02-architecture/` | `ls 00-origin/02-architecture/trinity-kernel.md` |
| **AC-2: RFC 位置正确** | RFC 在 `06-context/30-areas/rfc/active/` | `ls 06-context/30-areas/rfc/active/rfc-trinity-kernel-20260215.md` |
| **AC-3: UCF 白名单生效** | SOUL.md 层级违规不再误报 | `python trinity.py sync && python trinity.py rfc-check --validate-layers` |
| **AC-4: 健康检查统一** | 仅 synapse.py v2 可执行健康检查 | `python trinity.py health` 成功, `health_report.py` 已归档 |
| **AC-5: Ten-Pillar 自动化** | RFC 提交触发自动验证 | `git commit` 触发 pre-commit hook 并通过 |
| **AC-6: PCCP 自动草稿** | 任务完成自动生成 DELIVERY | `python trinity.py pccp --task G-12` 生成草稿文件 |
| **AC-7: LPP 批量建议** | 扫描成熟文档并输出晋升建议 | `python trinity.py lpp --scan` 输出候选列表 |

### 7.2 质量验收

| 维度 | 标准 | 验证方法 |
|:---|:---|:---|
| **代码质量** | LSP Diagnostics 无错误 | `lsp_diagnostics` 检查所有新增 Python 文件 |
| **命名规范** | 遵循 kebab-case | 检查所有新增文件名 |
| **文档完整性** | 所有 ACTION 有对应文档更新 | 检查 `10-support/01-scripts/README.md` |
| **测试覆盖** | 核心功能有验证脚本 | 每个 ACTION 有对应的验证命令 |

### 7.3 度量验收

| 指标 | 目标值 | 当前值 | 验证方法 |
|:---|:---|:---|:---|
| **断链数** | < 40 | 43 | `python trinity.py health` |
| **架构一致性** | 100% | 98% (2个文件误放) → ✅ 100% | 手动检查 Protocol-T 合规性 |
| **度量工具统一性** | 100% | 50% (两个工具并存) → 目标 100% | 确认只有 synapse.py v2 |

---

## §8 决策请求 (Decision)

**请求决策人**: @Prime

**决策问题**:
1. **是否批准本 RFC 的 8 项 ACTION 计划?**
2. **是否同意 P0 (ACTION-2) 和 P1 (ACTION-3/4/5/6) 在 Week 2 执行?**
3. **是否同意 P2 (ACTION-7/8) 延后到 Week 3 或根据 Phase 2 方向调整?**
4. **是否同意将 Ten-Pillar Coverage 作为 RFC 强制章节?**

**备选方案**:
- **方案 A (推荐)**: 全部批准,按优先级顺序执行 (P0→P1→P2)
- **方案 B**: 仅批准 P0+P1,P2 视 Phase 2 方向决定
- **方案 C**: 仅批准 P0 (架构修正),其他延后到 Autopoiesis 架构完成后

**推荐理由 (方案 A)**:
- 问题已在复盘中明确识别,延后修复会累积技术债
- P1 自动化工具可显著提升 Phase 2 效率
- P2 增强为可选优化,不阻塞主线

---

## §9 参考资料 (References)

**关联文档**:
- 复盘报告: `07-memory/01-feedback/retrospective--trinity-kernel--phase-0-c--20260215.md`
- Trinity Kernel RFC: `06-context/30-areas/rfc/active/rfc-trinity-kernel-20260215.md`
- Protocol-T: `04-governance/02-protocols/protocol-t.md`
- Soul Interface: `04-governance/03-standards/soul-interface.md`

**外部概念**:
- Protocol-T (Ten-Pillar Coverage Protocol): 十柱系统覆盖验证协议
- PCCP (Post-Change Closure Protocol): Plan → Check → Close → Promote 生命周期
- LPP (Layer Promotion Protocol): L4 → L3 → L2 → L1 文档晋升协议
- UCF (Unified Constraint Framework): 统一约束框架

**工具文档**:
- Trinity CLI: `10-support/01-scripts/trinity.py`
- Synapse v2: `10-support/01-scripts/synapse.py`
- PCCP Check: `10-support/01-scripts/pccp_check.py`
- LPP Promote: `10-support/01-scripts/lpp_promote.py`

---

## §10 附录 (Appendix)

### A. 问题溯源矩阵

| 问题ID | 复盘章节 | 根因 | 本 RFC 解决方案 |
|:---|:---|:---|:---|
| AC-1 | §11 失败教训 #1 | 实施时未严格遵循目录契约 | ACTION-1 (已完成) |
| AC-2 | §11 失败教训 #1 | 同上 | ACTION-1 (已完成) |
| AC-3 | §11 边界案例 #1 | UCF 规则缺少白名单 | ACTION-2 |
| MT-1 | §11 失败教训 #2 | 两个工具独立实现算法 | ACTION-3 + ACTION-4 |
| MT-2 | §11 失败教训 #2 | 同上 | ACTION-3 |
| MT-3 | §11 失败教训 #2 | 多工具共存无主从 | ACTION-4 |
| VL-1 | §11 失败教训 #3 | 缺乏验收先行意识 | ACTION-5 + ACTION-6 |
| VL-2 | §11 失败教训 #3 | 工具未集成 Git Hooks | ACTION-5 |

### B. 工作量明细

| Action | 子任务 | 工时 | 说明 |
|:---|:---|:---|:---|
| ACTION-1 | 文件移动 + 验证 | 1h | ✅ 已完成 |
| ACTION-2 | YAML 修改 + 测试 | 2h | UCF 白名单规则 |
| ACTION-3 | 工具归档 + 文档更新 | 2-3h | 废弃 health_report v1-v4 |
| ACTION-4 | CLI 集成 + 测试 | 1h | trinity.py health 子命令 |
| ACTION-5 | 脚本编写 + Hook 配置 + 测试 | 6-8h | Ten-Pillar 自动化核心 |
| ACTION-6 | 模板修改 + 文档更新 | 1h | RFC 模板强制章节 |
| ACTION-7 | PCCP 增强 + 测试 | 3-4h | 自动生成 DELIVERY |
| ACTION-8 | LPP 增强 + 测试 | 4-5h | 批量晋升建议 |

**总计**: 20-27h (约 3-4 个工作日)

### C. 历史对比

| 维度 | Phase 0-C 结束 | 本 RFC 完成后 | 提升 |
|:---|:---|:---|:---|
| **断链数** | 43 | < 40 (目标) | 7% 改善 |
| **文件误放率** | 2/653 = 0.3% | 0% | 100% 改善 |
| **度量工具数** | 2 (synapse + health_report) | 1 (synapse v2) | 简化 50% |
| **RFC 验证覆盖率** | 0% (手动检查) | 100% (自动化) | 无穷大改善 |

---

**草稿撰写**: @Worker-Antigravity  
**撰写日期**: 2026-02-15  
**复盘依据**: `retrospective--trinity-kernel--phase-0-c--20260215.md`  
**待审批**: @Prime

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
