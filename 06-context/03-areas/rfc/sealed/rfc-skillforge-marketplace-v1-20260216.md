---
Type: RFC
ID: RFC-SKILLFORGE
Status: DRAFT
Strategy: Evolution
Pack: SKILLFORGE-v1
Version: '1.0'
Owner: '@Keeper-'
Authority: 04-governance/02-protocols/RFC.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Rfcskillforgemarketplacev120260216 ≝ { ... }
```


# RFC: SkillForge Marketplace v1.0


**Target Layer**: L4 (基础设施层)  
**Impact**: 🟠 MEDIUM-HIGH  
**Depends On**: RFC_AGENT_PROTOCOL_v1, RFC_CAPABILITY_SYSTEM_v1

---

## 1. 目标 (Objective)

建立**分布式 Skill/Agent 生态市场**，使得：
- 新 Skill 可被发现、评估、安装
- Agent 能力可被分享 & 交易
- 社区贡献被记录和奖励（Post-Genesis）
- 信任 & 安全机制完善

---

## 2. 背景与问题 (Background)

### 现状
- L4 基础设施缺乏"工具市场"概念
- 新 Skill 需手动集成 → 高摩擦力
- 无评分/信任体系

### 观察
MCP case study：Tool Ecosystem 通过 Registry → Marketplace 达到大规模采用。

---

## 3. 前置依赖 (Prerequisites)

```
RFC_AGENT_PROTOCOL_v1              (Protocol for discovery)
RFC_CAPABILITY_SYSTEM_v1           (Capability metadata)
L4: hive.md                        (Hive infrastructure)
```

---

## 4. 市场结构设计 (Marketplace Architecture)

### 4.1 三层市场模型

```
┌────────────────────────────────────┐
│  Public Registry                   │ ← Official Marketplace
│  (Vetted, rated, discoverable)     │
├────────────────────────────────────┤
│  Community Registry                │ ← User-contributed Skills
│  (Open submission, review process) │
├────────────────────────────────────┤
│  Private Registry                  │ ← Internal/Private Skills
│  (Agent-only, non-discoverable)    │
└────────────────────────────────────┘
```

### 4.2 Skill Registry Data Model

```yaml
Skill:
  metadata:
    id: "uuid"
    name: "Human-readable name"
    version: "1.0.0"
    namespace: "category/subcategory"  # e.g., "data/analysis"
    
    # Authorship
    author: "@Agent-Name" | "github-username"
    organization: "Company/Org"
    created_at: ISO-8601
    updated_at: ISO-8601
  
  # Content
  description: "Long-form description"
  keywords: ["data", "analysis", "ML"]
  readme_url: "https://github.com/..."
  source_code_url: "https://github.com/..."
  documentation_url: "https://docs.example.com"
  
  # Technical details
  spec:
    runtime: "Python" | "JavaScript" | "Docker"
    version: "3.9+"
    
    dependencies:
      - name: "numpy"
        version: "^1.20"
      - name: "pandas"
        version: "^1.3"
    
    entrypoint: "analyze_data"  # Function name
    
    # Capability it provides (maps to Capability model)
    provides_capability:
      id: "uuid"
      name: "data-analysis"
      version: "1.0.0"
  
  # Trust & quality metrics
  metrics:
    downloads: 1234
    success_rate: 0.98
    avg_response_time_ms: 245
    last_used: ISO-8601
  
  # Rating system
  rating:
    overall: 4.8  # Out of 5.0
    votes: 234
    
    # Breakdown
    ease_of_use: 4.7
    reliability: 4.9
    documentation_quality: 4.6
    performance: 4.8
  
  # Security & trust
  security:
    signature:
      algorithm: "SHA256"
      hash: "abcd1234..."
      signer: "@Author-Agent"
    
    code_review:
      status: "APPROVED" | "PENDING" | "REJECTED"
      reviewer: "@Reviewer-Agent"
      review_date: ISO-8601
    
    sandbox_level: "STRICT" | "CONTAINER" | "PERMISSIVE"
  
  # Licensing & usage terms
  licensing:
    license: "MIT" | "Apache-2.0" | "Proprietary"
    usage_restrictions: ["commercial", "research-only"]
  
  # Marketplace status
  marketplace:
    registry: "public" | "community" | "private"
    visibility: "public" | "unlisted" | "private"
    featured: false
    trending: true
    
    # For monetization (Post-Genesis)
    cost:
      type: "free" | "credit-based" | "subscription"
      value: 0 | 100  # Credits or monthly cost
```

### 4.3 Discovery & Search

```yaml
SearchQuery:
  # Text search
  query: "data analysis"
  
  # Filters
  filters:
    namespace: "data/**"
    registry: ["public", "community"]
    min_rating: 4.0
    runtime: "Python"
    license: ["MIT", "Apache-2.0"]
    sandbox_level: "STRICT"
  
  # Sorting
  sort_by: "relevance" | "rating" | "downloads" | "recency"
  
  # Pagination
  limit: 20
  offset: 0

