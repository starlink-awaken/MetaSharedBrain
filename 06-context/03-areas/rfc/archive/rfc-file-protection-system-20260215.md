---
Type: RFC
ID: RFC-FILE
Status: CANCELLED
Version: '1.0'
Owner: '@Worker-Generic'
Pack: CORE-PRIMITIVES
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

# RFC: SharedBrain 文件保护系统 (FileGuard)

## 提案信息

| 字段       | 值                                      |
| :--------- | :-------------------------------------- |
| **RFC ID** | `rfc--file-protection-system--20260215` |
| **提案人** | @Worker-Generic                         |
| **类型**   | Protocol (协议)                         |
| **阶段**   | REVIEW                                  |
| **层级**   | L2 (治理层)                             |

---

## 摘要

> 为 SharedBrain 设计并实现分层文件保护机制，防止核心文件被误删，通过自动化检查和审计日志实现可追溯的文件治理。

## 背景

### 问题陈述

在历史治理过程中，发现以下问题：

1. 核心文件被误删，缺乏保护机制
2. 现有 `meta-rules.yaml` 定义了 L0 不可修改，但缺乏自动化执行
3. 删除操作无审计记录，事后无法追溯
4. Worker 权限约束存在但未被强制执行

### 目标

1. 建立分层文件保护机制（L0 > L1 > L2 > L3+）
2. 实现自动化删除前检查
3. 完整审计日志，满足 GL-6 (可溯可审) 公理
4. 与现有 Worker 治理体系无缝集成

---

## 详细设计

### 1. 分层保护策略

#### 1.1 保护层级定义

基于 **L-2 ~ L4 十柱架构**，按以下保护级别：

| 层级         | 目录范围                                                          | 保护级别    | 删除条件             | 审计 |
| :----------- | :---------------------------------------------------------------- | :---------- | :------------------- | :--- |
| **绝对核心** | `00-origin/`, `01-philosophy/`, `02-heaven/`, `03-vision/`        | 🔴 ABSOLUTE | 仅 INT-0 授权        | 全量 |
| **L1 治理**  | `04-governance/01-constitution/`, `04-governance/04-constraints/` | 🟠 STRICT   | INT-1+ 授权          | 全量 |
| **L2 标准**  | `04-governance/03-standards/`, `04-governance/02-protocols/`      | 🟡 MODERATE | Worker 确认 + 回收站 | 记录 |
| **L3 执行**  | `05-actors/`, `06-context/`                                       | 🟢 LIGHT    | 回收站               | 可选 |
| **L4 运营**  | `07-memory/`, `08-infrastructure/`, `09-output/`, `10-support/`   | ⚪ BASIC    | 回收站               | 可选 |

#### 1.2 核心文件清单 (ABSOLUTE CRITICAL)

```
ABSOLUTE (绝对核心 - L-2~L1):
- 00-origin/            # 起源层 - 元起点
- 01-philosophy/         # 哲学层 - 12维度框架
- 02-heaven/            # 天道层 - 三观/元规则/伦理
- 03-vision/            # 愿景层 - 使命/战略

L1 CRITICAL:
- 04-governance/01-constitution/charter.md (宪章)
- 04-governance/02-protocols/c-hive.md (通信协议)
- 04-governance/04-constraints/rules/meta-rules.md (元规则)

L2 CRITICAL:
- 05-actors/03-workers/@worker-*.md (所有 Worker PROFILE)
- 05-actors/04-tasks/global-todo.md (全局任务)
```

#### 1.3 回收站机制

所有删除操作默认进入**软删除模式**：

```
删除流程:
原始位置 → [file_guard 检查] → 回收站 → [保留 30 天] → 定期清理

回收站位置: 08-infrastructure/01-hive/trash/
```

> **注意**: 回收站独立于备份系统 (09-output/02-archive/)，便于清理和管理

| 保护级别 | 回收站行为                     |
| :------- | :----------------------------- |
| ABSOLUTE | ❌ 直接拦截，不进回收站        |
| STRICT   | ❌ 直接拦截，不进回收站        |
| MODERATE | ✅ 进回收站，30 天后可彻底删除 |
| LIGHT    | ✅ 进回收站，30 天后可彻底删除 |
| BASIC    | ✅ 进回收站，30 天后可彻底删除 |

**回收站位置**: `08-infrastructure/01-hive/trash/`

**恢复机制**:

