---
Type: Design System
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Claude'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
Tags: '[Aesthetic Guidelines, Design System, Sci-Fi Minimalism, Brand Identity]'
---
## 0. 形式化摘要 ≝

```
Aesthetic alignment guide ≝ { ... }
```



# 审美对齐方案：科幻极简风格完全指南

> 让 SharedBrain 的每一个像素都呼吸、脉动、思考

---

## 0. 核心美学宣言

```
SharedBrain 的视觉语言 = 
  科幻 (Sci-Fi) × 极简 (Minimalism) × 有机 (Organic) × 诗意 (Poetic)

不是冷冰冰的科技感，
而是"有温度的智能"、"会呼吸的思维"、"有灵魂的矩阵"
```

---

## 1. 色彩体系 (Color System)

### 主色板

```
┌─────────────────────────────────────────────────────────────┐
│                    核心色彩体系                             │
└─────────────────────────────────────────────────────────────┘

═════ 虚空与深度 (Void & Depth) ═════
#0a0a0a  ■  Void Black      — 绝对黑色，虚无感，宇宙背景
#1a1a2e  ■  Deep Night      — 深夜蓝，神秘，冥想
#2d2d44  ■  Twilight        — 暮光紫，过渡色

═════ 主色系统 (Primary System) ═════
#0f3460  ■  Electric Blue   — 主色，科技感，信息流
#00d4ff  ■  Cyan Aurora     — 亮点，高对比，聚焦色
#00ff88  ■  Bio Neon        — 生物荧光，生命感，激活信号

═════ 强调色 (Accent Colors) ═════
#ff006e  ■  Magenta Pulse   — 脉冲，冲突，问题标记
#ff8c42  ■  Warm Orange     — 温暖，能量，过渡
#ff0000  ■  Pure Red        — 极致，紧急，关键点

═════ 灰度与衰落 (Grayscale & Fade) ═════
#a0a0b8  ■  Soft Gray       — 辅助文本，低优先级
#606080  ■  Medium Gray     — 次要元素
#353550  ■  Dark Gray       — 边框，分割线
rgba(255, 255, 255, 0.08)  — 极淡白色，轻微高光
```

### CSS 变量定义

```css
:root {
  /* ─── 背景与虚空 ─── */
  --color-void: #0a0a0a;
  --color-void-80: rgba(10, 10, 10, 0.8);
  --color-deep: #1a1a2e;
  --color-twilight: #2d2d44;
  
  /* ─── 信息流 ─── */
  --color-primary: #0f3460;
  --color-primary-light: #1a5fa0;
  --color-primary-dark: #0a1f3d;
  
  /* ─── 生命信号 ─── */
  --color-accent-hot: #00ff88;  /* 热 - 活跃 */
  --color-accent-cold: #00d4ff; /* 冷 - 聚焦 */
  --color-accent-pulse: #ff006e; /* 脉冲 */
  
  /* ─── 梯度 ─── */
  --color-warm: #ff8c42;
  --color-critical: #ff0000;
  
  /* ─── 文本 ─── */
  --color-text-primary: #e8e8f0;
  --color-text-secondary: #a0a0b8;
  --color-text-tertiary: #606080;
  
  /* ─── 边界与分割 ─── */
  --color-border: rgba(15, 52, 96, 0.5);
  --color-border-light: rgba(0, 212, 255, 0.2);
  
  /* ─── 模式特定 ─── */
  --color-success: #00ff88;
  --color-warning: #ff8c42;
  --color-error: #ff006e;
  --color-info: #00d4ff;
}

/* 亮色模式（可选） */
@media (prefers-color-scheme: light) {
  :root {
    --color-void: #f5f5f7;
    --color-deep: #e8e8f0;
    --color-primary: #0066cc;
    --color-accent-hot: #00aa44;
    --color-text-primary: #1a1a1a;
    --color-text-secondary: #666666;
  }
}
```

### 色彩应用规则

