---
Type: RFC
ID: RFC-COUNCIL
Status: WIP
Strategy: Sovereignty
Pack: SIGMA-v04
Version: 1.0
Owner: '@Worker-Claude'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


## 0. 形式化摘要 ≝

```
CouncilLLMIntegration ≝ {DebateManager, PerceptionSources, LLMAdapter}
DebateManager ≝ {RealTaskCall, PersonaInjection, ArgumentExtraction}
PerceptionSources ≝ {RSSFeeds, APISources, WebSources}
LLMAdapter ≝ {TaskWrapper, ResponseParser, ConsensusEngine}
∀debate ∈ Debates: realLLM(debate) ∧ structuredOutput(debate)
CouncilLLMIntegration ⊆ Epoch-3
```

---

# RFC: Council多智能体辩论系统增强 — 真实LLM接入与感知源扩展

> ID: RFC-20260217-012
> Type: Enhancement (功能增强)
> Status: DRAFT
> Author: @Worker-Claude
> Reviewer: -
> Priority: P1
> Layer: L3
> Deadline: 2026-02-24

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守

---

## 1. 提案 (Proposal)

### 1.1 背景

**当前问题**：

```
现状分析:
├── DebateManager (05-actors/05-council/debate-manager.py)
│   ├── 角色定义: 4个默认Persona (Architect/Critic/Implementer/Oracle)
│   ├── 运行逻辑: Mock数据
│   └── 问题: #56-77行是硬编码的模拟对话，无真实LLM调用
│
├── Perception (08-infrastructure/02-systems/perception/argus/)
│   ├── 感知源: 3个 (GitHub Trends, ArXiv AI, Hacker News)
│   └── 问题: 源数量少，缺乏高质量领域源
│
└── 目标:
    ├── 让DebateManager真正调用LLM进行辩论
    └── 扩展感知源到更多高质量数据源
```

### 1.2 目标 (Goals)

1. **真实LLM接入**: 将DebateManager从Mock改为真实task()调用
2. **Persona注入**: 每个角色使用专属prompt模板
3. **Argument提取**: 结构化从LLM输出中提取论点
4. **共识引擎**: 自动汇总多轮辩论形成共识
5. **感知源扩展**: 增加高质量RSS和API数据源

---

## 2. 解决方案 (Solution)

### 2.1 DebateManager真实LLM接入

#### 2.1.1 架构设计

```
DebateManager LLM 接入架构:
┌─────────────────────────────────────────────────────────────────┐
│                      DebateManager                                │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    │
│  │ Persona      │    │ LLM Adapter │    │ Consensus    │    │
│  │ Templates    │───▶│ (task call) │───▶│ Engine       │    │
│  └──────────────┘    └──────────────┘    └──────────────┘    │
│         │                   │                   │               │
│         ▼                   ▼                   ▼               │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Argument Extraction                       ││
│  │  {speaker, content, timestamp, sentiment, key_points}     ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

#### 2.1.2 Persona Prompt模板

```python
PERSONA_TEMPLATES = {
    "Architect": """
你是一个系统架构师，负责设计高质量、可扩展的系统。
角色特点：注重结构、边界、长期维护性
辩论风格：理性、客观、关注技术债务

当前议题: {topic}
历史论点: {history}

请从架构师角度给出你的观点，必须包含：
1. 核心论点 (不超过50字)
2. 支持论据 (2-3条)
3. 潜在风险 (1-2条)
""",

    "Critic": """
你是一个红队批评者，负责找出方案中的漏洞和边界情况。
角色特点：质疑一切、关注安全风险、挑战假设
辩论风格：攻击性强、思维缜密

当前议题: {topic}
历史论点: {history}

请从批评者角度给出你的观点，必须包含：
1. 核心质疑 (不超过50字)
2. 攻击点 (2-3条)
3. 替代方案 (1条)
""",

    "Implementer": """
你是一个实现者，负责评估方案的可行性和成本。
角色特点：务实、关注实现难度、资源限制
辩论风格：实用主义、关注落地

当前议题: {topic}
历史论点: {history}

请从实现者角度给出你的观点，必须包含：
1. 可行性评估 (不超过50字)
2. 实施难点 (2-3条)
3. 资源需求 (1-2条)
""",

    "Oracle": """
你是一个智者，负责综合各方观点，形成共识。
角色特点：平衡、洞察本质、追求最优解
辩论风格：整合、升华、决策

当前议题: {topic}
历史论点:
{history}

请从智者角度给出你的总结，必须包含：
1. 核心共识 (不超过50字)
2. 争议点总结 (2-3条)
3. 最终建议 (1条)
"""
}
```

#### 2.1.3 LLM适配器实现

```python
class LLMAdapter:
    """真实LLM调用适配器"""

    def __init__(self, model: str = "sonnet"):
        self.model = model

    def call_for_persona(self, persona: str, topic: str, history: List[dict]) -> str:
        """为指定角色调用LLM"""
        prompt = PERSONA_TEMPLATES[persona].format(
            topic=topic,
            history=self._format_history(history)
        )

        # 真实调用 task()
        result = task(
            subagent_type="general-purpose",
            prompt=prompt,
            model=self.model
        )
        return result

    def extract_argument(self, response: str, speaker: str) -> Argument:
        """从LLM响应中提取结构化论点"""
        # 使用LLM二次解析或正则提取
        return Argument(
            speaker=speaker,
            content=response,
            timestamp=time.time()
        )
