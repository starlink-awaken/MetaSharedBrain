---
Type: RFC
ID: RFC-020
Status: DRAFT
Strategy: Interaction
Pack: ECONOMY-v1
Version: 1.0.0
Owner: '@Worker-Carrier'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-22'
Updated: '2026-02-22'
Layer: L3
---

# RFC-020: Quantum Bridge v2 (Code Mode & GBNF)

## 1. 愿景 (Vision)
当前的 `./brain` 网桥是一个基于字符串匹配和简单工具调用的“命令转发器”。这导致了高昂的 Token 消耗（因为需要向 Agent 描述每个工具的详细参数）以及输出格式的不确定性。

**Quantum Bridge v2** 旨在实现“**Code Mode**”：Agent 不再是调用原子工具，而是编写一段 Python 脚本并一次性执行。

## 2. 技术设计 (Technical Design)

### 2.1 Code Mode SDK
我们将为 Agent 暴露一个受限的 Python SDK：
```python
from brain import cortex, matrix, infra

def plan():
    # 符号级检索
    symbol = infra.find_symbol("MatrixGraphDB/add_node")
    # 图谱联想
    context = matrix.recall(seed=symbol.id, depth=2)
    # 结构化修改
    infra.replace_symbol(symbol.id, new_body=...)
```

### 2.2 GBNF 强制约束 (Deterministic JSON)
在 Cortex 的解码阶段，利用 GBNF (Guided Batch Normalization Form) 语法文件强制模型输出符合 Schema 的 JSON。
- **效益**：消除 `JSONDecodeError`，减少重试 Token。

### 2.3 缓存感知 (Cache-Aware Prompting)
重构 Prompt 堆叠顺序：
1. **Static System Prompt** (Cached)
2. **Project SSOT / Capability Map** (Cached)
3. **Session Context** (Dynamic)
4. **Current Task** (Dynamic)

## 3. 多角色审议

### 🧑‍💻 Builder
> “Code Mode 极大简化了网桥逻辑。我们需要一个安全的 `execution_sandbox.py` 来运行 Agent 生成的脚本。”

### ⚡️ Devil
> “允许 Agent 执行 Python 脚本存在巨大的安全风险。必须严格限制导入库，并对文件系统操作进行 L4 级拦截。”

---

## 4. 任务清单 (Action Items)
- [ ] **Task 2.1**: 实现 `10-support/03-bridge/code_mode_sdk.py`。
- [ ] **Task 2.2**: 编写核心功能的 GBNF 语法定义。
- [ ] **Task 2.3**: 重构 `genesis-cortex` 的 Prompt 构造逻辑以支持缓存优化。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
