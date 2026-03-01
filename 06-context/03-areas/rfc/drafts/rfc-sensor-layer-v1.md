---
Type: RFC
ID: RFC-SENSOR
Status: ACTIVE
Strategy: Cognition
Pack: ARGUS-v1
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc sensor layer v1 ≝ { ... }
```



> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

# RFC: Argus - Autonomous Knowledge Acquisition Layer (Sensor Layer)

## 1. Summary
This RFC proposes the introduction of **Argus**, a dedicated "Sensor Layer" (Input Acquisition Module) for the SharedBrain system. By integrating **Crawl4AI** (web scraping) and **Docling** (document processing), Argus will transform the Hybrid Cortex from a passive reasoning engine into an active knowledge seeker, capable of autonomously updating its internal model of the world.

## 2. Motivation
Currently, the **Hybrid Cortex** operates primarily on user-provided input or static memory. It lacks a standardized mechanism to:
1.  Proactively fetch external information (web browsing).
2.  Parse complex unstructured documents (PDFs, papers) into structured knowledge.
3.  Monitor dynamic data sources via public APIs.

To achieve true "Autopoiesis" (self-creation/maintenance), the system requires sensory inputs to perceive its environment.

## 3. Architecture Proposal

We propose adding a new system module `08-infrastructure/02-systems/argus/` that serves as the "Eyes and Ears" of the Cortex.

### 3.1. Core Components

#### A. The Eye (Web Sensor) - Powered by `Crawl4AI`
- **Role**: Dynamic content acquisition.
- **Why**: LLM-friendly output (Markdown/JSON), high performance, open-source.
- **Capabilities**:
    - Deep crawling of documentation sites.
    - Extracting structured data from web pages.
    - Monitoring changes in critical external resources.

#### B. The Reader (Document Sensor) - Powered by `Docling`
- **Role**: Static content ingestion.
- **Why**: High-precision parsing of complex layouts (tables, charts) into Knowledge Graph nodes.
- **Capabilities**:
    - Parsing PDF/Word/PPTX files.
    - Converting unstructured text into semantic graph structures.
    - Feeding directly into `Mnemosyne` (Memory System).

#### C. The Connector (API Sensor) - Powered by `Public APIs`
- **Role**: Structured data streams.
- **Why**: Standardized access to weather, finance, news, etc.
- **Capabilities**:
    - Scheduled polling of relevant APIs.
    - Event-driven updates via `Reflex` (Event Bus).

### 3.2. Integration with Hybrid Cortex

Argus will integrate into the **L0 (Adapter Layer)** of the Hybrid Cortex:

```
[External World] -> [Argus (Sensor)] -> [Hybrid Cortex L1 (Router)] -> [L3 Reasoning] -> [L2 Memory]
```

- **Input**: User commands ("Research X") or autonomous triggers ("Update daily news").
- **Processing**: Argus fetches and normalizes raw data.
- **Output**: Clean Markdown/JSON injected into the Cortex Context or stored in Mnemosyne.

## 4. Implementation Plan

### Phase 1: Prototype (Sprint 5)
- [ ] Initialize `08-infrastructure/02-systems/argus/`.
- [ ] Implement `WebSensor` using `crawl4ai` (as an MCP or library).
- [ ] Create `ArgusAdapter` in Hybrid Cortex.

### Phase 2: Expansion (Sprint 6)
- [ ] Integrate `Docling` for document processing.
- [ ] Build `KnowledgeGraph` ingestion pipeline for Mnemosyne.

### Phase 3: Autonomy (Epoch 2)
- [ ] Enable autonomous "Curiosity Loops" where Cortex schedules Argus tasks to fill knowledge gaps.

## 5. Alternatives Considered

- **LangChain/LlamaIndex Loaders**: Good for general use, but `Crawl4AI` + `Docling` offer superior specialized performance for our specific needs (LLM-optimised web + complex doc parsing).
- **Custom Scrapers**: High maintenance burden. Using established OSS tools is preferred.

## 6. References
- **Crawl4AI**: https://github.com/unclecode/crawl4ai
- **Docling**: https://github.com/DS4SD/docling
- **Public APIs**: https://github.com/public-apis/public-apis

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