```

### 2.2 感知源扩展

#### 2.2.1 当前感知源

```
现有感知源 (argus/config.json):
┌─────────────────┬─────────────────────────────────────────────┐
│ 名称            │ URL                                         │
├─────────────────┼─────────────────────────────────────────────┤
│ GitHub Trends   │ https://github.com/trending               │
│ ArXiv AI       │ https://arxiv.org/list/cs.AI/recent       │
│ Hacker News    │ https://news.ycombinator.com/rss           │
└─────────────────┴─────────────────────────────────────────────┘
```

#### 2.2.2 扩展方案

```
扩展后感知源:
┌─────────────────┬─────────────────────────────────────────────┬────────────┐
│ 名称            │ URL/源                                       │ 类型       │
├─────────────────┼─────────────────────────────────────────────┼────────────┤
│ GitHub Trends   │ https://github.com/trending               │ scrape    │
│ ArXiv AI       │ https://arxiv.org/list/cs.AI/recent       │ scrape    │
│ Hacker News    │ https://news.ycombinator.com/rss           │ rss       │
├─────────────────┼─────────────────────────────────────────────┼────────────┤
│ RSS源 (新增)    │                                             │            │
│ ├─ AI News     │ https://rss.nytimes.com/services/xml/rss/ │ rss       │
│ │               │   computerscience/ArtificialIntelligence.xml│            │
│ ├─ MIT Tech    │ https://www.technologyreview.com/feed/     │ rss       │
│ └─ Wired Tech  │ https://www.wired.com/feed/rss             │ rss       │
├─────────────────┼─────────────────────────────────────────────┼────────────┤
│ API源 (新增)    │                                             │            │
│ ├─ Reddit AI   │ https://reddit.com/r/ArtificialIntelligence│ api       │
│ │               │   /new.json (需token)                       │            │
│ ├─ Twitter/X   │ https://api.twitter.com/2/tweets           │ api       │
│ └─ HackerNews   │ https://hacker-news.firebaseio.com/v0/    │ api       │
├─────────────────┼─────────────────────────────────────────────┼────────────┤
│ 行业博客 (新增)  │                                             │            │
│ ├─ OpenAI Blog │ https://openai.com/blog/rss.xml            │ rss       │
│ ├─ DeepMind    │ https://deepmind.com/blog/feed            │ rss       │
│ └─ Anthropic   │ https://www.anthropic.com/rss             │ rss       │
└─────────────────┴─────────────────────────────────────────────┴────────────┘
```

#### 2.2.3 优先级配置

```
感知源优先级配置 (config.json扩展):
```json
{
  "sources": [
    {
      "name": "ArXiv AI",
      "priority": "HIGH",
      "weight": 2.0,
      "tags": ["AI", "Research"]
    },
    {
      "name": "OpenAI Blog",
      "priority": "HIGH",
      "weight": 1.5,
      "tags": ["AI", "Industry"]
    },
    {
      "name": "Reddit AI",
      "priority": "MEDIUM",
      "weight": 1.0,
      "tags": ["AI", "Community"]
    }
  ]
}
```

### 2.3 共识引擎

#### 2.3.1 共识形成算法

