---
Type: Protocol
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: 2026-02-28
Layer: L2
Maturity: 80
Constraint: REQUIRED
Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216
---

# 文档演化协议 (Documentation Evolution Protocol)

## 目的

建立系统化的文档创建、更新、审查和归档机制，确保文档与系统同步演化，保持高质量和一致性。

---

## 文档生命周期

### 1. 创建 (Creation)
**触发条件**:
- 新功能开发
- 新协议制定
- 用户反馈需求
- 知识沉淀需要

**必需步骤**:
1. 确定文档类型和位置
2. 使用标准模板
3. 添加规范的 frontmatter
4. 编写初始内容
5. 自我审查

**质量标准**:
- ✅ Frontmatter 完整
- ✅ 结构清晰
- ✅ 内容准确
- ✅ 示例充分
- ✅ 链接有效

### 2. 审查 (Review)
**触发条件**:
- 新文档创建
- 重大更新
- 定期审查

**审查维度**:
- **准确性**: 内容是否正确？
- **完整性**: 是否覆盖所有必要信息？
- **清晰性**: 是否易于理解？
- **一致性**: 是否符合术语和风格标准？
- **可维护性**: 是否易于更新？

**审查流程**:
1. 自我审查（作者）
2. 同行审查（其他 Worker）
3. 专家审查（@Prime 或领域专家）
4. 用户测试（如适用）

### 3. 发布 (Publication)
**触发条件**: 审查通过

**发布步骤**:
1. 更新版本号
2. 更新 Updated 日期
3. 添加到索引（INDEX.md）
4. GCPP 传播
5. 通知相关方

**发布检查清单**:
- [ ] Frontmatter 完整
- [ ] 版本号正确
- [ ] 链接有效
- [ ] 格式规范
- [ ] 已添加到索引

### 4. 维护 (Maintenance)
**触发条件**:
- 功能变更
- Bug 修复
- 用户反馈
- 定期审查

**维护类型**:
- **Minor Update**: 修正错误、更新示例
- **Major Update**: 结构调整、内容重写
- **Deprecation**: 标记过时内容

**维护流程**:
1. 识别需要更新的内容
2. 更新文档
3. 更新版本号
4. 审查验证
5. GCPP 传播

### 5. 归档 (Archival)
**触发条件**:
- 功能废弃
- 文档过时
- 被新文档替代

**归档步骤**:
1. 标记 Status: ARCHIVED
2. 添加归档原因和日期
3. 指向替代文档（如有）
4. 移动到归档目录
5. 更新索引

**归档位置**: `09-output/02-archives/docs-YYYYMMDD/`

---

## 文档类型与标准

### 1. 技术文档 (Technical Documentation)
**类型**: Document  
**位置**: 各层级目录  
**标准**: 
- 技术准确
- 示例完整
- API 文档化
- 版本标注

### 2. 协议文档 (Protocol Documentation)
**类型**: Protocol  
**位置**: `04-governance/02-protocols/`  
**标准**:
- 流程清晰
- 步骤明确
- 责任明确
- 可执行

### 3. 标准文档 (Standard Documentation)
**类型**: Standard  
**位置**: `04-governance/03-standards/`  
**标准**:
- 规范明确
- 示例充分
- 可验证
- 可执行

### 4. 知识文档 (Knowledge Documentation)
**类型**: Knowledge  
**位置**: `07-memory/01-knowledge/`  
**标准**:
- 结构化
- 可检索
- 可复用
- 持续更新

---

## 文档质量标准

### 结构标准
```markdown
---
[Frontmatter]
---

# 标题

## 目的/概述

## 核心内容
### 子章节 1
### 子章节 2

## 示例

## 相关文档

## 变更日志（可选）
```

### Frontmatter 标准
```yaml
---
Type: Document | Protocol | Standard | Knowledge | Matrix
Status: ACTIVE | DRAFT | DEPRECATED | ARCHIVED | REVIEW
Version: 'X.Y.Z'
Owner: '@Worker-Name'
Authority: path/to/authority.md
Created: 'YYYY-MM-DD'
Updated: 'YYYY-MM-DD'  # 可选，重大更新时添加
Layer: L-2 | L-1 | L0 | L1 | L2 | L3 | L4
Maturity: 0-100  # 可选
Constraint: REQUIRED | OPTIONAL | SEALED  # 可选
---
```

### 内容标准
- **清晰性**: 使用简洁明了的语言
- **准确性**: 确保技术细节正确
- **完整性**: 覆盖所有必要信息
- **一致性**: 遵循术语和风格标准
- **可维护性**: 易于更新和扩展