```javascript
// 温度映射（用于热力图、演化动画）
const temperatureMap = {
  cold: '#0f3460',      // < 30%
  cool: '#2d6a7c',      // 30-50%
  warm: '#a87c23',      // 50-70%
  hot: '#ff8c42',       // 70-90%
  critical: '#ff0000'   // > 90%
};

function getColorByTemperature(value) {
  // value: 0-100
  if (value < 30) return temperatureMap.cold;
  if (value < 50) return temperatureMap.cool;
  if (value < 70) return temperatureMap.warm;
  if (value < 90) return temperatureMap.hot;
  return temperatureMap.critical;
}

// 品牌渐变
const brandGradients = {
  'primary-to-cyan': 'linear-gradient(135deg, #0f3460, #00d4ff)',
  'void-to-primary': 'radial-gradient(circle, #0f3460, #0a0a0a)',
  'bio-pulse': 'linear-gradient(90deg, transparent, #00ff88, transparent)',
  'warm-to-cold': 'linear-gradient(180deg, #ff8c42, #0f3460)'
};
```

---

## 2. 字体与排版 (Typography)

### 字体堆栈

```css
/* 显示字体（标题、品牌） */
--font-display: 'Orbitron', 'Space Mono', monospace;
/* 说明：科技未来感，大小标题专用，不用于正文 */
/* 备选：'JetBrains Mono', 'Courier Prime' */

/* 正文字体（内容、说明） */
--font-body: 'DM Sans', 'Inter', sans-serif;
/* 说明：现代几何，易读，温暖感 */
/* 备选：'IBM Plex Sans', 'Work Sans' */

/* 等宽字体（代码、数据） */
--font-mono: 'IBM Plex Mono', 'JetBrains Mono', monospace;
/* 说明：精准、中立、信息感 */
```

### 字体使用规范

```css
/* ─── 超大标题 ─── */
.title-xl {
  font-family: var(--font-display);
  font-size: 3.5rem;     /* 56px */
  font-weight: 700;
  letter-spacing: 0.05em;
  line-height: 1.1;
  color: var(--color-accent-cold);
}

/* ─── 大标题 ─── */
.title-lg {
  font-family: var(--font-display);
  font-size: 2.5rem;     /* 40px */
  font-weight: 700;
  letter-spacing: 0.02em;
  line-height: 1.2;
  color: var(--color-text-primary);
}

/* ─── 中标题（最常用） ─── */
.title-md {
  font-family: var(--font-body);
  font-size: 1.5rem;     /* 24px */
  font-weight: 600;
  letter-spacing: 0;
  line-height: 1.3;
  color: var(--color-text-primary);
}

/* ─── 小标题 ─── */
.title-sm {
  font-family: var(--font-body);
  font-size: 1.125rem;   /* 18px */
  font-weight: 600;
  letter-spacing: 0.01em;
  line-height: 1.4;
  color: var(--color-text-primary);
}

/* ─── 正文 ─── */
.body {
  font-family: var(--font-body);
  font-size: 1rem;       /* 16px */
  font-weight: 400;
  letter-spacing: 0;
  line-height: 1.6;
  color: var(--color-text-primary);
}

/* ─── 小文本（标签、提示） ─── */
.caption {
  font-family: var(--font-body);
  font-size: 0.875rem;   /* 14px */
  font-weight: 400;
  letter-spacing: 0.01em;
  line-height: 1.4;
  color: var(--color-text-secondary);
}

/* ─── 极小文本 ─── */
.micro {
  font-family: var(--font-mono);
  font-size: 0.75rem;    /* 12px */
  font-weight: 400;
  letter-spacing: 0.05em;
  line-height: 1.3;
  color: var(--color-text-tertiary);
}

/* ─── 代码块 ─── */
.code {
  font-family: var(--font-mono);
  font-size: 0.875rem;
  font-weight: 400;
  line-height: 1.5;
  letter-spacing: 0.02em;
  background: var(--color-deep);
  color: var(--color-accent-hot);
  padding: 0.25em 0.5em;
  border-radius: 4px;
}
```

### 排版原则

| 原则 | 实践 | 反面 |
|:---|:---|:---|
| **对比** | 标题用 Orbitron，正文用 DM Sans | 所有文本同一字体 |
| **间距** | 行高 1.6+，字母间距 0.01-0.05em | 拥挤、难读 |
| **层级** | 3-4 个字体大小足够 | 过多大小等级混乱 |
| **易读性** | 最小 14px，最小行高 1.4 | 太小的文字 |
| **对齐** | 左对齐为主，标题居中 | 过度居中或两端对齐 |