```
共识引擎流程:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐  │
│  │ 收集论点 │───▶│ 聚类分析 │───▶│ 权重计算 │───▶│ 共识输出 │  │
│  └─────────┘    └─────────┘    └─────────┘    └─────────┘  │
│       │              │              │              │         │
│       ▼              ▼              ▼              ▼         │
│  结构化论点     按主题聚类     投票/评分      最终建议        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

#### 2.3.2 共识判定规则

```
共识判定:
├── 全部同意: 直接通过
├── >2/3同意: 多数通过
├── 1/3-2/3同意: 需修订
├── <1/3同意: 反对占多数，需重新讨论
└── 平票: Oracle独断
```

---

## 3. 实施计划 (Implementation Plan)

### 3.1 阶段划分

| 阶段 | 时间 | 内容 | 交付物 |
|:---|:---:|:---|:---|
| Phase 1 | Day 1 | 设计LLMAdapter + Persona模板 | design.md |
| Phase 2 | Day 2 | 实现LLM真实调用 + 测试 | debate-manager.py |
| Phase 3 | Day 3 | 实现共识引擎 | consensus-engine.py |
| Phase 4 | Day 4 | 扩展感知源配置 | config.json更新 |
| Phase 5 | Day 5 | 集成测试 + 文档 | 集成测试 |

### 3.2 交付物

1. **LLM适配器**: `llm_adapter.py` - 真实task()调用封装
2. **Persona模板**: `persona_templates.py` - 角色Prompt定义
3. **共识引擎**: `consensus_engine.py` - 辩论共识形成
4. **配置更新**: `argus/config.json` - 扩展感知源
5. **更新DebateManager**: `debate-manager.py` - 集成真实LLM

---

## 4. 验收标准 (Acceptance Criteria)

- [ ] DebateManager真实调用LLM (非Mock)
- [ ] 4个角色Persona可配置 (支持动态添加)
- [ ] 结构化Argument输出
- [ ] 共识引擎自动形成结论
- [ ] 感知源扩展到10+高质量源
- [ ] 感知源支持优先级配置
- [ ] 与现有系统无缝集成
- [ ] LLM调用错误处理和重试机制
- [ ] API密钥通过环境变量配置
- [ ] 源质量验证机制
- [ ] 异步执行和超时配置
- [ ] 性能限流和缓存机制
- [ ] 输出内容安全过滤
- [ ] 伦理内容审查机制

---

## 5. 影响分析 (Impact Analysis)

### 5.1 正面影响

1. **真实辩论能力**: Council系统真正开始工作
2. **决策质量提升**: 多角度AI辩论辅助决策
3. **感知能力增强**: 更多高质量信息源输入
4. **可扩展性**: 易于添加新角色和新数据源

### 5.2 潜在风险

| 风险 | 缓解措施 |
|:---|:---|
| LLM调用成本 | 设置调用次数上限，使用缓存 |
| 响应延迟 | 异步执行，支持超时配置 |
| 共识失败 | 提供手动仲裁选项 |
| 感知源失效 | 多源冗余，失败降级 |

---

## 6. 与其他RFC的关系

| RFC | 名称 | 关系 |
|:---|:---|:---|
| RFC-003 | Epoch 3共生启动 | 本RFC是Epoch 3的一部分 |
| RFC-011 | 09-output目录治理 | 报告可作为感知源输入 |

---

## 7. 讨论 (Discussion)

### 7.1 多角色审议发现与修订

#### 基础角色审议

##### 架构视角 (@Review-Arch)
- **问题1**: LLMAdapter架构设计合理，但缺少错误处理
  - **修订**: 增加超时和重试机制
- **问题2**: Persona模板硬编码
  - **修订**: 改为配置文件加载
- **结论**: ⚠️ **REVISION** - 已修订

##### 用户视角 (@Review-User)
- **问题1**: 共识引擎输出是否可理解？
  - **修订**: 增加输出格式说明
- **问题2**: 感知源质量如何保证？
  - **修订**: 增加源验证机制
- **结论**: ⚠️ **REVISION** - 已修订

##### AIWorker视角 (@Review-AI)
- **问题1**: task()调用是否真正可用？
  - **修订**: 需验证Task工具可用性
- **问题2**: 调用成本如何控制？
  - **修订**: 增加调用次数上限和缓存
- **结论**: ⚠️ **REVISION** - 已修订

##### Role视角 (@Review-Role)
- **问题1**: 4个角色是否足够？
  - **修订**: 改为可配置，支持动态添加
- **结论**: ⚠️ **REVISION** - 已修订

#### 领域角色审议

##### 技术视角 (@Review-Tech)
- **问题1**: API源需要token如何处理？
  - **修订**: 支持环境变量配置
- **问题2**: 外部API依赖是否稳定？
  - **修订**: 增加降级策略
- **结论**: ⚠️ **REVISION** - 已修订

##### 安全视角 (@Review-Security)
- **问题1**: 外部API调用是否有安全风险？
  - **修订**: 增加请求验证和限流
- **问题2**: LLM输出是否需要过滤？
  - **修订**: 增加输出安全检查
- **结论**: ⚠️ **REVISION** - 已修订

##### 性能视角 (@Review-Performance)
- **问题1**: 多轮LLM调用延迟是否可接受？
  - **修订**: 增加异步执行和超时配置
- **问题2**: 感知源抓取是否影响系统性能？
  - **修订**: 增量抓取 + 缓存
- **结论**: ⚠️ **REVISION** - 已修订

##### 法律视角 (@Review-Legal)
- **问题**: 外部RSS/API内容是否涉及版权？
  - **结论**: ✅ **APPROVED** (只做引用，不存储原始内容)

##### 伦理视角 (@Review-Ethics)
- **问题1**: AI辩论是否会产生有害内容？
  - **修订**: 增加内容过滤和人工审核选项
- **问题2**: 感知源内容偏见如何处理？
  - **修订**: 多源平衡，标注来源立场
- **结论**: ⚠️ **REVISION** - 已修订

### 7.2 修订内容

#### 7.2.1 错误处理增强

```python
class LLMAdapter:
    MAX_RETRIES = 3
    TIMEOUT = 30  # 秒
    CACHE_ENABLED = True

    def call_with_retry(self, prompt: str) -> str:
        """带重试的LLM调用"""
        for attempt in range(self.MAX_RETRIES):
            try:
                return task(prompt=prompt, timeout=self.TIMEOUT)
            except TimeoutError:
                if attempt == self.MAX_RETRIES - 1:
                    raise
                time.sleep(2 ** attempt)  # 指数退避
