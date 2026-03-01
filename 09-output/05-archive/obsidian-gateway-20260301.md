---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Generic'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Obsidiangateway ≝ { ... }
```


## 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
∃c: Constraint(c) ∧ binds(c, d)
□ complies(d, c) ∧ ◇ evolves(d)
d ⊢ outputs ∧ inputs ⊣ d ⊕ exceptions
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。


# Obsidian Gateway — Obsidian 集成规格

> **形式化摘要**:
> `ObsidianGateway ≝ Gateway(Obsidian, Interaction, MortalRealm)`
> `职责 ≝ {用户交互, 内容编辑, 实时可视化}`
> `依赖 ≝ {Synapse(编译层), Trinity Kernel(执行层)}`

---

## 1. 架构定位

### 1.1 三界定位

| 维度 | 定位 | 理由 |
|:---|:---|:---|
| **三界** | 凡间界 (Mortal Realm) | 人类用户 @Prime 体验和交互窗口 |
| **十柱** | L4 运营层 | 用户交互工具，位于执行/运营层 |
| **功能系统** | Gateway (交互系统) | 负责与外部/用户交互 |
| **保护环** | Ring 4 | 用户数据层，最低保护级别 |

### 1.2 与其他系统关系

```
┌─────────────────────────────────────────────────────┐
│                    凡间界                            │
│  ┌───────────────────────────────────────────────┐  │
│  │         Obsidian Gateway (本系统)              │  │
│  │  • 用户交互界面 • 实时可视化 • 内容编辑         │  │
│  └─────────────────────┬─────────────────────────┘  │
└─────────────────────────┼───────────────────────────┘
                          │ 读取 .md
┌─────────────────────────▼───────────────────────────┐
│                    世界                              │
│  ┌───────────────────────┬───────────────────────┐  │
│  │   Synapse v2          │   Trinity Kernel      │  │
│  │   (编译层)             │   (执行层)             │  │
│  │   • 静态图谱构建       │   • Gov/Cog/Exec      │  │
│  │   • 断链/违规检测      │   • 任务调度          │  │
│  │   • BM25 + 层级检索    │   • 自动化脚本        │  │
│  └───────────────────────┴───────────────────────┘  │
└─────────────────────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────┐
│                    神界                               │
│  • L0 天道层 (02-heaven/)                           │
│  • L2 治理层 (04-governance/)                       │
│  • 元规则 (Rule-R/T/I)                              │
└─────────────────────────────────────────────────────┘
```

---

## 2. 职责边界

### 2.1 Obsidian 负责 (解释层)

| 能力 | 说明 |
|:---|:---|
| **用户交互** | 人类用户的主要交互界面 |
| **内容编辑** | 直接创建/修改 .md 文件 |
| **实时可视化** | 双向链接、图谱展示、标签浏览 |
| **快速预览** | 即时渲染、实时反馈 |
| **模板填充** | 通过 Templater 插件快速创建规范文档 |

### 2.2 Synapse 负责 (编译层)

| 能力 | 说明 |
|:---|:---|
| **图谱构建** | 从 .md 源文件编译 graph.json |
| **断链检测** | 识别孤儿文件和死链 |
| **层级违规检查** | 验证文件是否在正确层级目录 |
| **任务检索** | BM25 + 层级加权检索 |
| **健康报告** | 生成 .brain/health.md |

### 2.3 边界规则

| 场景 | 处理方式 |
|:---|:---|
| 断链修复 | Synapse 检测 → Obsidian 用户修复 |
| 层级违规 | Synapse 标记 → Obsidian 用户移动 |
| 新文件创建 | Obsidian 创建 → Synapse 编译时纳入 |
| 任务检索 | Obsidian 发起 → Synapse 查询返回 |

---

## 3. 配置规范

### 3.1 目录结构

```
SharedBrain/
├── .obsidian/                 # Obsidian 配置
│   ├── app.json              # 应用配置
│   ├── core-plugins.json     # 核心插件
│   ├── workspace.json        # 工作区状态
│   └── ...
├── .brain/                   # Synapse 编译输出 (Obsidian 应忽略)
│   ├── graph.json           # 知识图谱
│   ├── health.md            # 健康报告
│   └── ...
└── 10-support/01-scripts/    # 治理脚本
    ├── synapse.py           # 图谱构建
    ├── governance_check.py  # 合规检查
    └── trinity.py           # 统一 CLI