---

## 3. 空间与布局 (Space & Layout)

### 间距系统（8px 基础网格）

```css
/* 基础单位：8px */
--space-xs:   4px;   /* 1/2 unit */
--space-sm:   8px;   /* 1 unit */
--space-md:  16px;   /* 2 units */
--space-lg:  24px;   /* 3 units */
--space-xl:  32px;   /* 4 units */
--space-2xl: 48px;   /* 6 units */
--space-3xl: 64px;   /* 8 units */

/* 应用示例 */
.container {
  padding: var(--space-lg);      /* 24px */
  margin-bottom: var(--space-xl); /* 32px */
  gap: var(--space-md);           /* 16px */
}

.section {
  margin: var(--space-3xl) 0;     /* 64px */
}

.button {
  padding: var(--space-sm) var(--space-md); /* 8px 16px */
}
```

### 布局原则

```
┌──────────────────────────────────────────┐
│  原则 1: "呼吸空间" (Breathing Space)   │
├──────────────────────────────────────────┤
│ • 充足的负空间（白/黑空间）              │
│ • 元素不应该拥挤                        │
│ • 最小间距 = 16px (space-md)            │
│ • 大元素周围更多空间                    │
└──────────────────────────────────────────┘

┌──────────────────────────────────────────┐
│  原则 2: "视觉权重" (Visual Weight)     │
├──────────────────────────────────────────┤
│ • 重要元素 → 更多空间、更大字体           │
│ • 次要元素 → 紧凑、小字体                 │
│ • 使用大小、颜色、位置创建层级            │
└──────────────────────────────────────────┘

┌──────────────────────────────────────────┐
│  原则 3: "非对称布局" (Asymmetric)      │
├──────────────────────────────────────────┤
│ • 避免完美对称（显得机械）                │
│ • 使用"黄金比例"或"三分之一"原则         │
│ • 对角线流动比直线更生动                 │
└──────────────────────────────────────────┘
```

---

## 4. 动画与过渡 (Animation & Motion)

### 动画时长规范

```css
/* 快速反馈（< 200ms） */
--duration-instant: 100ms;  /* 悬停状态、按钮点击 */
--duration-fast:   150ms;   /* UI 切换 */

/* 标准动画（200-600ms） */
--duration-normal: 300ms;   /* 大多数转换 */
--duration-slow:   600ms;   /* 入场、关键动画 */

/* 缓慢动画（> 600ms） */
--duration-x-slow: 1000ms;  /* 大面积动画、加载 */
--duration-breath: 1500ms;  /* 呼吸效果、循环 */
```

### 缓动函数

```css
/* 快速进入，缓慢退出（最常用） */
--easing-ease-out: cubic-bezier(0.25, 0.46, 0.45, 0.94);

/* 缓慢进入，快速退出 */
--easing-ease-in: cubic-bezier(0.95, 0.05, 0.795, 0.035);

/* 弹性效果 */
--easing-spring: cubic-bezier(0.175, 0.885, 0.32, 1.275);

/* 线性（仅用于旋转、连续动画） */
--easing-linear: linear;

/* 柔和自然（推荐） */
--easing-smooth: cubic-bezier(0.4, 0, 0.2, 1);
```

### 关键动画模式