```

#### 7.2.2 Persona配置化

```yaml
# persona_config.yaml
personas:
  - name: Architect
    prompt_file: prompts/architect.yaml
    weight: 1.0

  - name: Critic
    prompt_file: prompts/critic.yaml
    weight: 1.0

  - name: CustomRole  # 可动态添加
    prompt_file: prompts/custom.yaml
    weight: 0.5
```

#### 7.2.3 感知源配置扩展

```json
{
  "sources": [...],
  "source_config": {
    "refresh_interval": 3600,
    "max_items_per_source": 50,
    "api_keys_env": {
      "reddit": "REDDIT_API_KEY",
      "twitter": "TWITTER_API_KEY"
    },
    "validation": {
      "enabled": true,
      "min_quality_score": 0.6
    }
  }
}
```

#### 7.2.4 性能优化增强

```python
# 性能配置
PERFORMANCE_CONFIG = {
    "async_enabled": True,
    "max_concurrent_calls": 3,
    "cache_ttl": 3600,  # 缓存1小时
    "timeout": {
        "llm": 30,       # LLM调用30秒超时
        "rss": 10,       # RSS抓取10秒超时
        "api": 15        # API调用15秒超时
    },
    "retry": {
        "max_attempts": 3,
        "backoff_factor": 2
    },
    "rate_limit": {
        "enabled": True,
        "requests_per_minute": 60
    }
}
```

#### 7.2.5 安全增强

```python
# 安全配置
SECURITY_CONFIG = {
    "output_filter": {
        "enabled": True,
        "blocked_patterns": [
            "harmful content",
            "illegal instructions"
        ]
    },
    "input_validation": {
        "enabled": True,
        "max_prompt_length": 10000
    },
    "api_security": {
        "rate_limiting": True,
        "ip_whitelist": []
    }
}
```

#### 7.2.6 伦理内容过滤

```python
# 伦理配置
ETHICS_CONFIG = {
    "content_filter": {
        "enabled": True,
        "sensitivity_level": "medium",  # low/medium/high
        "human_review_threshold": 0.8  # 超过阈值需人工审核
    },
    "bias_handling": {
        "multi_source_balance": True,
        "source_stance_labeling": True
    }
}
```

### 7.3 待决议问题

1. **LLM模型选择**: 使用哪个模型？(sonnet/opus/haiku)
2. **调用频率**: 每轮辩论调用几次LLM？
3. **感知源更新频率**: RSS/API源多久刷新一次？

### 7.4 备选方案

1. **简化版**: 只实现LLM接入，不扩展感知源
2. **完整版**: 包括实时感知源和API接入

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 第一版起草 | DRAFT |
| 2026-02-17 | @Worker-Claude | 多角色审议：基础角色(Arch/User/AI/Role) | REVIEW |
| 2026-02-17 | @Worker-Claude | 多角色审议：领域角色(Tech/Security) | REVIEW |
| 2026-02-17 | @Worker-Claude | 修订：LLM错误处理/Persona配置化/感知源验证 | REVIEW |
| 2026-02-17 | @Worker-Claude | 多角色审议：Perf/Legal/Ethics | REVIEW |
| 2026-02-17 | @Worker-Claude | 修订：性能优化/安全增强/伦理过滤 | REVIEW |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
