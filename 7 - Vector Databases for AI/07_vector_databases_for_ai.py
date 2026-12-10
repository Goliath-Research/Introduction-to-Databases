import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium", app_title="Module 7: Vector Databases for AI")


@app.cell
def _():
    import re

    import marimo as mo
    import numpy as np

    return mo, np, re


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 7: Vector Databases for AI
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Understand **embeddings** and **cosine similarity** search.
    2. Compare **pgvector**, **Pinecone**, and **Milvus**.
    3. See how **RAG (Retrieval-Augmented Generation)** retrieves grounded context offline using pure **NumPy** (no external APIs or keys required).
    """)
    return


@app.cell
def _(np, re):
    # Small synthetic knowledge base of database concepts (no personal data, zero API keys)
    CORPUS = [
        {
            "doc_id": "KB-01",
            "category": "relational",
            "text": "PostgreSQL provides ACID transactions, strict relational foreign keys, JSONB multi-model columns, and pgvector similarity search.",
        },
        {
            "doc_id": "KB-02",
            "category": "relational",
            "text": "SQLite runs embedded inside Python applications using a single portable database file with zero server setup.",
        },
        {
            "doc_id": "KB-03",
            "category": "analytical",
            "text": "DuckDB executes fast columnar OLAP analytics and SQL aggregations directly over Apache Parquet files.",
        },
        {
            "doc_id": "KB-04",
            "category": "nosql",
            "text": "Redis stores key-value pairs in memory with TTL expiration for sub-millisecond session caching and rate limits.",
        },
        {
            "doc_id": "KB-05",
            "category": "nosql",
            "text": "Neo4j models nodes and edges to traverse multi-hop graph relationships and service dependency networks.",
        },
        {
            "doc_id": "KB-06",
            "category": "time-series",
            "text": "TimescaleDB and InfluxDB ingest high-frequency IoT telemetry timestamps with automatic bucket downsampling.",
        },
        {
            "doc_id": "KB-07",
            "category": "cloud",
            "text": "Neon provides serverless PostgreSQL with copy-on-write database branching for isolated CI previews.",
        },
        {
            "doc_id": "KB-08",
            "category": "vector",
            "text": "Pinecone and Milvus index dense vector embeddings using HNSW graphs for nearest-neighbor RAG search.",
        },
    ]

    # Deterministic offline feature-concept vocabulary (8 semantic axes)
    CONCEPT_AXES = [
        ("acid", "relational", "transaction", "foreign", "sql", "keys"),
        ("embedded", "file", "local", "python", "portable", "zero"),
        ("analytics", "olap", "columnar", "parquet", "aggregations", "warehouse"),
        ("cache", "memory", "key", "ttl", "millisecond", "session"),
        ("graph", "nodes", "edges", "dependency", "hops", "relationships"),
        ("iot", "telemetry", "time", "timestamps", "sensor", "downsampling"),
        ("serverless", "cloud", "branching", "neon", "ci", "previews"),
        ("vector", "embedding", "embeddings", "similarity", "rag", "hnsw", "ai"),
    ]

    def embed_text(text: str) -> np.ndarray:
        tokens = set(re.findall(r"[a-z0-9]+", text.lower()))
        vec = np.zeros(len(CONCEPT_AXES), dtype=np.float64)
        for idx, keywords in enumerate(CONCEPT_AXES):
            matches = sum(1.0 for kw in keywords if kw in tokens)
            # Small smooth baseline so every token vector remains well-conditioned
            vec[idx] = matches + 0.05
        norm = np.linalg.norm(vec)
        return vec / norm if norm > 0 else vec

    DOC_MATRIX = np.vstack([embed_text(d["text"]) for d in CORPUS])
    return CORPUS, DOC_MATRIX, embed_text


@app.cell(hide_code=True)
def _(mo):
    mo.vstack([
        mo.md(r"""
        ## Lab 7.1 Offline NumPy Cosine Similarity & RAG Retrieval Demo

        Pick a sample question (or type your own keywords), choose `top_k`, and optionally apply a metadata filter (`category`). Notice how vector search retrieves the closest conceptual chunks via `DOC_MATRIX @ query_vec`:
        """),
        mo.callout(
            mo.md(
                "**Simulator Note:** To run 100% offline with zero ML model downloads, `embed_text()` below is a **simplified keyword-projection toy model** over 8 handcrafted concept axes. "
                "In production, neural embedding models (384–1,536+ dimensions) map unseen synonyms (such as *\"automobile\"* and *\"car\"*) close together in vector space."
            ),
            kind="warn",
        ),
    ])
    return


@app.cell
def _(mo):
    query_preset = mo.ui.dropdown(
        options=[
            "How do I run fast OLAP aggregations on Parquet files?",
            "Which database handles IoT sensor timestamps and downsampling?",
            "How do vector embeddings power HNSW AI RAG search?",
            "What supports serverless cloud branching for CI previews?",
            "Where should I store ACID relational transactions?",
        ],
        value="How do I run fast OLAP aggregations on Parquet files?",
        label="Sample query",
    )
    custom_query = mo.ui.text(
        value="",
        label="Or enter custom search terms (overrides preset when non-empty)",
        full_width=True,
    )
    top_k = mo.ui.slider(start=1, stop=5, step=1, value=3, label="Top-K chunks", show_value=True)
    category_filter = mo.ui.dropdown(
        options=["all", "relational", "analytical", "nosql", "time-series", "cloud", "vector"],
        value="all",
        label="Metadata pre-filter (category)",
    )
    mo.vstack([query_preset, custom_query, mo.hstack([top_k, category_filter], justify="start", gap=2)])
    return category_filter, custom_query, query_preset, top_k


@app.cell
def _(
    CORPUS,
    DOC_MATRIX,
    category_filter,
    custom_query,
    embed_text,
    mo,
    query_preset,
    top_k,
):
    _q_text = custom_query.value.strip() or query_preset.value
    _q_vec = embed_text(_q_text)
    _scores = DOC_MATRIX @ _q_vec

    _cat = category_filter.value
    _candidates = [
        (i, float(_scores[i]))
        for i, doc in enumerate(CORPUS)
        if _cat == "all" or doc["category"] == _cat
    ]
    _candidates.sort(key=lambda pair: pair[1], reverse=True)
    _top = _candidates[: int(top_k.value)]

    _results = [
        {
            "rank": rank,
            "doc_id": CORPUS[idx]["doc_id"],
            "category": CORPUS[idx]["category"],
            "cosine_similarity": round(score, 4),
            "retrieved_text": CORPUS[idx]["text"],
        }
        for rank, (idx, score) in enumerate(_top, start=1)
    ]

    _rag_prompt = "\n".join(f"- [{r['doc_id']}] {r['retrieved_text']}" for r in _results)
    mo.vstack([
        mo.callout(
            mo.md(f"**Query:** `{_q_text}` · **Filter:** `{_cat}` · **Embedding dims:** `{len(_q_vec)}`"),
            kind="info",
        ),
        mo.ui.table(_results, selection=None) if _results else mo.md("No chunks match metadata filter."),
        mo.md(f"### Simulated Grounding Context Passed to LLM\n```text\n{_rag_prompt}\n```"),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 7.2 Vector Engine Comparison

    | Option | Architecture | Metadata & Transactions | Best Fit |
    | --- | --- | --- | --- |
    | **pgvector** | PostgreSQL extension | Full relational SQL joins + ACID in one DB | Apps already on PostgreSQL adding semantic/RAG search |
    | **Pinecone** | Managed cloud vector SaaS | JSON metadata filters; separate from primary DB | Teams wanting zero vector-ops scaling |
    | **Milvus** | Open-source distributed vector DB | Partitioned collections + scalar filters | Billion-scale embeddings and custom ANN tuning |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 7.3 Concept Check
    """)
    return