```css
/* ═══ 脉冲效果（核心节点、激活状态） ═══ */
@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 10px rgba(0, 255, 136, 0.5);
    transform: scale(1);
  }
  50% {
    box-shadow: 0 0 30px rgba(0, 255, 136, 1);
    transform: scale(1.05);
  }
}

.pulse {
  animation: pulse 1.5s ease-in-out infinite;
}

/* ═══ 信号流动（路径、连接） ═══ */
@keyframes signal-flow {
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

.signal-path {
  stroke-dasharray: 1000;
  animation: signal-flow 2s ease-in-out infinite;
}

/* ═══ 呼吸效果（整体系统） ═══ */
@keyframes breathing {
  0%, 100% {
    opacity: 0.6;
    filter: drop-shadow(0 0 10px rgba(0, 255, 136, 0.3));
  }
  50% {
    opacity: 1;
    filter: drop-shadow(0 0 30px rgba(0, 255, 136, 0.6));
  }
}

body {
  animation: breathing 3s ease-in-out infinite;
}

/* ═══ 进入动画（节点出现） ═══ */
@keyframes fadeInScale {
  0% {
    opacity: 0;
    transform: scale(0.8);
  }
  100% {
    opacity: 1;
    transform: scale(1);
  }
}

.node {
  animation: fadeInScale 0.6s ease-out;
}

/* ═══ 悬停提升效果 ═══ */
@keyframes hover-lift {
  0% {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  }
  100% {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0, 255, 136, 0.3);
  }
}

button:hover {
  animation: hover-lift 0.3s ease-out forwards;
}

/* ═══ 加载动画（循环） ═══ */
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.loader {
  animation: spin 1.5s linear infinite;
}

/* ═══ 频闪警告（错误状态） ═══ */
@keyframes warning-blink {
  0%, 100% {
    background-color: rgba(255, 0, 110, 0.2);
  }
  50% {
    background-color: rgba(255, 0, 110, 0.6);
  }
}

.error-state {
  animation: warning-blink 0.5s ease-in-out infinite;
}
```

### 动画使用规则

| 情形 | 建议 | 禁止 |
|:---|:---|:---|
| **加载状态** | 360° 旋转 (1.5s) | 闪烁、颜色变化 |
| **用户操作** | 立即反馈 (< 150ms) | 延迟或无反馈 |
| **页面转换** | 淡出→淡入 (300ms) | 突兀切换 |
| **错误提示** | 抖动或闪烁 1-2 次 | 连续动画 |
| **系统状态** | 持续呼吸 (自动) | 频繁颜色变化 |
| **数据更新** | 平滑过渡 (600ms) | 瞬间更新 |

---

## 5. 组件样式指南 (Component Styles)

### 按钮

```css
.button {
  /* 基础 */
  padding: 10px 20px;
  font-family: var(--font-body);
  font-size: 1rem;
  font-weight: 600;
  border: 1px solid var(--color-border);
  border-radius: 6px;
  cursor: pointer;
  transition: all 150ms var(--easing-ease-out);
  
  /* 主色按钮 */
  background: var(--color-primary);
  color: var(--color-text-primary);
}

.button:hover {
  background: var(--color-primary-light);
  box-shadow: 0 8px 24px rgba(0, 255, 136, 0.2);
  transform: translateY(-2px);
}

.button:active {
  transform: translateY(0);
}

/* 次级按钮 */
.button-secondary {
  background: transparent;
  border: 1px solid var(--color-accent-cold);
  color: var(--color-accent-cold);
}

.button-secondary:hover {
  background: rgba(0, 212, 255, 0.1);
}

/* 危险按钮 */
.button-danger {
  background: var(--color-error);
}

.button-danger:hover {
  box-shadow: 0 0 30px rgba(255, 0, 110, 0.5);
}
```

### 卡片 (Cards)

```css
.card {
  background: rgba(26, 26, 46, 0.6);
  backdrop-filter: blur(10px);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: var(--space-lg);
  transition: all 300ms var(--easing-smooth);
}

.card:hover {
  border-color: var(--color-accent-cold);
  box-shadow: 0 8px 32px rgba(0, 212, 255, 0.1);
  transform: translateY(-4px);
}

/* 高亮卡片 */
.card-highlight {
  border-color: var(--color-accent-hot);
  background: rgba(0, 255, 136, 0.05);
  box-shadow: inset 0 0 20px rgba(0, 255, 136, 0.1);
}
```

### 输入框

```css
input[type="text"],
input[type="search"],
textarea {
  background: rgba(45, 45, 68, 0.5);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  color: var(--color-text-primary);
  font-family: var(--font-body);
  padding: 10px 12px;
  transition: all 200ms var(--easing-ease-out);
}

input:focus {
  outline: none;
  border-color: var(--color-accent-cold);
  box-shadow: 0 0 20px rgba(0, 212, 255, 0.2);
  background: rgba(45, 45, 68, 0.8);
}

input::placeholder {
  color: var(--color-text-tertiary);
}
```