### 格式标准
- 使用 Markdown 格式
- 代码块使用语法高亮
- 表格对齐
- 链接使用相对路径
- 图片使用描述性 alt 文本

---

## 文档更新触发器

### 自动触发
1. **代码变更**: 功能变更 → 更新相关文档
2. **RFC 实施**: RFC IMPLEMENTED → 更新文档
3. **Bug 修复**: 修复 → 更新文档和示例
4. **版本发布**: 新版本 → 更新 CHANGELOG 和版本号

### 手动触发
1. **用户反馈**: 文档不清晰 → 改进文档
2. **定期审查**: 每季度 → 审查所有文档
3. **知识沉淀**: 新经验 → 创建知识文档
4. **最佳实践**: 新实践 → 更新标准文档

---

## 文档审查机制

### 定期审查
**频率**: 每季度

**范围**: 所有 ACTIVE 文档

**检查项**:
- [ ] 内容是否准确？
- [ ] 是否有过时信息？
- [ ] 链接是否有效？
- [ ] 示例是否可用？
- [ ] 是否需要更新？

**输出**: 审查报告 + 更新计划

### 触发式审查
**触发条件**:
- 重大功能变更
- 用户反馈
- 发现错误

**流程**:
1. 识别受影响的文档
2. 评估更新需求
3. 执行更新
4. 验证更新

---

## 文档一致性检查

### 术语一致性
**工具**: `terminology_checker.py`

**检查项**:
- 术语使用是否一致？
- 是否使用了禁止的术语？
- 是否需要添加新术语？

**频率**: 每次提交前

### 格式一致性
**工具**: `governance_check.py`

**检查项**:
- Frontmatter 是否完整？
- 文件命名是否规范？
- 结构是否符合标准？

**频率**: 每次提交前

### 链接一致性
**工具**: `link_checker.py`

**检查项**:
- 内部链接是否有效？
- 外部链接是否可访问？
- 是否有断链？

**频率**: 每周

---

## 文档版本管理

### 版本号规则
**格式**: `X.Y.Z`

- **X (Major)**: 重大重写、结构调整
- **Y (Minor)**: 内容增加、章节新增
- **Z (Patch)**: 错误修正、小改进

### 版本历史
**位置**: 文档末尾或单独的 CHANGELOG

**格式**:
```markdown
## 变更日志

### v1.2.0 (2026-02-28)
- Added: 新增章节 X
- Changed: 更新章节 Y
- Fixed: 修正错误 Z

### v1.1.0 (2026-02-20)
- Added: 初始版本
```

---

## 文档传播机制

### GCPP 传播
**触发**: 文档创建或重大更新

**命令**: `./brain gcpp`

**效果**:
- 更新全局索引
- 传播到所有 Worker
- 更新知识图谱

### 通知机制
**触发**: 重要文档更新

**渠道**:
- GitHub Release Notes
- 内部通知
- 邮件列表（如有）

---

## 文档工具链

### 创建工具
```bash
./brain doc create --type [protocol|standard|knowledge] --title "..."
```

### 审查工具
```bash
./brain doc review --file path/to/doc.md
```

### 更新工具
```bash
./brain doc update --file path/to/doc.md --version [major|minor|patch]
```

### 归档工具
```bash
./brain doc archive --file path/to/doc.md --reason "..."
```

---

## 文档指标

### 质量指标
- 文档完整率
- 文档准确率
- 链接有效率
- 用户满意度

### 维护指标
- 平均更新频率
- 过时文档数量
- 待审查文档数量
- 归档文档数量

### 使用指标
- 文档访问量
- 搜索频率
- 反馈数量
- 改进采纳率

---

## 最佳实践

### 编写原则
1. **用户视角**: 从用户需求出发
2. **渐进式披露**: 从简单到复杂
3. **示例驱动**: 提供充分示例
4. **保持更新**: 与代码同步
5. **可搜索**: 使用清晰的标题和关键词

### 维护原则
1. **小步快跑**: 频繁小更新优于大重写
2. **向后兼容**: 保持链接稳定
3. **版本标注**: 明确版本和日期
4. **归档而非删除**: 保留历史
5. **持续改进**: 根据反馈优化

### 协作原则
1. **明确责任**: 每个文档有明确的 Owner
2. **透明沟通**: 更新通知相关方
3. **集体智慧**: 鼓励贡献和审查
4. **知识共享**: 沉淀最佳实践

---

## 相关文档

- [用户反馈协议](./user-feedback-protocol.md)
- [RFC 流程](./rfc-process.md)
- [治理标准](../03-standards/)
- [术语标准](../03-standards/terminology.md)

---

_"文档是系统的镜子，应与系统同步演化。"_  
_"好的文档是用户体验的一部分。"_
