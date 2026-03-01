---
Type: Documentation
Status: DRAFT
Version: 1.0
Created: 2026-02-20
Layer: L3
Owner: TBD
Authority: 06-context/INDEX.md
---


# P1-2: 层级访问逻辑修正计划

## 问题分析

### 发现的问题

**文件**: `/Volumes/Model/Workspace/SharedBrain/08-infrastructure/02-systems/governance/constraints/file_rule.py`

```python
def validate_access(self, filepath: str, actor_layer: int) -> bool:
    if filepath.startswith("02-heaven") or filepath.startswith("00-origin"):
        return actor_layer <= 1  # ← BUG: 硬编码为1
    return True
```

### 问题原因

1. **硬编码层级值**: 使用 `actor_layer <= 1` 代替基于实际目标层的动态检查
2. **逻辑错误**:
   - `02-heaven` 属于 L0 (index=0)，但检查是 `actor_layer <= 1` 允许 L1 (index=1) 访问
   - `00-origin` 属于 L-2/L-1 (index=-2/-1)，但检查应该更严格

### 正确逻辑

根据 `.layermap.yaml`:
- L-2 (00-origin): 仅 @Prime 可访问
- L-1 (01-philosophy): 仅 @Prime 可访问
- L0 (02-heaven): RFC+@Prime 可访问
- L1 (03-vision): @Prime+Board 可访问
- L2+ (其他): 较宽松访问

层级数值关系: `L-2 < L-1 < L0 < L1 < L2 < L3 < L4`

正确规则: **actor_layer 数值 <= target_layer 数值** 才能访问

## 修复方案

### 1. 修复 file_rule.py

实现基于 filepath 的动态层级检测:

```python
def validate_access(self, filepath: str, actor_layer: int) -> bool:
    # Determine target layer from filepath
    target_layer = self._get_layer_from_path(filepath)
    if target_layer is None:
        return True  # Unmapped files are open

    # Actor can access if their layer is at or above target
    return actor_layer <= target_layer

def _get_layer_from_path(self, filepath: str) -> Optional[int]:
    """Map filepath to layer index."""
    if filepath.startswith("00-origin"):
        return -2  # L-2
    elif filepath.startswith("01-philosophy"):
        return -1  # L-1
    elif filepath.startswith("02-heaven"):
        return 0   # L0
    elif filepath.startswith("03-vision"):
        return 1   # L1
    elif filepath.startswith("04-governance"):
        return 2   # L2
    elif filepath.startswith("05-actors") or filepath.startswith("06-context"):
        return 3   # L3
    else:
        return 4   # L4 (default for 07+, 08+, 09+, 10+)
```

### 2. 添加正向验证逻辑

在 `in_situ_governor.py` 的 `_validate_layer_access` 中添加验证:

```python
def _validate_layer_access(self, target_layer: int, actor_layer: int) -> bool:
    """
    验证层级访问权限:
    - 高层 (小数值的 L-n) 可以访问低层 (大数值的 Ln)
    - 低层访问高层需要特殊权限
    """
    # 正确逻辑: actor 层级 <= target 层级 才允许
    # 这样 L0 (0) 可以访问 L1-L4, L2 可以访问 L3-L4, 等
    return actor_layer <= target_layer
```

### 3. 更新测试验证

创建或更新验证测试确保:
- L0 actor 可以访问 L0, L1-L4
- L2 actor 不能访问 L0, L1 (需要拒绝)
- L4 actor 只能访问 L4

## 验收标准

- [ ] `file_rule.py` 动态检测目标层级
- [ ] `_validate_layer_access` 使用正确的比较逻辑
- [ ] 高层可访问低层: L-2/L-1/L0 → L1-L4
- [ ] 低层访问高层被拒绝: L4 → L0 需要权限
- [ ] 添加测试用例验证层级访问规则