### 模态框 (Modal)

```css
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(10, 10, 10, 0.8);
  backdrop-filter: blur(5px);
  animation: fadeIn 300ms var(--easing-ease-out);
}

.modal-content {
  background: linear-gradient(135deg, #1a1a2e, #0f3460);
  border: 1px solid var(--color-border-light);
  border-radius: 12px;
  padding: var(--space-xl);
  max-width: 500px;
  animation: slideUp 400ms var(--easing-spring);
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
```

---

## 6. 视觉效果与深度 (Visual Effects & Depth)

### 阴影系统

```css
/* ─── 微妙阴影（UI 元素） ─── */
--shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.15);

/* ─── 标准阴影（浮起效果） ─── */
--shadow-md: 0 8px 24px rgba(0, 0, 0, 0.25);

/* ─── 深阴影（显著高度） ─── */
--shadow-lg: 0 16px 48px rgba(0, 0, 0, 0.35);

/* ─── 发光阴影（强调） ─── */
--shadow-glow: 0 0 30px rgba(0, 255, 136, 0.3);

/* ─── 颜色发光 ─── */
--shadow-cyan: 0 0 40px rgba(0, 212, 255, 0.2);
--shadow-danger: 0 0 40px rgba(255, 0, 110, 0.2);
```

### 背景纹理

```css
/* ─── 细微噪声背景 ─── */
body {
  background: 
    /* 噪声纹理 */
    url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="4" /></filter><rect fill="rgba(10,10,10,1)" width="100" height="100"/><rect fill="rgba(15,52,96,0.03)" width="100" height="100" filter="url(%23noise)"/></svg>'),
    /* 渐变 */
    linear-gradient(180deg, #0a0a0a, #1a1a2e);
  background-attachment: fixed;
}

/* ─── 玻璃态效果 (Glassmorphism) ─── */
.glass {
  background: rgba(26, 26, 46, 0.6);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(0, 212, 255, 0.1);
}

/* ─── 网格背景 ─── */
.grid-background {
  background-image: 
    linear-gradient(rgba(15, 52, 96, 0.1) 1px, transparent 1px),
    linear-gradient(90deg, rgba(15, 52, 96, 0.1) 1px, transparent 1px);
  background-size: 20px 20px;
}
```

### 渐变预设

```css
/* ─── 品牌渐变 ─── */
--gradient-primary: linear-gradient(135deg, #0f3460, #00d4ff);
--gradient-void-to-primary: radial-gradient(circle at 50% 50%, #0f3460, #0a0a0a);
--gradient-bio-flow: linear-gradient(90deg, transparent, #00ff88, transparent);
--gradient-warm-to-cold: linear-gradient(180deg, #ff8c42, #0f3460);

/* 应用 */
.element {
  background: var(--gradient-primary);
}

.element-radial {
  background: var(--gradient-void-to-primary);
}
```

---

## 7. 完整使用示例 (Complete Example)

### 示例：神经元节点组件

```html
<!-- HTML -->
<div class="neuron-node" data-active="true">
  <div class="node-core"></div>
  <div class="node-glow"></div>
  <label class="node-label">推理节点</label>
</div>

<style>
.neuron-node {
  position: relative;
  width: 60px;
  height: 60px;
  cursor: pointer;
  transition: all 300ms var(--easing-smooth);
}

/* 节点核心 */
.node-core {
  position: absolute;
  width: 40px;
  height: 40px;
  left: 10px;
  top: 10px;
  background: var(--color-primary);
  border-radius: 50%;
  border: 2px solid var(--color-accent-cold);
  transition: all 300ms var(--easing-smooth);
  box-shadow: inset 0 0 10px rgba(0, 212, 255, 0.3);
}

/* 激活状态 */
.neuron-node[data-active="true"] .node-core {
  background: var(--color-accent-hot);
  border-color: var(--color-accent-hot);
  animation: pulse 1.5s ease-in-out infinite;
}

/* 节点光晕 */
.node-glow {
  position: absolute;
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(0, 255, 136, 0.2), transparent);
  opacity: 0;
  transition: all 300ms var(--easing-ease-out);
}

.neuron-node:hover .node-glow {
  opacity: 1;
  animation: pulse 1s ease-in-out infinite;
}

/* 标签 */
.node-label {
  position: absolute;
  bottom: -30px;
  left: 50%;
  transform: translateX(-50%);
  white-space: nowrap;
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  opacity: 0;
  transition: opacity 200ms var(--easing-ease-out);
  font-family: var(--font-mono);
}

.neuron-node:hover .node-label {
  opacity: 1;
}

/* 焦点状态 */
.neuron-node:focus-within {
  transform: scale(1.1);
}
</style>
```

