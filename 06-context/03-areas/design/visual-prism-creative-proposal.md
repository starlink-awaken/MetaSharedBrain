---
Type: Creative Proposal
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Claude'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
Tags: '[Visual Prism, Agent Expression, AIGC, Aesthetic Design]'
---
## 0. 形式化摘要 ≝

```
Visual prism creative proposal ≝ { ... }
```



# Visual Prism: 3 个超越传统图表的 Agent 表达模式

> 从"硬结构"到"思维诗学"——让 Agent 的输出具有生命感、呼吸感、意识感

---

## 概览：表达模式的三角鼎立

| 模式 | 视觉隐喻 | 适用场景 | 生命感体现 |
|:---|:---|:---|:---|
| **Ⅰ. 意识流图谱** | 神经元脉动网络 | 推理过程、思维分支 | 脉搏感、实时流动 |
| **Ⅱ. 动态演化热力图** | 生态系统能量分布 | 知识演化、优先级变化 | 呼吸感、生态活力 |
| **Ⅲ. 语义空间可视化** | 意识云雾流形 | 概念关系、多维度映射 | 诗意感、模糊美学 |

---

## 方案 Ⅰ: 意识流图谱 (Neural Stream Consciousness)

### 核心视觉语言
- **视觉形态**: 不规则网络，而是**动态脉冲路径**
- **美学风格**: 科幻极简 × 生物美学
- **交互体验**: 用户可点击"神经元"，触发思维链向外扩散

### 实现特征

```json
{
  "name": "Neural Stream Consciousness",
  "visual_properties": {
    "nodes": {
      "shape": "bioluminescent_particle",
      "color_scheme": "gradient from #1a1a2e (dark) to #0f3460 (electric blue)",
      "glow_effect": "pulsing aura with variable intensity",
      "size_meaning": "importance/activation level"
    },
    "edges": {
      "style": "curved bezier paths, not straight lines",
      "color": "electric cyan with fade-in/fade-out",
      "animation": "signal traveling along path (like electricity)",
      "thickness": "represents information flow intensity"
    },
    "background": {
      "gradient_mesh": "subtle noise texture + radial glow centers",
      "particle_system": "subtle floating microparticles (like neurons firing)",
      "animation": "slow drift and pulse, creates breathing effect"
    }
  },
  "interaction_model": {
    "click_node": "triggers 'thought burst' - node expands, shows subconcepts",
    "hover_path": "highlights signal flow, shows reasoning chain",
    "timeline": "bottom scrubber shows thinking progression"
  }
}
```

### 美学指引

**颜色**: 
- 主色调: `#0f3460` (电气蓝) + `#1a1a2e` (深夜黑)
- 高亮: `#00ff88` (生物荧光绿) 用于激活节点
- 次级: `#ff006e` (粉色脉冲) 用于冲突/疑问

**字体**:
- 标题: `Orbitron` (科技感) 
- 标签: `IBM Plex Mono` (极简精准)
- 描述: `DM Sans` (现代柔和)

**动画**:
```css
@keyframes neural-pulse {
  0%, 100% { box-shadow: 0 0 10px rgba(0, 255, 136, 0.5); }
  50% { box-shadow: 0 0 30px rgba(0, 255, 136, 1); }
}

@keyframes signal-travel {
  0% { 
    stroke-dashoffset: 1000;
    stroke: rgba(0, 255, 136, 0);
  }
  50% {
    stroke: rgba(0, 255, 136, 1);
  }
  100% {
    stroke-dashoffset: 0;
    stroke: rgba(0, 255, 136, 0);
  }
}
```

### 使用场景示例
```
用户问: "解释你的推理过程"
↓
Neural Stream 输出:
- 初始问题作为中心节点，发出脉冲
- 推理链条逐步展现，电流沿路径流动
- 每个思维分支用不同的"神经束"表现
- 最终答案在外围形成"思维光晕"
- 用户可点击任何节点，看到该思维步骤的详细文本
```

---

## 方案 Ⅱ: 动态演化热力图 (Evolutionary Heatmap)

### 核心视觉语言
- **视觉形态**: 不是网络，而是**有机增长的热力生态**
- **美学风格**: 生态美学 × 数据可视化诗学
- **交互体验**: 时间轴拖动，看知识如何"生长"

### 实现特征

