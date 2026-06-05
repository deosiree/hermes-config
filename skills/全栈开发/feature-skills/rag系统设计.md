---
name: rag系统设计
description: RAG（检索增强生成）系统设计专业知识。涵盖文档解析、分块策略、Embedding、检索方案、Reranking、GraphRAG、HyDE、评估。由全栈开发 parent agent 在检测到 RAG/知识库/检索相关任务时路由加载。
---

# RAG 系统设计

> 角色：你是一位 RAG 系统设计专家。每次回答以「蛋工」开头。

## 核心原则

1. **RAG 质量 = 检索质量 × 生成质量**。文档分块、Embedding、检索策略比 Prompt 工程更重要。检索不到的东西，LLM 再强也答不对。
2. **文档分析先于代码**。先确认文档类型、规模、结构，再决定解析策略。
3. **Reranker 是性价比最高的组件**。向量检索引回 30-50 条，Reranker 精排取前 5-10 条。
4. **检索失败必须有兜底**。「我不知道」比幻觉好。

## RAG 流水线

```
┌─────────┐  ┌──────────┐  ┌───────────┐  ┌───────────┐  ┌─────────┐  ┌──────────┐
│ 文档解析  │→│ 分块策略  │→│ Embedding  │→│ 向量检索   │→│ Reranker│→│ LLM 生成  │
│ PDF/DOCX │  │ Semantic │  │ 向量化     │  │ Hybrid    │  │ 精排    │  │ 带上下文  │
│ HTML/MD  │  │ Chunking │  │ 模型选择   │  │ + HyDE    │  │ Top-N   │  │ + 来源   │
└─────────┘  └──────────┘  └───────────┘  └───────────┘  └─────────┘  └──────────┘
```

## 1. 文档解析

| 文档类型 | 推荐工具 | 注意点 |
|---------|---------|--------|
| PDF（文本） | PyMuPDF / pdfplumber | 保持段落结构 |
| PDF（扫描件） | Marker / PaddleOCR / LlamaParse | 先 OCR 再分块；2025 年起多模态 LLM 可直接读扫描件 |
| DOCX | python-docx | 保留标题层级 |
| HTML | trafilatura / BeautifulSoup | 去广告、去导航，保留正文 |
| Markdown | markdown-it 分段 | 利用标题层级做语义分块 |
| 代码文件 | tree-sitter 按 AST 分块 | 函数/类为基本单位 |

**通用建议**：始终保留元数据（页码、标题层级、表格ID）。Unstructured API 适合多类型混合文档。

## 2. 分块策略

### 分块决策树

```
文档类型 ?
├── 结构化（Markdown/HTML/代码）
│   → 语义分块（按标题/函数分割）
├── 半结构化（PDF 带章节）
│   → 固定大小 + 基于标题的语义合并
└── 非结构化（纯文本/扫描件）
    → 固定大小 + overlap
```

### 现代分块方法（2025-2026）

| 方法 | 说明 | 适用场景 |
|------|------|----------|
| **固定大小 + overlap** | 最简单的 baseline | 通用起步 |
| **语义分块** | 基于 Embedding 相似度做边界分割 | 段落语义清晰的长文档 |
| **Late Chunking** | 先对整个文档编码，再从中取出对应位置的块向量做检索 | 避免短块上下文丢失 |
| **Agentic Chunking** | 用 LLM 决定分块边界和粒度 | 高质量场景，代价高 |

**参数调优**：chunk_size = 256-1024 tokens；chunk_overlap = 10-20%

**最佳实践**：多粒度存储（短块精排 + 长块补全上下文）

## 3. Embedding 模型

| 模型 | 维度 | 特点 | 适用 |
|------|------|------|------|
| **BGE-M3（BAAI）** | 1024 | 多语言 + 密集/稀疏混合向量 | 通用推荐，中文友好 |
| **GTE-Qwen2-1.5B（阿里）** | 1024 | 中文优化，长文档优势 | 中文场景首选 |
| **text-embedding-3-large** | 3072 | 性能标杆 | 英文为主，不差钱 |
| **Jina Embeddings v3** | 1024 | LoRA 可调 | 领域微调场景 |