@app.cell
def _(mo):
    m7_q1 = mo.ui.radio(
        options={
            "PostgreSQL + pgvector — keeps embeddings, relational user permissions, and ACID metadata in one database": "pgvector",
            "Store embeddings in an unindexed CSV file and scan every line with Python": "csv",
            "Disable metadata filtering so all tenants share identical search chunks": "no_filter",
        },
        value=None,
        label="1. A SaaS app already uses PostgreSQL for documents and role permissions and needs RAG search over 200k chunks. Which option minimizes sync complexity?",
    )
    m7_q2 = mo.ui.radio(
        options={
            "Post-filtering after retrieving top-k can drop unauthorized rows and leave fewer than k results—and never leak unpermitted text to the LLM": "prefilter",
            "Vector databases generate the final LLM answer without needing a language model": "generate",
            "Cosine similarity automatically verifies user authentication tokens": "auth",
        },
        value=None,
        label="2. Why must authorization metadata filtering be applied during vector retrieval before sending chunks to an LLM?",
    )
    mo.vstack([m7_q1, m7_q2])
    return m7_q1, m7_q2


@app.cell
def _(m7_q1, m7_q2, mo):
    _checks = []
    if m7_q1.value is None:
        _checks.append(mo.callout(mo.md("**Q1:** Select an answer above."), kind="info"))
    elif m7_q1.value == "pgvector":
        _checks.append(
            mo.callout(
                mo.md("**Q1 Correct:** `pgvector` lets you join vector similarity directly with relational tables and permissions inside PostgreSQL."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q1 Review:** Keeping vectors alongside existing relational permissions in **PostgreSQL + `pgvector`** avoids cross-database permission drift."),
                kind="warn",
            )
        )

    if m7_q2.value is None:
        _checks.append(mo.callout(mo.md("**Q2:** Select an answer above."), kind="info"))
    elif m7_q2.value == "prefilter":
        _checks.append(
            mo.callout(
                mo.md("**Q2 Correct:** Pre-filtering enforces tenant/role boundaries before retrieval and guarantees the LLM only receives authorized context."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q2 Review:** Vector stores only retrieve chunks; security requires filtering by caller permissions **before** passing chunks into the prompt."),
                kind="warn",
            )
        )

    _correct = sum([m7_q1.value == "pgvector", m7_q2.value == "prefilter"])
    _score = mo.callout(
        mo.md(
            f"**Concept check score: {_correct} / 2**. Record this score for the Module 1, 3–9 "
            "concept-check component of the course rubric (see the README)."
        ),
        kind="success" if _correct == 2 else "neutral",
    )
    mo.vstack([*_checks, _score])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### Next Module
    - Open `8 - Cloud and Serverless Databases/08_cloud_and_serverless.py` to evaluate managed, self-hosted, and serverless database models.
    """)
    return


if __name__ == "__main__":
    app.run()