```bash
# 从回收站恢复
python file_guard.py --restore <filepath>

# 查看回收站内容
python file_guard.py --trash-list

# 彻底删除 (绕过回收站)
python file_guard.py --purge <filepath>
```

---

### 2. 技术实现

#### 2.1 核心脚本: file_guard.py

位置: `10-support/01-scripts/file_guard.py`

```python
"""
FileGuard - SharedBrain 文件保护机制

保护级别:
- ABSOLUTE (L-2~L1): 绝对保护，需要 INT-0 授权，直接拦截
- STRICT (L2): 严格保护，需要 INT-1+ 授权，直接拦截
- MODERATE (L3): 中等保护，需要确认，进回收站
- LIGHT (L4): 轻度保护，进回收站
- BASIC (L4+): 基础保护，进回收站
"""
```

功能:

- `check_deletion(filepath)` - 检查删除操作
- `--verify` - 验证保护机制配置
- `--audit-report` - 生成审计报告
- `--restore <path>` - 从回收站恢复
- `--trash-list` - 查看回收站
- `--purge <path>` - 彻底删除
- `--empty-trash` - 清空回收站

#### 2.2 保护规则配置

位置: `04-governance/04-constraints/rules/file-protection.yaml`

```yaml
# SharedBrain 文件保护规则
# 基于十柱层级设计

version: "1.0"
created: "2026-02-15"

# 回收站配置
trash:
  path: "08-infrastructure/01-hive/trash"
  retention_days: 30
  auto_cleanup: true
  schedule: "0 2 * * *" # 每天凌晨2点

levels:
  ABSOLUTE:
    name: "绝对核心"
    pattern: "^00-origin/.*|^01-philosophy/.*|^02-heaven/.*|^03-vision/.*"
    level: "ABSOLUTE"
    require_authorization: ["INT-0"]
    trash_enabled: false # 直接拦截，不进回收站
    audit: true

  L1_CONSTITUTION:
    name: "宪法层"
    pattern: "^04-governance/01-constitution/.*"
    level: "STRICT"
    require_authorization: ["INT-0", "INT-1"]
    trash_enabled: false # 直接拦截，不进回收站
    audit: true

  L1_CONSTRAINTS:
    name: "约束层"
    pattern: "^04-governance/04-constraints/.*"
    level: "STRICT"
    require_authorization: ["INT-0", "INT-1"]
    trash_enabled: false
    audit: true

  L2:
    name: "标准协议层"
    pattern: "^04-governance/(02-standards|03-protocols)/.*"
    level: "MODERATE"
    require_confirmation: true
    trash_enabled: true
    audit: true

  L3:
    name: "执行层"
    pattern: "^05-actors/.*|^06-context/.*"
    level: "LIGHT"
    require_confirmation: false
    trash_enabled: true
    audit: true

  L4:
    name: "运营层"
    pattern: "^07-memory/.*|^08-infrastructure/.*|^09-output/.*|^10-support/.*"
    level: "BASIC"
    require_confirmation: false
    trash_enabled: true
    audit: false
```

---

### 3. 审计日志与回收站

#### 3.1 审计日志格式 (JSONL)

位置: `08-infrastructure/01-hive/audit/file-guard/`

```
file-guard-2026-02.jsonl
```

记录格式:

```json
{
  "timestamp": "2026-02-15T10:30:00Z",
  "action": "DELETE_TO_TRASH",
  "filepath": "07-memory/05-knowledge/temp-note.md",
  "worker_id": "@Worker-Claude",
  "protection_level": "BASIC",
  "result": "MOVED_TO_TRASH",
  "trash_path": "09-output/02-archive/.trash/temp-note.md.20260215",
  "restore_token": "restore_abc123"
}
```

#### 3.2 回收站结构

```
08-infrastructure/01-hive/trash/
├── files/
│   ├── temp-note.md.20260215
│   └── old-file.txt.20260214
├── manifest.jsonl          # 回收站清单
└── metadata/
    └── cleanup.log         # 清理日志
```

#### 3.3 审计行为

| 操作              | 日志记录 | 回收站  |
| :---------------- | :------- | :------ |
| ABSOLUTE 删除尝试 | 必录     | ❌ 拦截 |
| STRICT 删除尝试   | 必录     | ❌ 拦截 |
| MODERATE 删除     | 必录     | ✅ 移动 |
| LIGHT 删除        | 必录     | ✅ 移动 |
| 从回收站恢复      | 必录     | ✅ 恢复 |
| 彻底删除          | 必录     | ❌ 删除 |