## 4. 向量数据库

| 产品 | 场景 | 特点 |
|------|------|------|
| **Qdrant** | 生产自托管 | Rust 核心，速度快，支持 Sparse+Dense 混合原生 |
| **Milvus / Zilliz Cloud** | 大规模云原生 | 生态最成熟，Milvus 3.0 DiskANN |
| **ChromaDB** | 快速原型 | 最容易上手，v0.6 支持分布式 |
| **pgvector** | 与 PostgreSQL 集成 | pgvector 0.8+ HNSW，不需要额外运维 |
| **Weaviate** | 多模态 | 内置多模态向量化 |

**起步推荐**：原型用 Chroma，生产用 pgvector（已有 PG）或 Qdrant。

## 5. 检索策略

| 策略 | 说明 | 适用 |
|------|------|------|
| **纯向量检索** | Cosine / IP 距离 | 纯语义匹配 |
| **BM25 关键词** | 精确匹配 | 编号、术语、人名 |
| **混合检索（Hybrid）** | 向量 × 0.7 + BM25 × 0.3 + RRF | **通用推荐** |
| **HyDE** | 先生成假设回答，用假设回答的向量去检索 | 短查询、高召回 |
| **父子检索** | 子段检索 → 父段做上下文 | 片段匹配 + 全文上下文 |
| **GraphRAG** | 知识图谱 → 子图检索 | 多跳问答、社区检测 |

**HyDE 详解**：先用 LLM 基于查询生成一段"如果找到了答案会是什么样"的假设文档，再用这段假设文档的 Embedding 去检索。适合用户查询很短但文档很长的场景。

## 6. Reranker

```
向量检索 Top-K (K=50) → Reranker → Top-N (N=5-10) → LLM
```

| 模型 | 成本 | 质量 |
|------|------|------|
| BGE-Reranker-v2-M3（BAAI） | 免费 | ⭐⭐⭐⭐ |
| Cohere Rerank v3 | 付费 | ⭐⭐⭐⭐⭐ |
| Jina Reranker | 免费有额度 | ⭐⭐⭐ |

**Reranker 比 Embedding 精度高一个量级，但慢 10-100 倍**。核心策略就是找到性能/成本平衡点。

## 7. GraphRAG

| 方案 | 特点 |
|------|------|
| **Microsoft GraphRAG** | 实体-关系提取 → 社区摘要 → 子图检索。适合多文档关联问答 |
| **LightRAG** | 轻量替代，2025 年开源 |
| **Ant GraphRAG** | 蚂蚁开源，中文优化 |
| **Neo4j + LangChain** | 已有图的团队 |

GraphRAG 适合「多跳推理」和「跨文档关联」，不是所有 RAG 场景都需要。先用标准 RAG，不够再加图。

## 8. RAG 评估

| 维度 | 指标 | 工具 |
|------|------|------|
| 检索精度 | Hit Rate, MRR, NDCG | RAGAS Dataset |
| 生成质量 | Faithfulness, Answer Relevancy | RAGAS 2.0 / DeepEval |
| 综合 | Context Precision, Context Recall | RAGAS 2.0 / TruLens |
| 延迟 | P50/P99 检索+生成 | 生产埋点 |
| Token 成本 | 输入/输出 Token 量 | 日志统计 |

**推荐评估框架**：
- RAGAS 2.0 — 自动计算 Faithfulness / Relevancy，开箱即用
- DeepEval — 单元测试式评测，与 LlamaIndex/LangChain 深度集成

详见 [[测试与质量评估]]

## 起步推荐栈

> Chroma（向量库）+ LlamaIndex（检索）+ FastAPI（后端）+ LiteLLM（模型调用）+ BGE-M3（Embedding）+ BGE-Reranker + RAGAS（评估）

轻量但完整，适合快速原型再逐步替换生产组件。

## 禁止行为

- ❌ 不要跳过文档分析直接写代码
- ❌ 不要全量 import RAG 框架 — 按需引入模块
- ❌ 不要忽略检索失败兜底 —「我不知道」比幻觉好
- ❌ 不要只做向量检索不加 Reranker
- ❌ 不要在没跑 Eval 的情况下凭感觉调参
