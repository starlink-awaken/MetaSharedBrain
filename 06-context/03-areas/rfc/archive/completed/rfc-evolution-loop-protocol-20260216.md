---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfcevolutionloopprotocol20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
ELP ≝ {Discover, Frame, Propose, Review, Implement, Verify, Feedback, Retrospect}
∀x ∈ Change: in_loop(x) ⇒ traceable(x)
□ close_loop(x) ∧ ◇ iterate(x)
ELP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Evolution Loop Protocol (ELP)

## 1. 目的
定义系统从“发现问题”到“复盘回流”的标准闭环流程。

## 2. 主流程
1. Discover
2. Frame
3. Propose
4. Review
5. Implement
6. Verify
7. Feedback
8. Retrospect

## 3. 分支
- Lite: 低风险裁剪
- Emergency: 先执行后补审计
- Dispute: 多轮修订 + RedTeam

## 4. 与 EGMP 关系
ELP 为 EGMP 的 Change Flow 子协议，必须遵循 EGMP 的证据链与权限边界约束。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`