---

### 4. Worker 遵守保障

Worker 遵守通过**四层保障机制**：

#### Layer 1: 技术强制 (必须执行)

```
删除操作 → [file_guard.py 自动检查] → 通过 → 执行删除 → 记录审计
                          ↓
                       拦截 → 返回错误码 → 流程中止
```

**技术强制点**:

- 所有删除相关脚本必须集成 file_guard 检查
- 创建 `pre_delete_hook.sh` 作为 bash hook
- 未通过检查的操作被自动拦截

#### Layer 2: 约束绑定 (必须遵守)

在所有 `@worker-*.md` PROFILE 中强制绑定：

```yaml
# Worker 约束 - 违反将触发违规记录

must_do:
  - 执行删除前必须调用 file_guard.py
  - 遵守保护级别规定的拦截/确认/回收站规则
  - 违规操作将被记录到 Violations Log

cannot_do:
  - 删除 ABSOLUTE 级别文件 (绕过 file_guard) # 00/01/02/03
  - 删除 STRICT 级别文件 (绕过 file_guard) # L1 治理
  - 绕过 file_guard 机制
  - 伪造审计日志
  - 删除审计日志
```

#### Layer 3: 流程检查 (冷启动 + DELIVERY)

```
冷启动检查 (必须全部通过):
├── [必须] 验证 file_guard.py 可执行
├── [必须] 验证保护规则 YAML 可读
├── [必须] 验证审计目录可写
└── [必须] 验证回收站目录存在

DELIVERY 检查 (必须全部通过):
├── [必须] 运行 file_guard.py --verify
├── [必须] 检查审计日志完整性
└── [必须] 无违规记录
```

#### Layer 4: 监控与审计 (定期执行)

| 监控项         | 频率                  | 触发动作     |
| :------------- | :-------------------- | :----------- |
| 审计日志完整性 | 每次 governance_check | 异常告警     |
| 拦截统计       | 每日                  | 异常模式告警 |
| Worker 遵守率  | 每周                  | 报告         |
| 回收站清理     | 每日                  | 自动执行     |

#### 违规处理机制

| 违规类型 | 第一次      | 第二次   | 第三次   |
| :------- | :---------- | :------- | :------- |
| 绕过保护 | 警告 + 记录 | V-1 警告 | V-2 暂停 |
| 伪造日志 | V-1 警告    | V-2 暂停 | 驱逐     |
| 拒绝检查 | V-1 警告    | V-2 暂停 | 驱逐     |

**违规记录位置**: `07-memory/06-learnings/violations/file-guard/`

#### 信任分数关联

```
file_guard 遵守 → +1 信任分/周 (上限)
file_guard 违规 → -2 信任分/次
连续违规 (3次+) → 额外 -5 信任分
```

#### 授权码机制 (INT-0 / INT-1)

```
授权级别:
- INT-0: @Prime 本人，可绕过 ABSOLUTE 保护
- INT-1: @Worker-Keeper + Board 成员，可绕过 STRICT 保护

授权码格式: INT-{level}-{timestamp}-{signature}
例如: INT-0-20260215-a1b2c3d4

授权流程:
1. Worker 请求删除 ABSOLUTE/STRICT 文件
2. 系统返回授权请求给 INT-0/INT-1 权限者
3. 权限者审批后生成授权码
4. Worker 使用授权码执行删除

授权码管理:
- 存储: 08-infrastructure/01-hive/audit/authorizations/
- 有效期: 24 小时
- 使用后即失效
```

#### file_guard.py 核心代码框架