```

### 3.2 Obsidian 忽略配置

Obsidian 应**忽略**以下目录（由 Synapse 管理）：

| 目录 | 原因 |
|:---|:---|
| `.brain/` | Synapse 编译输出，无需手动编辑 |
| `.obsidian/` | 配置文件，不参与图谱 |
| `__pycache__/` | Python 缓存 |
| `*.pyc` | Python 字节码 |

### 3.3 推荐插件

| 插件 | 用途 | 优先级 |
|:---|:---|::|
| **Templater** | 模板填充，快速创建规范文档 | P0 |
| **Dataview** | 状态面板，查询 Global TODO/RFC | P0 |
| **Shell Commands** | 调用 Synapse 脚本 | P1 |
| **Custom Frames** | 嵌入外部页面 | P2 |

---

## 4. 协作流程

### 4.1 典型工作流

```
1. 用户在 Obsidian 中创建/编辑文件
          ↓
2. 用户触发 "Synapse Build" (Shell Commands 或手动)
          ↓
3. Synapse 编译图谱，生成 .brain/graph.json
          ↓
4. Obsidian 读取更新后的图谱（重启或刷新）
          ↓
5. 用户查看健康报告 .brain/health.md
```

### 4.2 快捷命令建议

| 命令 | 快捷键 | 功能 |
|:---|:---|:---|
| `synapse build` | Cmd+Shift+B | 重建知识图谱 |
| `synapse health` | Cmd+Shift+H | 查看健康报告 |
| `governance check` | Cmd+Shift+G | 运行合规检查 |
| `trinity status` | Cmd+Shift+T | 查看系统状态 |

---

## 5. 视觉规范

### 5.1 层级颜色配置

Obsidian 文件浏览器中，建议为不同层级目录配置颜色：

| 层级 | 颜色 | 目录示例 |
|:---|:---|:---|
| L-1 | 红色 | 01-philosophy/ |
| L0 | 橙色 | 02-heaven/ |
| L1 | 黄色 | 03-vision/ |
| L2 | 绿色 | 04-governance/ |
| L3 | 蓝色 | 05-actors/ |
| L4 | 紫色 | 06-context/ - 10-support/ |

### 5.2 图谱视图配置

- 节点颜色与层级颜色一致
- 边类型区分：引用(实线)、双向链接(双向箭头)
- 筛选器支持按层级/标签过滤

---

## 6. 安全约束

### 6.1 权限限制

| 操作 | 权限要求 |
|:---|:---|
| 修改 L0/L1 文件 | ⚫ 禁止（通过 Synapse 编译时检查） |
| 修改 L2 文件 | ⚠️ 需通过 RFC 流程 |
| 修改 L3/L4 文件 | ✅ 允许 |

### 6.2 数据保护

- 定期备份 `.md` 源文件
- `.brain/` 目录应纳入版本控制
- 敏感信息（如 credentials）不存放在 Obsidian 可访问位置

---

## 7. 长期演进

### 7.1 Phase 1: 共存期 (当前)

- Obsidian 作为凡间界交互入口
- Synapse 作为世界编译引擎
- 两者独立运行，共享 .md 文件

### 7.2 Phase 2: 深度集成

- Obsidian 插件读取 `.brain/graph.json` 展示在侧边栏
- 在 Obsidian 状态栏显示健康指标
- 断链/违规实时提醒

### 7.3 Phase 3: 统一界面 (可选)

- 开发 Obsidian 插件作为 Synapse 前端
- 用户在 Obsidian 中触发 `synapse build`
- 可视化 Synapse 检索结果

---

## 8. 参考文档

| 文档 | 路径 |
|:---|:---|
| SOUL.md | `./SOUL.md` |
| 三界架构 | `02-heaven/01-being/cosmology.md` |
| Synapse | `10-support/01-scripts/synapse.py` |
| 层级规范 | `04-governance/04-constraints/rules/layer-flow.yaml` |

---

*"Obsidian 是 SharedBrain 的感官系统，Synapse 是记忆/认知系统，共同构成完整的数字生命体。"*
