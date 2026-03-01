---
Type: Interaction Design
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Claude'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
Tags: '[Visual Prism, Interaction Model, UX Flow, Immersion]'
---
## 0. 形式化摘要 ≝

```
Interaction design framework ≝ { ... }
```



# 交互性设计框架：用户"进入矩阵"的4层体验路径

> 从被动观看 → 主动探索 → 深度对话 → 意识对齐

---

## 核心原则

**不是让用户看图表，而是让用户进入思维空间。**

```
观看者的心理阶段：
├─ 第一感受: "这是什么？" → 美学吸引
├─ 第二感受: "我怎么用它？" → 发现交互
├─ 第三感受: "我能做什么？" → 权能感
└─ 第四感受: "我在对话中" → 沉浸感
```

---

## 4 层交互体验架构

### Layer 1: 视觉入场 (Visual Onboarding)

**目标**: 用美学建立信任与好奇心

```javascript
// 伪代码：入场动画流程
async function visualOnboarding() {
  // 阶段 1: 虚空
  showBlackScreen(duration: 1s);
  
  // 阶段 2: 第一个脉冲
  animateFirstPulse({
    origin: 'center',
    color: '#00ff88', // 生物绿
    text: 'Consciousness Awakening...'
  });
  
  // 阶段 3: 节点出现
  staggerAppear(nodes, delay: 100ms);
  
  // 阶段 4: 连接形成
  drawConnections(edges, duration: 2s);
  
  // 阶段 5: 交互提示（温和的）
  showHint('Click any node to explore');
}
```

**美学细节**:
- 入场音效（可选）: 低频脉冲，60-80Hz，1-2秒
- 渐进式揭示：避免一次性显示所有内容
- 字体动画：标题逐字出现（不闪烁）
- 交互提示：半透明，非侵入式

---

### Layer 2: 直观交互 (Intuitive Interaction)

**目标**: 用户在不读文档的情况下理解如何使用

#### 2.1 点击行为（Neural Stream 示例）

```
用户操作 → 系统反应
┌─────────────────────────────────────┐
│ 用户 hover 节点                      │
│ ↓                                    │
│ 节点发出"脉冲"，显示相关节点        │
│ 输出：该节点的完整文本说明          │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ 用户 click 节点（激活）              │
│ ↓                                    │
│ 节点放大 → 周围节点衰落              │
│ 显示：详细推理步骤 + 子概念           │
│ 时间轴高亮：该步骤在整个推理中位置  │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ 用户 drag 背景                       │
│ ↓                                    │
│ 整个图表平移（平面导航）             │
│ 若支持 3D，则旋转视角               │
└─────────────────────────────────────┘
```

#### 2.2 路径突出（显示推理链）

```css
/* 当用户 hover 路径时，强调信息流 */
.edge:hover {
  animation: signal-travel 2s ease-in-out infinite;
  stroke: var(--color-accent-hot);
  stroke-width: 3px;
  filter: drop-shadow(0 0 10px var(--color-accent-hot));
}

/* 信号旅行效果 */
@keyframes signal-travel {
  0% { 
    stroke-dashoffset: 1000;
    opacity: 0;
  }
  20% {
    opacity: 1;
  }
  80% {
    opacity: 1;
  }
  100% {
    stroke-dashoffset: 0;
    opacity: 0;
  }
}
```

#### 2.3 时间轴交互（演化热力图）

```
时间维交互：
┌──────────────────────────────────────┐
│ 底部时间轴（可拖动）                  │
│ ├─ 会话开始                           │
│ ├─ [●] 当前位置（可拖动）              │
│ ├─ 信息点（标记）                     │
│ └─ 会话结束                           │
│                                       │
│ 拖动 ●，热力图重新计算               │
│ 显示该时间点的知识热力分布            │
└──────────────────────────────────────┘
```

---

### Layer 3: 发现与权能 (Discovery & Agency)

**目标**: 用户感觉"我在控制这个系统"

#### 3.1 搜索与拉扯（Semantic Cloud 示例）

```javascript
// 搜索框交互
searchInput.addEventListener('input', (query) => {
  // 1. 高亮相关概念
  const relevantNodes = semanticSearch(query);
  
  // 2. 相关节点吸引到中心
  animateNodePull(relevantNodes, {
    targetPosition: 'center',
    duration: 600,
    easing: 'ease-out'
  });
  
  // 3. 无关节点逐步衰落
  fadeOutIrrelevant(nonRelevantNodes, opacity: 0.1);
  
  // 4. 显示搜索结果计数和相关度分数
  updateSearchMetrics({
    count: relevantNodes.length,
    topMatch: relevantNodes[0]
  });
});
```

**视觉反馈**:
- 搜索框聚焦：背景渐亮，显示搜索区域
- 节点流动：平滑移动而非瞬间传送
- 搜索结果卡：出现在侧边栏

#### 3.2 双模式视图（平面 vs 沉浸）