```python
#!/usr/bin/env python3
"""
FileGuard - SharedBrain 文件保护机制
位置: 10-support/01-scripts/file_guard.py
"""

import os
import sys
import json
import hashlib
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any

# ============== 配置 ==============
CONFIG = {
    "project_root": Path(__file__).parent.parent.parent,
    "trash_path": "08-infrastructure/01-hive/trash",
    "audit_path": "08-infrastructure/01-hive/audit/file-guard",
    "rules_path": "04-governance/04-constraints/rules/file-protection.yaml",
    "retention_days": 30,
}

# ============== 核心类 ==============
class FileGuard:
    """文件保护核心类"""

    def __init__(self):
        self.rules = self._load_rules()
        self.trash = Path(CONFIG["project_root"]) / CONFIG["trash_path"]
        self.audit = Path(CONFIG["project_root"]) / CONFIG["audit_path"]

    def _load_rules(self) -> Dict:
        """加载保护规则"""
        # 实现: 读取 YAML 配置
        pass

    def _get_protection_level(self, filepath: str) -> Dict:
        """获取文件保护级别"""
        # 实现: 根据路径匹配保护规则
        pass

    def check_deletion(self, filepath: str, worker_id: str,
                       auth_code: Optional[str] = None) -> Dict[str, Any]:
        """检查删除操作"""
        # 实现: 核心检查逻辑
        pass

    def move_to_trash(self, filepath: str) -> Dict[str, Any]:
        """移动到回收站"""
        # 实现: 软删除逻辑
        pass

    def restore(self, trash_filename: str) -> Dict[str, Any]:
        """从回收站恢复"""
        # 实现: 恢复逻辑
        pass

    def verify(self) -> Dict[str, Any]:
        """验证保护机制配置"""
        # 实现: 验证所有组件可用
        pass

# ============== CLI 入口 ==============
def main():
    import argparse
    parser = argparse.ArgumentParser(description="FileGuard CLI")
    parser.add_argument("--verify", action="store_true", help="验证配置")
    parser.add_argument("--status", help="查看 Worker 遵守状态")
    parser.add_argument("--trash-list", action="store_true", help="查看回收站")
    parser.add_argument("--restore", help="恢复文件")
    parser.add_argument("--purge", help="彻底删除")
    parser.add_argument("--violations", action="store_true", help="查看违规")
    parser.add_argument("--file", help="目标文件")
    parser.add_argument("--worker", help="Worker ID")
    parser.add_argument("--auth", help="授权码")

    args = parser.parse_args()
    guard = FileGuard()

    if args.verify:
        result = guard.verify()
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.trash_list:
        # 列出回收站
        pass
    elif args.restore:
        result = guard.restore(args.restore)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
```

#### 验证命令

```bash
# 验证保护机制是否正常
python file_guard.py --verify

# 查看自己的遵守状态
python file_guard.py --status @Worker-XXX

# 查看最近违规记录
python file_guard.py --violations --days 7
```

---

## 集成点

### 1. 与现有系统集成

| 系统                    | 集成方式 | 具体集成点                                     |
| :---------------------- | :------- | :--------------------------------------------- |
| **SOUL.md**             | 操作速查 | 运行 `file_guard.py --verify` 加入冷启动必须项 |
| **governance_check.py** | 扩展模块 | 新增 `check_file_protection()` 函数            |
| **Synapse**             | 层级校验 | 保护规则纳入 `.layermap.yaml` 校验             |
| **Trinity Kernel**      | CLI 集成 | `trinity.py guard` 子命令                      |
| **C-Hive**              | 审计存储 | 复用 `08-infrastructure/01-hive/audit/`        |
| **meta-rules.yaml**     | 规则引用 | 引用而非重复定义                               |
| **Violations 系统**     | 复用     | 复用现有违规记录机制                           |
| **Worker PROFILE**      | 约束绑定 | cannot_do / must_do 更新                       |

### 2. Trinity Kernel 集成

```
trinity guard verify     # 验证保护机制
trinity guard status    # 查看保护状态
trinity guard restore   # 恢复文件
```

### 3. Hook 实现方案

#### 3.1 Shell Hook (pre_delete_hook.sh)

```bash
#!/bin/bash
# 位置: 10-support/01-scripts/pre_delete_hook.sh

FILE="$1"
WORKER="${2:-unknown}"

# 调用 file_guard 检查
python3 "$(dirname "$0")/file_guard.py" --file "$FILE" --worker "$WORKER"
exit_code=$?

if [ $exit_code -ne 0 ]; then
    echo "删除操作被拦截: $FILE"
    exit 1
fi
```

#### 3.2 PAI/Claude Code 集成

由于 Claude Code 执行删除时无法直接注入 pre-delete hook，通过以下方式强制：

1. **Script Wrapper**: 所有删除操作必须通过 wrapper 脚本执行
2. **Worker 约束**: 在 Worker PROFILE 中明确规定
3. **governance_check**: 定期扫描违规的删除操作
4. **审计回溯**: 通过 git 历史回溯删除操作

