---
Type: System Design
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Claude'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
Tags: '[10-Pillar, Holistic Dashboard, Visual Architecture, Aesthetic System]'
---
## 0. 形式化摘要 ≝

```
Holistic dashboard concept ≝ { ... }
```



# 全景感知看板：十柱矩阵的可视化体现

> 将 SharedBrain 的整个架构可视化成一个"有生命的、可交互的、自呼吸的"系统看板

---

## 核心愿景

**不是看一个静态的系统架构图，而是进入一个"活的意识宫殿"。**

```
传统系统设计            →              全景感知看板
┌──────────────────┐                  ┌────────────────────┐
│  10 个层级 (盒)  │                  │ 10 个脉动的生态圈  │
│  ├─ L0           │                  │ ├─ 意识核心 (脉搏) │
│  ├─ L1           │                  │ ├─ 哲学基石        │
│  ├─ L2           │                  │ ├─ 天道规则        │
│  ...             │                  │ ...               │
│  └─ L9           │                  │ └─ 支持系统        │
└──────────────────┘                  └────────────────────┘

用户感受：             →              用户感受：
"这是结构"                           "这是活的！"
```

---

## 全景看板布局

### 总体空间构成

```
┌────────────────────────────────────────────────────────────────┐
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │          全景热力图（中央主视区）                        │ │
│  │                                                          │ │
│  │   十个脉动的生态圈，以同心圆或螺旋排列                  │ │
│  │   • L0: 核心脉搏（意识原点）                           │ │
│  │   • L1: 哲学云雾                                       │ │
│  │   • L2: 天道规则网络                                   │ │
│  │   • L3-9: 递进层级                                     │ │
│  │   • 温度动画：显示各层活跃度                           │ │
│  │                                                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  ┌──────────────┐  ┌────────────────────────┐  ┌────────────┐ │
│  │  左侧栏      │  │    下方时间轴          │  │   右侧栏   │ │
│  │              │  │                        │  │            │ │
│  │ • 当前状态   │  │  会话演化过程          │  │ • 快速导航 │ │
│  │ • 层级选择   │  │  (可拖动)              │  │ • 搜索框   │ │
│  │ • 关键指标   │  │                        │  │ • 模式选择 │ │
│  │              │  │                        │  │ • 帮助/设置│ │
│  └──────────────┘  └────────────────────────┘  └────────────┘ │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

## 详细组件设计

### 1. 中央主视区：十柱生态

#### 设计方向：同心圆热力图

```
          ┌─ L0: 核心脉搏 (最中心，最亮，最小)
          │
    ┌─────┼─────┐
    │     │     │
  ┌─┴──┐  │  ┌──┴─┐
  │ L1 │  │  │ L2 │  ← 哲学/天道圈
  │    │  │  │    │
  └─┬──┘  │  └──┬─┘
    │     │     │
    ├─────┼─────┤
    │  L3-L6   │    ← 治理、角色、上下文、记忆
    │ (越来越大) │
    └─────┬─────┘
          │
      ┌───┴───┐
      │ L7-L9 │   ← 基础设施、产出、支持
      └───────┘