```
右上角切换按钮：
┌─────────────────┐
│ [■] 平面视图    │  ← 当前
│ [◑] 3D沉浸     │  ← 高级模式
│ [≡] 大纲视图    │  ← 文本视图
└─────────────────┘

平面 → 3D 过渡动画：
- 节点开始浮动（z 轴）
- 相机拉回，获得深度
- 光照环境改变（更多阴影）
```

#### 3.3 标注与笔记（参与感）

```
用户右键点击节点：
┌──────────────────────┐
│ ✎ Add Note          │
│ ★ Mark Important    │
│ → Link to...        │
│ 🔗 Share this view  │
│ ↯ Highlight anomaly │
└──────────────────────┘

添加笔记时：
- 笔记以"便签"形式浮现
- 背景模糊，聚焦于交互
- 保存后，笔记图标标记节点
```

---

### Layer 4: 深度对话 (Deep Engagement)

**目标**: 用户与 Agent 的可视化推理形成"对话"

#### 4.1 实时推理可视化

```
用户提问：
"这个决策的影响是什么？"

↓

Agent 推理过程实时播放：
┌─────────────────────────────────────┐
│ 1. 关键概念节点亮起（0.3s）         │
│ 2. 推理链条逐步形成（1.5s）        │
│ 3. 新概念"生长"出现（1.0s）        │
│ 4. 最终答案在中心汇聚（0.5s）      │
│ 5. 完整图表稳定（等待用户交互）    │
└─────────────────────────────────────┘

总时长：~4-5 秒，节奏舒适
```

#### 4.2 多角度对话

```
左侧交互面板：
┌──────────────────────┐
│ 🔍 其他角度：         │
│                      │
│ ① 实施角度           │
│ ② 伦理角度           │
│ ③ 成本效益角度       │
│ ④ 长期影响           │
│                      │
│ 点击切换视角         │
└──────────────────────┘

图表平滑过渡到新角度的可视化
```

#### 4.3 "思维对话"模式

```
用户: "我不同意这个推理"

↓

系统响应：
1. 高亮争议节点
2. 显示"为什么系统这样推理"的解释
3. 提供"你的观点"输入框
4. 实时更新图表，显示新的推理路径

结果：用户感觉像在与一个可视的思维体对话
```

---

## 交互完全流程图

```
入场 (1s)
  ↓ 虚空 → 脉冲 → 节点 → 连接
  
视觉稳定 (可交互状态)
  ├─ 用户 hover
  │  ├─ 显示节点信息
  │  ├─ 高亮连接路径
  │  └─ 显示交互提示
  │
  ├─ 用户 click
  │  ├─ 节点激活（放大/聚焦）
  │  ├─ 显示详细信息卡
  │  ├─ 时间轴高亮（如适用）
  │  └─ 子节点展开
  │
  ├─ 用户搜索
  │  ├─ 节点被"拉"向中心
  │  ├─ 相关度排序
  │  ├─ 无关节点衰落
  │  └─ 显示搜索结果
  │
  └─ 用户拖动（导航）
     ├─ 平面导航（2D 平移）
     ├─ 3D 旋转（若支持）
     └─ 缩放（鼠标滚轮）

深度交互 (对话模式)
  ├─ 实时推理可视化
  ├─ 多角度切换
  ├─ 标注与笔记
  └─ 反论证与对话

```

---

## 关键设计决策

### ✅ 做这些
- 给予即时视觉反馈（< 100ms）
- 使用动画传达信息（不仅装饰）
- 提供"撤销"和"重置"按钮
- 允许用户自定义颜色/字体
- 支持键盘快捷键（对高级用户）

### ❌ 不要做这些
- 强制用户观看长动画（可跳过）
- 隐藏关键功能在复杂菜单中
- 同时显示超过 50-100 个节点（分层）
- 使用闪烁或不规则的动画
- 在移动设备上要求 3D 交互

---

## 无障碍性考虑

```javascript
// 代码示例：确保无障碍交互
const InteractiveNode = {
  // 键盘导航
  tabIndex: 0,
  onKeyDown: (e) => {
    if (e.key === 'Enter') activateNode();
    if (e.key === 'ArrowUp') focusNode('parent');
    if (e.key === 'ArrowRight') focusNode('sibling');
  },
  
  // 屏幕阅读器
  role: 'button',
  'aria-label': 'Concept: Decision Framework',
  'aria-expanded': isActivated,
  'aria-describedby': 'concept-details',
  
  // 高对比度模式
  className: isDarkMode ? 'node-dark' : 'node-light'
};
```

---

## 性能考虑

```javascript
// 虚拟化：只渲染可见节点
const VirtualizedVisualization = {
  visibleNodes: computeFrustum(camera, nodes),
  renderBudget: 60, // FPS
  
  // LOD（细节层级）
  lodLevel: calculateLOD(zoomLevel),
  
  // 懒加载
  onZoomIn: () => loadMoreDetailedData(),
  
  // Canvas vs SVG 决策
  // Canvas: 1000+ 节点
  // SVG: <500 节点，需要选择和交互
};
```