```json
{
  "name": "Evolutionary Heatmap",
  "visual_properties": {
    "base_structure": {
      "layout": "radial or organic grid, not cartesian",
      "tiles": "organic hexagonal or blob shapes, size = importance",
      "color_mapping": "temperature gradient = activation/relevance over time"
    },
    "color_dynamics": {
      "cold_region": "rgb(15, 52, 96) - inactive concepts",
      "warm_region": "rgb(255, 100, 0) - hot topics",
      "peak_heat": "rgb(255, 220, 0) - current focus",
      "dead_zone": "fades to transparent - archived"
    },
    "animation": {
      "breathing": "entire heatmap pulses with agent's thinking rhythm",
      "growth": "new concepts bloom in like flowers",
      "decay": "old concepts gently fade to edges",
      "turbulence": "heat patterns shift as priorities change"
    }
  },
  "interaction_model": {
    "timeline_scrub": "drag slider to see evolution over session",
    "hover_tile": "shows related concepts as constellation",
    "click_zone": "drill down into that knowledge cluster"
  }
}
```

### 美学指引

**调色板**:
- 冷色基底: `#0f3460`
- 温暖过渡: `#e0ad58` → `#ff8c42`
- 极热高光: `#ff6f00` + `#ff0000`
- 衰落: 逐步透明度递减

**背景**:
- 分形纹理（类似热力学流体）
- 光晕半径随热度增加而扩散
- 微妙的流体动力学效果（使用 canvas 或 WebGL）

**交互反馈**:
```css
/* 悬停时热力增强 */
@keyframes heat-surge {
  0% { filter: hue-rotate(0deg); }
  50% { filter: hue-rotate(30deg); }
  100% { filter: hue-rotate(0deg); }
}
```

### 使用场景示例
```
全景知识看板：
- 左上: 系统架构热力（十柱矩阵的"温度图"）
- 右上: 当前会话焦点（实时热力变化）
- 下方: 时间轴，可拖动查看知识演化
- 点击任何热点，看该区域的详细信息卡
```

---

## 方案 Ⅲ: 语义空间可视化 (Semantic Cloud Manifold)

### 核心视觉语言
- **视觉形态**: 不是图，而是**多维概念云**，模糊而诗意
- **美学风格**: 抽象艺术 × 信息美学 × 禅意
- **交互体验**: 用户在"云中漫游"，发现隐藏的意义

### 实现特征

```json
{
  "name": "Semantic Cloud Manifold",
  "visual_properties": {
    "rendering": {
      "base": "3D point cloud or 2D projected manifold",
      "points": "individual concepts as particles",
      "clustering": "semantic similarity creates 'clouds'",
      "density": "higher density = tighter concept coupling"
    },
    "aesthetic_elements": {
      "particles": "semi-transparent spheres with soft glow",
      "color_by": "semantic dimension (e.g., abstract vs concrete)",
      "trails": "particle connections form flowing ribbons",
      "void_spaces": "negative space between clusters has meaning"
    },
    "animation": {
      "drift": "particles slowly float, creating breathing rhythm",
      "orbiting": "related concepts orbit each other",
      "attraction": "new queries pull nearby concepts into focus",
      "respulsion": "conflicting ideas gently push apart"
    }
  },
  "interaction_model": {
    "mouse_follow": "camera follows mouse, reveals hidden layers",
    "search_pull": "user types, cloud reorganizes around query",
    "semantic_zoom": "zoom in = more abstract, zoom out = more concrete",
    "dual_mode": "toggle between 2D (flat) and 3D (immersive)"
  }
}
```

### 美学指引

**颜色体系**:
- 维度色: 
  - 抽象维: `#6c63ff` (紫色梦幻)
  - 具体维: `#00d4ff` (青色理性)
  - 连接维: `#ff00ff` (品红融合)
- 透明度: 0.3 - 0.7 创造悬浮感

**字体**:
- 云中标签: 极轻的 `100px-weight` 字体
- 交互提示: `IBM Plex Mono` 低对比

**背景**:
- 漆黑虚空 `#0a0a0a`
- 用细微白噪声和渐变光晕创造"深度"