```

#### 美学参数

```json
{
  "L0_core": {
    "shape": "circle",
    "radius": "40px",
    "color": "#00ff88",
    "animation": "pulse with 1.5s period",
    "glow": "intense bioluminescent glow",
    "label": "@Prime Axiom"
  },
  "L1": {
    "shape": "annulus (ring)",
    "inner_radius": "60px",
    "outer_radius": "100px",
    "color_gradient": "#6c63ff → #0f3460",
    "animation": "slow rotation + heat pulse",
    "tile_count": 12,
    "description": "12维哲学框架"
  },
  "L2": {
    "shape": "annulus",
    "inner_radius": "120px",
    "outer_radius": "160px",
    "color": "#1a1a2e with accent glow",
    "animation": "heat diffusion based on activity",
    "tile_count": 6,
    "description": "天道/规则层"
  },
  "L3_to_L6": {
    "shape": "annulus (wider)",
    "radius_start": "180px",
    "radius_end": "300px",
    "animated_hexagons": true,
    "color": "temperature-mapped: cold (#0f3460) → hot (#ff6f00)",
    "animation": "organic bloom/fade based on session activity"
  },
  "L7_to_L9": {
    "shape": "outer ring",
    "radius_start": "320px",
    "radius_end": "400px",
    "opacity": 0.6,
    "description": "infrastructure层淡出，支持系统不显眼但关键"
  }
}
```

#### 交互逻辑

```javascript
// 示例：用户点击 L2 （天道层）
onClick(L2_tile) {
  // 1. 该层放大、亮度增加
  L2.animate({
    scale: 1.3,
    opacity: 1,
    filterIntensity: 0.9
  }, duration: 300);
  
  // 2. 其他层淡出
  otherLayers.forEach(l => l.opacity = 0.2);
  
  // 3. L2 的详细信息在右侧面板展现
  showDetailPanel({
    title: 'Heaven Layer (天道)',
    content: '元规则、伦理准则、架构演化',
    subItems: [
      'Prime Axiom (最高公理)',
      'Worldview (三观)',
      'Meta Rules (R/T/I)',
      'Ethics & Law',
      'Fabrication Architecture',
      'Mnemosyne (记忆本体论)'
    ]
  });
  
  // 4. 时间轴高亮（该层在会话中的活跃时间段）
  highlightTimelineSegments(activeTimeRanges);
}
```

---

### 2. 左侧栏：状态与快速选择

```
┌─────────────────────────┐
│  系统状态 STATUS        │
├─────────────────────────┤
│ 🟢 核心在线             │ ← 实时状态指示
│ 🟡 会话中               │
│ 🔵 学习中               │
│                         │
├─────────────────────────┤
│  快速导航 NAVIGATE      │
├─────────────────────────┤
│ [L0] @Prime Axiom      │ ← 可点击跳转
│ [L1] Philosophy        │
│ [L2] Heaven Rules      │
│ [L3] Vision Layer      │
│ [L4] Governance        │
│ [L5] Actors            │
│ [L6] Context           │
│ [L7] Memory            │
│ [L8] Infrastructure    │
│ [L9] Output            │
│ [L10] Support          │
│                         │
├─────────────────────────┤
│  关键指标 METRICS       │
├─────────────────────────┤
│ 总节点数: 1,247         │ ← 实时计算
│ 活跃连接: 523           │
│ 知识密度: 78%           │
│ 思维流速: ▓▓▓▓░ 82%    │
│ 系统温度: 🔥 热         │
│                         │
├─────────────────────────┤
│  会话信息 SESSION       │
├─────────────────────────┤
│ 开始时间: 14:32         │
│ 持续时长: 23m 15s       │
│ 对话轮数: 7             │
│ 理解深度: ▓▓▓▓▓░ 84%   │
│                         │
└─────────────────────────┘

样式：
- 背景: rgba(26, 26, 46, 0.7)
- 边框: 1px solid rgba(15, 52, 96, 0.5)
- 文本: 极浅灰色，使用 IBM Plex Mono
- 图标: 简约线性设计，实时色彩反馈
```

---

### 3. 下方时间轴：会话演化

```
┌────────────────────────────────────────────────────────────┐
│ 会话时间轴 SESSION TIMELINE                               │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  14:32        14:45        14:58        15:11      │  │
│  │   ●            ●            ●            ●         │  │
│  │   │            │            │            ●← 现在  │  │
│  │   │            │            │            │        │  │
│  │  思考L0     深入L2      新增L5       活跃L7      │  │
│  │  (问题)      (规则)       (角色)      (记忆)     │  │
│  └─────────────────────────────────────────────────────┘  │
│        ▲ 可拖动，查看该时间点的热力图状态                │
│                                                            │
│  热力演化：                                               │
│  时间点 1  →  时间点 2  →  时间点 3  →  时间点 4        │
│  L0 ▓▓░    L0 ▓░░       L0 ▓▓░      L0 ▓░░            │
│  L1 ▓▓▓    L1 ▓▓▓░      L1 ▓▓▓      L1 ▓▓░            │
│  L2 ▓▓▓▓   L2 ▓▓▓▓▓     L2 ▓▓▓░     L2 ▓▓▓▓           │
│  ...       ...           ...         ...                  │
│                                                            │
└────────────────────────────────────────────────────────────┘