Response:
  total_count: 1234
  results:
    - Skill (metadata + summary only)
    - Skill
    - ...
```

---

## 5. Skill 生命周期 (Skill Lifecycle)

### 5.1 发布流程 (Publication Workflow)

```
Author → DRAFT → SUBMIT → REVIEW → APPROVED → PUBLISHED
                                      ↓
                                    FEATURED (optional)
                                      ↓
                                    DEPRECATED (eventual)
```

**DRAFT**
- Author creates Skill locally
- Not visible in marketplace
- Can iterate freely

**SUBMIT**
- Author submits to registry
- Triggers automatic checks:
  - Code compilation/syntax
  - Dependency resolution
  - Signature verification

**REVIEW** (for public registry)
- Community/Board reviewer checks:
  - Security (no malicious code)
  - Quality (good documentation)
  - Compatibility (works as advertised)

**APPROVED** → **PUBLISHED**
- Skill appears in marketplace
- Can be discovered & installed

**FEATURED** (optional)
- Marketplace admin highlights skill
- Appears in "trending" section

**DEPRECATED**
- Author marks as no longer maintained
- Still available, but marked "⚠️ deprecated"
- Users encouraged to migrate

### 5.2 Installation & Update

```
Agent Workflow:

1. Agent searches: "data-analysis"
2. Agent selects: Skill v1.0.0
3. Agent runs: "skillforge install data-analysis@1.0.0"
4. System downloads + verifies signature
5. System checks dependencies installed
6. System sandboxes + loads
7. Skill available: agent can call new capability
8. Later: "skillforge update data-analysis" → auto-upgrade to v1.1.0
9. Later: "skillforge uninstall data-analysis" → cleanup
```

### 5.3 Dependency Resolution

```
If Skill A requires Skill B v1.0:
1. Check if B is installed
2. If not, auto-install B v1.0
3. If B exists but wrong version:
   - If B v1.1 compatible with v1.0: upgrade B
   - If B v2.0 incompatible: error "dependency conflict"
4. Recursively resolve B's dependencies
```

---

## 6. 信任 & 安全机制 (Trust & Security)

### 6.1 Skill Signing & Verification

```
Author (Pre-Genesis: Manual, Post-Genesis: Automated)
    ↓
Sign Skill with private key
    ↓
Publish to registry
    ↓
User installs
    ↓
System verifies signature with author's public key
    ↓
✓ Verified: Load into sandbox
✗ Invalid: Reject
```

### 6.2 Sandbox & Isolation

```
Sandbox Levels (per RFC_CAPABILITY_SYSTEM_v1):

🔴 STRICT
  - No filesystem access (except /tmp)
  - No external network
  - CPU/memory limits enforced
  - Use case: Untrusted community skills

🟡 CONTAINER
  - Filesystem access with restrictions
  - Network access with rate limits
  - CPU/memory limits
  - Use case: Moderate-trust skills

🟢 PERMISSIVE
  - Full access (similar to native Agent)
  - No sandbox overhead
  - Use case: Internal/trusted skills
```

### 6.3 Rating & Reputation

```
Post-Genesis (after system stabilizes):
- Users rate skills on multiple dimensions
- Authors earn reputation score
- High-reputation authors → skills featured
- Malicious authors → reputation tanked, skills delisted
```

---

## 7. 经济模型 (Economic Model — Post-Genesis)

### 7.1 Free Model (Pre-Genesis & Entry-level)
- No cost to install/use
- Incentive: Fame, community contribution

### 7.2 Credit-Based (Post-Genesis)
- 1 download = 1 credit cost to user
- 100% revenue → Author
- System takes 0% cut initially

### 7.3 Subscription Model (Future)
- Author sets monthly cost
- User pays subscription for unlimited usage

---

## 8. 成功指标 (Success Criteria)

- [ ] Skill search latency < 500ms
- [ ] Support 10,000+ public skills
- [ ] Installation success rate > 99.5%
- [ ] Dependency resolution correct 100% of time
- [ ] Signature verification < 100ms
- [ ] 95%+ of published skills have avg rating ≥ 4.0

---

## 9. 风险与缓解 (Risks)

| 风险 | 缓解 |
|:---|:---|
| Malicious skill in marketplace | Signature verification + sandboxing + code review |
| Abandoned skills | Deprecation warnings + forking support |
| Circular dependencies | Dependency graph validation + cycle detection |
| Storage explosion | Version pruning (keep latest 5 versions) |

---

## 10. 演化路线 (Roadmap)

- **v1.0** (Q1 2026): Basic registry + search + install
- **v1.1** (Q2 2026): Code review workflow + featured skills
- **v2.0** (Q3 2026): Economic model + reputation system

---

**相关 RFC**:
- RFC_CAPABILITY_SYSTEM_v1 (provides metadata)
- RFC_AGENT_PROTOCOL_v1 (defines discovery protocol)
- RFC_HOT_LOADING_v1 (enables zero-downtime updates)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