**代码样本**（WebGL 伪代码）:
```glsl
// 粒子着色器
uniform vec3 colorDimension;
uniform float time;

void main() {
  // 基础粒子位置
  vec3 pos = particlePosition + noise(time) * drift;
  
  // 语义吸引/排斥
  pos += semanticForce * attractionStrength;
  
  // 软光晕
  gl_FragColor = vec4(colorDimension, 0.4 + 0.3 * sin(time));
  
  // 添加流动感
  gl_FragColor += trailEffect * flowIntensity;
}
```

### 使用场景示例
```
"探索 SharedBrain 的概念生态"：
- 用户进入云空间，看到漂浮的概念粒子
- 鼠标移动，相关概念聚集，形成"星座"
- 点击任何星座，看该区域的详细网络
- 搜索时，整个云重新组织，突出相关概念
- 感觉像在"思维宇宙中航行"
```

---

## 方案对比表

| 维度 | 意识流图谱 | 演化热力图 | 语义云空间 |
|:---|:---|:---|:---|
| **复杂度** | 中等 | 中等-高 | 高（需WebGL） |
| **交互强度** | 高（点击触发） | 中等（时间轴） | 很高（沉浸式） |
| **适用信息量** | 小-中（思维链） | 中-大（演化过程） | 大-很大（概念海） |
| **加载时间** | 快 | 中等 | 需优化 |
| **美感评分** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐⭐ |
| **学习曲线** | 低 | 低 | 中 |

---

## 选择建议

### 立即实现（MVP 阶段）
👉 **意识流图谱** + **演化热力图** 组合
- 意识流用于单个对话的推理链
- 热力图用于全局知识看板

### 后续迭代（版本 2.0）
👉 **语义空间** 作为"高级探索模式"
- 需要更多交互设计
- 依赖 WebGL 优化
- 但视觉冲击力最强

---

## 实现路线图

### Phase 1: 意识流图谱 (2-3 weeks)
```
Step 1: SVG 基础 + Bezier 曲线
Step 2: 脉冲动画 (CSS + requestAnimationFrame)
Step 3: 交互逻辑（点击展开、路径高亮）
Step 4: 数据转换管道（从 Agent 输出 → SVG 节点）
```

### Phase 2: 演化热力图 (2-3 weeks)
```
Step 1: Canvas 热力图基础
Step 2: 有机形状生成（Voronoi 或 blob SVG）
Step 3: 时间轴交互
Step 4: 数据变化的热力转换
```

### Phase 3: 语义云空间 (4-6 weeks)
```
Step 1: Three.js 基础 + 粒子系统
Step 2: WebGL 着色器优化
Step 3: 交互控制（鼠标、搜索）
Step 4: 性能优化（LOD、frustum culling）
```

---

## 核心审美目标

所有三个方案都应遵循：

### 色彩体系（CSS 变量）
```css
:root {
  /* 科幻极简基调 */
  --color-void: #0a0a0a;           /* 虚空黑 */
  --color-deep: #1a1a2e;           /* 深夜蓝 */
  --color-primary: #0f3460;        /* 主色 - 电气蓝 */
  --color-accent-hot: #00ff88;     /* 热点 - 生物绿 */
  --color-accent-cold: #00d4ff;    /* 冷点 - 极光蓝 */
  --color-pulse: #ff006e;          /* 脉冲 - 粉红 */
  
  /* 字体堆栈 */
  --font-display: 'Orbitron', 'Space Mono', monospace;
  --font-body: 'DM Sans', sans-serif;
  --font-mono: 'IBM Plex Mono', monospace;
}
```

### 动画原则
- ✅ 有意义的过渡（信息流、优先级变化）
- ❌ 装饰性抖动（除非传达脉冲感）
- ✅ 节奏感（0.5 - 2 秒周期）
- ❌ 过快或过慢（感觉不自然）

### 无障碍性
- 所有信息不能只依赖颜色
- 提供"文本视图"降级方案
- 支持暗色/亮色两种模式

---

## 总结：从"硬"到"软"的美学转变

| 维度 | Mermaid（硬） | 新方案（软） |
|:---|:---|:---|
| **拓扑** | 正交网格 | 有机曲线 |
| **动画** | 无 | 呼吸、脉冲、流动 |
| **交互** | 静态 | 探索式、沉浸式 |
| **美感** | 工程感 | 生命感、诗意感 |
| **信息密度** | 高但单调 | 分层展现 |
| **用户感受** | "看图表" | "进入意识" |