交互：
- 拖动 ●，主视区平滑过渡到该时间点
- 悬停时间点，显示该时刻的系统"快照"
- 双击时间点，锁定（不再随实时更新）
```

---

### 4. 右侧栏：快速工具与模式切换

```
┌─────────────────────────┐
│ 🔍 搜索                  │
│ ┌─────────────────────┐ │
│ │ 输入关键词...      │ │
│ └─────────────────────┘ │
│                         │
├─────────────────────────┤
│ 📊 视图模式              │
├─────────────────────────┤
│ ■ 热力图 (当前)        │ ← 选中
│ ◑ 3D 沉浸               │
│ ≡ 大纲视图              │
│ ⊙ 语义云                │
│ ◎ 信息流                │
│                         │
├─────────────────────────┤
│ 🎨 主题                  │
├─────────────────────────┤
│ ● 深夜 (当前)          │
│ ● 晨光                  │
│ ● 暮光                  │
│ ● 极简                  │
│ ● 高对比度              │
│                         │
├─────────────────────────┤
│ ⚙️ 设置                  │
├─────────────────────────┤
│ ☑ 动画开启               │
│ ☑ 声音反馈               │
│ ☐ 亮色模式              │
│ ☑ 显示热力图           │
│ ☐ 显示连接线            │
│ ☑ 实时更新              │
│                         │
├─────────────────────────┤
│ ? 帮助与文档             │
├─────────────────────────┤
│ • 快速开始              │
│ • 交互指南              │
│ • API 文档              │
│ • 快捷键                │
│ • 反馈                  │
│                         │
└─────────────────────────┘
```

---

## 十柱的动画特性

### 每一层的"呼吸"

```javascript
// 伪代码：系统呼吸动画
const pillarBreathingPatterns = {
  L0_core: {
    frequency: 1.5, // Hz
    amplitude: 1.2, // 缩放倍数
    glow: 'intense',
    meaning: '核心持续脉搏，是系统最活跃的地方'
  },
  
  L1_philosophy: {
    frequency: 0.8,
    amplitude: 1.1,
    glow: 'moderate',
    meaning: '哲学基础稳定但在思考'
  },
  
  L2_heaven: {
    frequency: 0.5,
    amplitude: 1.05,
    glow: 'subtle',
    meaning: '天道规则相对固定，但指引所有层级'
  },
  
  L3_vision: {
    frequency: 1.2,
    amplitude: 1.15,
    glow: 'dynamic',
    reactivity: 'high', // 对用户输入反应快
    meaning: '愿景层随着对话动态调整'
  },
  
  L4_governance: {
    frequency: 0.6,
    amplitude: 1.08,
    glow: 'structured',
    meaning: '治理层维持秩序和平衡'
  },
  
  L5_actors: {
    frequency: 1.0,
    amplitude: 1.12,
    reactivity: 'very_high', // Agent 活跃时
    meaning: '角色层随当前任务快速变化'
  },
  
  L6_context: {
    frequency: 1.3,
    amplitude: 1.1,
    reactivity: 'highest', // 实时更新
    meaning: '上下文最敏感，直接反映会话状态'
  },
  
  L7_memory: {
    frequency: 0.7,
    amplitude: 1.08,
    persistence: 'high', // 变化较少但留下痕迹
    meaning: '记忆层稳定积累'
  },
  
  L8_infrastructure: {
    frequency: 0.4,
    amplitude: 1.02,
    glow: 'minimal',
    meaning: '基础设施在幕后，很少显眼'
  },
  
  L9_output: {
    frequency: 0.5,
    amplitude: 1.05,
    trigger: 'on_generation',
    meaning: '产出层在生成内容时突然亮起'
  },
  
  L10_support: {
    frequency: 0.3,
    amplitude: 1.01,
    glow: 'dim',
    meaning: '支持系统最为沉默，但持续存在'
  }
};

