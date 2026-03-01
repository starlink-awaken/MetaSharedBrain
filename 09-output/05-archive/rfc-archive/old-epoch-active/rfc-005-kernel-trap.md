---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
ID: RFC-005
Layer: L3
Authority: 06-context/INDEX.md
---


# RFC-005: Kernel-level Trap & OS Proxy Infrastructure

## 1. 摘要 (Summary)
当前系统的 In-situ Governor 仅在应用层通过 `ils-core.py` 入口进行拦截，存在被绕过（Bypass）的重大物理风险。本 RFC 提议建立“准内核级”拦截机制，通过重写关键 Python 内建函数并强制执行 OS Proxy，将 Worker 的所有副作用操作（IO, Process, Network）限制在受控的“沙箱陷阱”中。

## 2. 动机 (Motivation)
- **脆弱性**: 恶意代码可以通过直接 `import os` 绕过目前的路径检查。
- **不可审计性**: 直接调用系统命令不会被 3PC 记忆同步记录。
- **层级破坏**: L4 脚本可能在无察觉的情况下修改 L0 宪法。

## 3. 详细方案 (Detailed Design)

### 3.1. Python Trap (Monkey Patching)
在系统启动序列（Phase 0）中，由 `ils-core.py` 对以下全局方法进行重写：
- `builtins.open` -> `SharedBrain.FileSystem.open_trap`
- `os.system`, `subprocess.run` -> `SharedBrain.Process.exec_trap`
- `__import__` -> 限制敏感库（如 `socket`, `ctypes`）的非法加载。

### 3.2. OS Proxy 接口
建立 `08-infrastructure/04-operators/os_proxy/`：
- `FileSystemProxy`: 验证目标路径的 Layer 与当前 Worker 的角色权限是否匹配。
- `ProcessProxy`: 仅允许预定义的白名单命令。

### 3.3. 拦截流程 (Trap Flow)
1. Worker 调用 `open('02-heaven/soul.md', 'w')`。
2. 触发 `open_trap`。
3. `open_trap` 提取调用栈，识别 Worker 身份（基于 `CURRENT_SESSION.md`）。
4. 调用 `InSituGovernor.validate(target_layer=0, action='write')`。
5. **Denied**: 抛出 `SecurityViolationError` 并记录至 `Event Log`。

## 4. 风险评估 (Risk Assessment)
- **性能开销**: 所有的文件操作增加了拦截层，预计 IO 性能下降 5-10%。
- **兼容性**: 某些第三方库若依赖底层 C 实现，可能绕过 Python 层的 Monkey Patch。

## 5. 验收标准 (Acceptance Criteria)
- [ ] 在不通过 `ils-core` 的情况下，直接运行 `os.remove('00-origin/...')` 会被捕获并阻止。
- [ ] 所有的拦截行为必须生成 `type: SECURITY_INTERCEPT` 的 3PC 事件。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
