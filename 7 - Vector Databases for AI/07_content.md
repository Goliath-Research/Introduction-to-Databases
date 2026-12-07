# Module 7: Vector Databases for AI

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `07_vector_databases_for_ai.py`  
**Estimated Effort:** 2.5 hours

## Overview & Learning Objectives

Traditional databases excel at exact equality (`sku = 'SKU-101'`) and range predicates (`price < 5000`). AI search asks a fundamentally different question: **"Which stored items are *conceptually similar* in meaning to this query?"**

By the end of this module, you will be able to:
1. Explain **vector embeddings** as dense numerical coordinates encoding semantic meaning.
2. Compare **cosine similarity**, **dot product**, and **Euclidean (L2) distance**, plus exact search vs. Approximate Nearest Neighbor (**ANN**) indexes such as **HNSW** and **IVF**.
3. Contrast dedicated vector engines (**Pinecone**, **Milvus**) with relational vector extensions (**pgvector** for PostgreSQL).
4. Trace how **Retrieval-Augmented Generation (RAG)** pairs vector retrieval with metadata filtering before passing context to a language model.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 7.1 | What embeddings are and how similarity is measured |
| 7.2 | Exact search vs. ANN indexes (HNSW / IVF) |
| 7.3 | Vector ecosystems: `pgvector`, `Pinecone`, and `Milvus` |
| 7.4 | How RAG / AI semantic search works end-to-end |
| 7.5 | Offline NumPy vector similarity demo |
| 7.6 | TODO / Deeper exploration ideas |

---

## Detailed Section Explanations

### 7.1 Embeddings and similarity metrics

An embedding model maps text, code, or images into a fixed-length vector of floating-point numbers (for example, 384 or 1,536 dimensions). Items with similar meaning land close together in vector space:
- **Cosine similarity:** Measures the angle between two vectors (ignoring vector length once normalized to unit length; `1.0` = identical direction, `0.0` = orthogonal).
- **Dot product:** Equivalent to cosine similarity when vectors are unit-normalized (`||v|| = 1`).
- **Euclidean (L2) distance:** Straight-line distance between vector endpoints.

### 7.2 Exact brute-force vs. Approximate Nearest Neighbors (ANN)

Scanning 500 vectors sequentially in NumPy takes microseconds. Scanning 50 million vectors sequentially on every user query is too slow. Vector databases build **ANN** indexes—most commonly **HNSW** (Hierarchical Navigable Small World graphs) or **IVF** (Inverted File partitioning)—trading a tiny fraction of recall for millisecond latency at scale.

### 7.3 Comparing `pgvector`, `Pinecone`, and `Milvus`

- **`pgvector` (PostgreSQL extension):** Adds a `vector` column type plus HNSW/IVFFlat indexes directly inside PostgreSQL. Ideal when you want semantic search combined transactionally with relational foreign keys, permissions, and SQL `WHERE` filters in one database.
- **Pinecone:** Managed, cloud-native vector database handling index scaling, namespaces, and metadata filtering with zero cluster operations.
- **Milvus:** Open-source distributed vector database built for high-scale AI workloads (billions of vectors, GPU/hybrid indexing, decoupled storage and compute).

### 7.4 How RAG works

```mermaid
flowchart LR
    q[User Question] --> embed[Embed Query Vector]
    embed --> vdb[Vector Search + Metadata Filter]
    vdb --> chunks[Top-K Grounding Chunks]
    chunks --> prompt[Grounded Prompt -> LLM Answer]
```

Vector databases **retrieve context**; they do not generate answers themselves. Pairing vector similarity with strict relational metadata filters (such as tenant ID or access role) is critical so an AI assistant never surfaces restricted documents.

---

## 7.6 TODO: Deeper Material

- **TODO:** Compare pre-filtering vs. post-filtering in vector + metadata queries and why post-filtering can return fewer than `k` results.
- **TODO:** Explore hybrid search combining sparse lexical matching (BM25) with dense vector similarity via Reciprocal Rank Fusion (RRF).