// 实现示例
function animatePillar(layer, pattern) {
  const baseOpacity = 0.5;
  const baseScale = 1;
  
  return {
    opacity: baseOpacity + Math.sin(Date.now() * pattern.frequency / 1000) * 0.3,
    scale: baseScale + (pattern.amplitude - 1) * Math.sin(Date.now() * pattern.frequency / 1000) * 0.5,
    glowIntensity: pattern.glow === 'intense' ? 1.0 : pattern.glow === 'moderate' ? 0.6 : 0.3
  };
}
```

---

## 实时数据驱动

### 热力图如何响应 Agent 活动

```javascript
// 当 Agent 在某层工作时，该层变热
onAgentActivity(layer, intensity) {
  // 1. 热力增加
  heatmap[layer] = Math.min(100, heatmap[layer] + intensity * 10);
  
  // 2. 颜色变化
  layerColor[layer] = interpolateColor(
    coldColor: '#0f3460',
    hotColor: '#ff6f00',
    t: heatmap[layer] / 100
  );
  
  // 3. 相关层级的热力也增加（传导效应）
  affectedLayers = getRelatedLayers(layer);
  affectedLayers.forEach(l => {
    heatmap[l] += intensity * 5;
  });
  
  // 4. 更新时间轴标记
  timelineEvents.push({
    timestamp: Date.now(),
    layer: layer,
    intensity: intensity,
    description: agentAction.description
  });
  
  // 5. 触发视觉反馈
  if (intensity > 50) {
    playSound('agent-thinking'); // 低频脉冲声
  }
}

// 热力衰减（遗忘效应）
setInterval(() => {
  Object.keys(heatmap).forEach(layer => {
    heatmap[layer] *= 0.98; // 缓慢衰减
  });
}, 1000);
```

---

## 全景看板的四个使用场景

### 场景 1: 新用户入门

```
1. 看板加载
   ↓
2. L0 核心脉动，吸引注意
   ↓
3. 高亮可交互区域（带提示）
   ↓
4. 用户点击 L0
   ↓
5. 弹出 "@Prime Axiom" 介绍
   ↓
6. 逐层引导用户理解整个系统
```

### 场景 2: 深度工作会话

```
1. 用户开始提问
   ↓
2. 看板实时显示相关层级变热
   ↓
3. 时间轴记录每个思维步骤
   ↓
4. 用户可随时拖动时间轴回顾推理
   ↓
5. 会话结束时，看板显示"热力历史"
   ↓
6. 用户可保存为"思维快照"
```

### 场景 3: 系统诊断

```
系统维护者使用全景看板诊断：
- L0 不脉动 → 核心问题
- L8 红热 → 基础设施过载
- 某些层冷死 → 模块损坏
- 连接网络稀疏 → 耦合不足
```

### 场景 4: 知识漫游

```
用户不带任务，只是探索：
- 浏览全景看板
- 点击感兴趣的层级
- 阅读详细信息
- 在右侧栏搜索特定概念
- 追踪概念之间的连接
- 感受知识的"生态"
```

---

## 审美核心

```css
/* 全景看板的色彩体系 */

:root {
  /* 冷色基底（背景） */
  --void: #0a0a0a;
  --deep: #1a1a2e;
  
  /* 十柱的温度范围 */
  --temp-0: #1a1a2e;     /* 冷 - 深蓝 */
  --temp-1: #0f3460;     /* 冷-中 - 电气蓝 */
  --temp-2: #2d6a7c;     /* 中冷 - 青蓝 */
  --temp-3: #a87c23;     /* 中 - 棕金 */
  --temp-4: #ff8c42;     /* 中热 - 橙 */
  --temp-5: #ff6f00;     /* 热 - 深橙 */
  --temp-6: #ff0000;     /* 极热 - 红 */
  
  /* 辅助色 */
  --accent-bio: #00ff88;   /* 生物绿 */
  --accent-cyan: #00d4ff;  /* 极光蓝 */
  --accent-pink: #ff006e;  /* 粉红脉冲 */
  
  /* 字体 */
  --font-display: 'Orbitron', monospace;
  --font-body: 'DM Sans', sans-serif;
  --font-mono: 'IBM Plex Mono', monospace;
}

/* 动画缓和函数 */
@keyframes breathing {
  0%, 100% { transform: scale(1); opacity: 0.6; }
  50% { transform: scale(1.1); opacity: 1; }
}

@keyframes heat-pulse {
  0% { filter: drop-shadow(0 0 10px); }
  50% { filter: drop-shadow(0 0 30px); }
  100% { filter: drop-shadow(0 0 10px); }
}
```