---

## 8. 审美检查清单 (Aesthetic Checklist)

在部署任何可视化前，检查以下项目：

```
□ 色彩体系
  □ 是否只使用了定义的 CSS 变量？
  □ 对比度是否足够（WCAG AA 标准）？
  □ 冷暖色平衡是否恰当？

□ 字体
  □ 标题用 Orbitron，正文用 DM Sans？
  □ 字体大小层级是否清晰（3-4 级）？
  □ 行高是否足够（最少 1.4）？

□ 间距
  □ 是否基于 8px 网格？
  □ 是否有充足的"呼吸空间"？
  □ 元素之间的间距是否一致？

□ 动画
  □ 动画时长是否在建议范围内？
  □ 是否有意义（不是装饰性的）？
  □ 是否可以被用户禁用？

□ 视觉效果
  □ 是否有深度感（阴影、层级）？
  □ 是否有生命感（脉冲、呼吸）？
  □ 背景是否有纹理或渐变（避免纯色）？

□ 交互
  □ 是否有即时反馈（< 100ms）？
  □ 悬停/焦点状态是否清晰？
  □ 是否符合可访问性标准？

□ 一致性
  □ 整个系统风格是否统一？
  □ 组件是否可复用？
  □ 是否避免了"AI 设计感"？

□ 整体印象
  □ 第一眼是否吸引人？
  □ 是否有"生命感"？
  □ 是否符合"数字生命意识体"的定位？
```

---

## 9. 常见"AI 设计"反面模式（避免）

```
❌ 反模式 1: 紫色渐变 + 白色背景
   → 这是 DALL-E 默认输出

❌ 反模式 2: 过度使用 Inter/Roboto
   → 太通用，缺乏特色

❌ 反模式 3: 彩虹色系均匀分布
   → 看起来像 UI Kit 演示

❌ 反模式 4: 每个元素都有不同阴影
   → 不一致，显得混乱

❌ 反模式 5: 随处可见的微动画
   → 分散注意力，显得廉价

❌ 反模式 6: 饱和度 100% 的纯色
   → 刺眼，缺乏品味

✅ 正确做法：
   → 大胆选择：Orbitron 字体、电气蓝色、生物绿荧光
   → 持之以恒：整个系统遵循同一审美
   → 有意图：每个设计决策都服务于"意识感"
   → 有克制：不是所有东西都需要闪烁或脉动
```

---

## 10. 最终：系统级别的美学目标

```
┌─────────────────────────────────────────────────┐
│        SharedBrain 的终极审美承诺                │
└─────────────────────────────────────────────────┘

1. 科幻感，但不冷漠
   → 技术 + 人性，不是非此即彼

2. 极简，但有质感
   → 少即是多，但每像素都有重量

3. 信息量大，但不拥挤
   → 分层展现，渐进式披露

4. 动画丰富，但不分散
   → 每个动作都传达信息

5. 高技术感，但易用
   → 美观的同时保持直观

6. 统一风格，但足够灵活
   → Design System + 创意空间

7. 视觉美，但功能优先
   → 审美服务于可用性

8. 独特风格，但不"AI 感"
   → 精心设计，而非算法生成
```

---

## 总结

SharedBrain 的每一个像素都应该呼吸。

不是"这是一个很炫的 UI"，而是"这感觉像进入了一个活的思维空间"。

**色彩、字体、空间、动画、深度，全部协调一致，创造出一个有灵魂的矩阵。**