```yaml
# Worker PROFILE 中
must_do:
  - 所有删除操作必须先经过 file_guard.py 检查
  - 不得直接使用 rm / unlink 等命令删除文件
```

#### 3.3 跨平台兼容

| 平台        | Hook 方式        | 实现                |
| :---------- | :--------------- | :------------------ |
| macOS       | shell hook       | pre_delete_hook.sh  |
| Linux       | shell hook       | pre_delete_hook.sh  |
| Windows     | PowerShell       | pre_delete_hook.ps1 |
| Claude Code | governance_check | 定期扫描 + 审计     |

### 4. Soul Interface 集成

在 `soul-interface.md` 中增加:

```yaml
### Cold Start (新增)
- [必须] 运行 file_guard.py --verify

### Delivery Check (新增)
- [必须] 无 file_guard 违规记录
```

### 5. meta-rules 引用

在 `file-protection.yaml` 中引用:

```yaml
# 引用自 meta-rules.yaml
meta_rules:
  rule_r: "资源守恒 - 保护机制不消耗过多资源"
  rule_t: "时间相对性 - 保护检查 < 100ms"
  rule_i: "中断优先级 - INT-0 可绕过绝对保护"
```

---

## 实施计划

### Phase 1: 基础保护 + 回收站 (1-2 天)

| 任务                      | 产出                             | 优先级 |
| :------------------------ | :------------------------------- | :----- |
| 创建 file-protection.yaml | 保护规则配置 (含回收站)          | P0     |
| 实现 file_guard.py        | 核心脚本 (含回收站/恢复)         | P0     |
| 测试 ABSOLUTE 保护        | 验证 L-2~L1 拦截                 | P0     |
| 创建审计目录              | 08-infrastructure/01-hive/audit/ | P1     |
| 创建回收站目录            | 08-infrastructure/01-hive/trash/ | P1     |

### Phase 2: 集成 (3-5 天)

| 任务                     | 产出               | 优先级 |
| :----------------------- | :----------------- | :----- |
| 扩展 governance_check.py | 删除检查模块       | P1     |
| 更新 Worker 约束         | cannot_do 更新     | P1     |
| 更新 SOUL.md             | 操作速查           | P2     |
| CLI hook 脚本            | pre_delete_hook.sh | P2     |
| 回收站自动清理           | cron job 脚本      | P2     |

### Phase 3: 增强 (1 周)

| 任务         | 产出              | 优先级 |
| :----------- | :---------------- | :----- |
| 审计报告生成 | 定期报告脚本      | P2     |
| 可视化面板   | Obsidian Dataview | P3     |
| 恢复增强     | 批量恢复          | P3     |

---

## 风险与缓解

| 风险             | 影响          | 缓解措施             |
| :--------------- | :------------ | :------------------- |
| 过度保护阻断工作 | 工作效率下降  | 确认机制而非绝对阻断 |
| 规则配置错误     | 误拦截/漏保护 | 部署前测试验证       |
| 审计日志过大     | 存储压力      | 定期归档/压缩        |
| Worker 绕过      | 保护失效      | 定期审计 + 违规记录  |

---

## 验收标准

### 功能验收

- [ ] ABSOLUTE 文件 (00/01/02/03) 删除被拦截
- [ ] STRICT 文件 (L1) 删除需授权
- [ ] MODERATE/LIGHT 文件删除进入回收站
- [ ] 回收站恢复功能正常
- [ ] 30 天后自动清理
- [ ] 审计日志正确记录
- [ ] governance_check 包含删除检查

### 非功能验收

- [ ] 响应时间 < 100ms
- [ ] 审计日志格式正确
- [ ] Worker 冷启动包含保护检查
- [ ] 回收站容量可控

---

## 投票

| 选项                        | 说明                 |
| :-------------------------- | :------------------- |
| **APPROVE**                 | 同意实施             |
| **APPROVE_WITH_CONDITIONS** | 同意实施，有条件修正 |
| **REJECT**                  | 不同意               |
| **DEFER**                   | 暂时搁置             |

---

## 参考文档

- [meta-rules.yaml](../../../../08-infrastructure/02-systems/governance/constraints/rules/meta-rules.yaml)
- [soul-interface.md](../../../../04-governance/03-standards/soul-interface.md)
- [c-hive.md](../../../../04-governance/02-protocols/hive-protocol.md)

---

_本提案基于十柱架构设计，符合 GL-6 (可溯可审) 治理公理。_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
