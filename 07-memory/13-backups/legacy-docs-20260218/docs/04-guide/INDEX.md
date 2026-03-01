---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L4
---

## 0. 形式化摘要 ≝

```
Document(INDEX) ⊢ Integrated
```

# Installation & Usage

## 1. Prerequisites (前置要求)
- **Environment**: macOS (推荐) / Linux (支持)
- **Python**: 3.10+ (核心依赖)
- **Node.js**: 18+ (部分辅助工具)
- **Git**: 版本控制基础
- **Antigravity**: 推荐使用 Antigravity Agent 进行操作。

## 2. Installation (安装步骤)
1. **Clone Repository**:
   ```bash
   git clone <repository_url> SharedBrain
   cd SharedBrain
   ```

2. **Setup Dependencies**:
   ```bash
   pip install -r requirements.txt
   npm install
   ```

3. **Initialize System**:
   ```bash
   ./brain init
   ```
   *这将初始化系统核心配置，生成必要的目录结构与元数据。*

## 3. Usage (使用指南)
SharedBrain 提供多种交互方式，包括 CLI 与 Agent 指令。

### 3.1 CLI Interface (命令行界面)
- **Self-Check (自检)**:
  ```bash
  ./brain 状态
  ```
  *检查系统健康度、宪法合规性与资源状态。*

- **Update Context (更新上下文)**:
  ```bash
  ./brain update
  ```
  *手动触发 Compact 机制，整理碎片化信息。*

### 3.2 Agent Interface (Agent 交互)
- **General Task**:
  直接向 Agent 发送自然语言指令，系统会自动路由至相应模块。
  *例如: "帮我总结一下昨天的会议记录"*

- **RFC Proposal**:
  使用 `CreateRFC` 技能提交新功能提案。
  *例如: "我想添加一个新的记忆模块，请起草一份 RFC"*

- **Code Governance**:
  使用 `InSituGovernor` 进行代码审查与合规性检查。
  *例如: "检查当前代码库是否符合 Rule-R 规范"*

## 4. Troubleshooting (故障排除)
- **Check Logs**: 查看 `09-output/logs/` 下的系统日志。
- **Reset State**: 如遇严重故障，可尝试 ` ./brain reset ` (需谨慎)。
- **Consult Wiki**: 访问 `WIKI.md` 获取更多解决方案。