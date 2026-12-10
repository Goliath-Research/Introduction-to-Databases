# Module 10: Capstone — Choosing the Right Database

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `10_capstone.py`  
**Estimated Effort:** 1.0 hour (No coding required)

## Overview & Learning Objectives

There is no single "best" database—only engines whose storage layout, consistency guarantees, query model, and operational profile match your workload. In this no-coding capstone, you act as the systems architect for four realistic scenarios.

By the end of this module, you will be able to:
1. Evaluate workload requirements across **data shape**, **consistency/ACID needs**, **query patterns**, **scale/latency**, **operations**, and **security/compliance**.
2. Pick and defend a primary database architecture (and optional supporting store) for **e-commerce**, **IoT sensors**, **AI chatbot (RAG)**, and **sales analytics dashboard** scenarios.
3. Explicitly articulate trade-offs, failure modes, and what you intentionally ruled out.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 10.1 | Architecture selection checklist |
| 10.2 | Four capstone scenarios (no coding) |
| 10.3 | Assessment rubric & written justification template |
| 10.4 | Bridge to *Relational Databases with Python* |


### Notebook Lab Map

The notebook (`10_capstone.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 10.1 | Four-Scenario Decision Workbook |
| Lab 10.2 | Ready for the Hands-On Track? |

---

## Detailed Section Explanations

### 10.1 Selection checklist

```mermaid
flowchart TD
    start["Identify Primary Workload"] --> shape{"Core Access Pattern?"}
    shape -- "ACID Transactions & Joins" --> scale{"Single-Node / Embedded?"}
    scale -- "Yes" --> sqlite["SQLite"]
    scale -- "No (Shared Multi-User)" --> pg["PostgreSQL (Multi-Model Default:\nTables + JSONB + tsvector + pgvector)"]
    shape -- "Timestamped Sensor / Metric Streams" --> ts["TimescaleDB / InfluxDB\n(+ Cold Parquet Archive)"]
    shape -- "Large-Scale Columnar BI / OLAP" --> olap["DuckDB + Parquet\n/ Snowflake / BigQuery"]
    shape -- "Sub-ms Cache / Key-Value Lookup" --> kv["Redis / DynamoDB"]
    shape -- "Multi-Hop Graph Traversals" --> graph["Neo4j"]
    shape -- "Semantic / RAG Vector Search" --> vec{"Need Relational RBAC\nin Same DB?"}
    vec -- "Yes" --> pgvec["PostgreSQL + pgvector"]
    vec -- "No (Billion-Scale / SaaS)" --> vdb["Pinecone / Milvus"]
```

For each scenario, justify six decisions:
1. **Primary Database & Paradigm:** Which family and engine fits the core access pattern?
2. **Supporting Store (only if genuinely needed):** E.g., Redis cache, Parquet cold archive, or keeping everything inside multi-model PostgreSQL to avoid operational sprawl.
3. **Consistency & Transaction Posture:** Strict ACID (`C`) vs. eventual consistency (`AP`), and why.
4. **Hosting & Cost Model:** Self-hosted, managed provisioned, or serverless branching (`Neon`).
5. **Security, Backup & Governance:** Least-privilege roles, encryption, PITR/restore verification, and compliance posture.
6. **Why Alternatives Were Rejected:** Explicitly explain why at least two tempting alternatives are a poor fit.

### 10.2 The four capstone scenarios

1. **Scenario 1 — E-Commerce Order & Inventory Platform:** Multi-line orders, customer accounts, inventory counts that must never oversell, and strict financial auditability.
   <details>
   <summary>Instructor Reference Fit (expand after writing your choice)</summary>

   Relational ACID engine (**PostgreSQL**, or **SQLite** for single-node/embedded prototypes), optional **Redis** for ephemeral shopping-cart/session caching.

   </details>

2. **Scenario 2 — Industrial IoT Sensor Fleet:** Thousands of devices emitting temperature, vibration, and power readings every second; dashboards need 5-minute rollups and 1-year retention.
   <details>
   <summary>Instructor Reference Fit (expand after writing your choice)</summary>

   Time-series database (**TimescaleDB** or **InfluxDB**) with automatic time-chunk partitioning, downsampling, and cold **Parquet** archival.

   </details>

3. **Scenario 3 — Internal Knowledge Assistant / AI Chatbot (RAG):** Employees ask natural-language questions over 100,000 internal technical documents and must only retrieve documents their role is authorized to read.
   <details>
   <summary>Instructor Reference Fit (expand after writing your choice)</summary>

   Vector search with metadata authorization—either **PostgreSQL + `pgvector`** (combining embeddings, relational permissions, and ACID in one engine) or a managed vector store (**Pinecone** / **Milvus**) paired with relational metadata checks.

   </details>

4. **Scenario 4 — Executive Sales Analytics Dashboard:** Analysts slice and aggregate 50 million historical order lines across regions, quarters, and product categories without slowing down live customer checkouts.
   <details>
   <summary>Instructor Reference Fit (expand after writing your choice)</summary>

   Columnar OLAP / warehouse (**DuckDB** over **Parquet** for lean Python/medium-scale analytics; **Snowflake** or **BigQuery** for large multi-team cloud BI).

   </details>

### 10.3 Capstone rubric (100 points)

| Criterion | Weight |
| --- | :---: |
| Accurate match between workload pattern and database family | 35% |
| Clear reasoning on consistency, ACID/CAP, and scaling limits | 25% |
| Operational, cost, security, and backup/restore considerations | 20% |
| Explicit rejection of poorly matched alternatives | 20% |

---

## 10.4 Next Steps: *Relational Databases with Python*

Now that you understand the full database landscape, you are ready to build real database-backed Python applications step by step:

1. [**SQLite with Python: Relational Database Foundations**](https://github.com/Goliath-Research/SQLite-with-Python) — Normalization (1NF–3NF), SQL querying, indexes, window functions, and `sqlite3` integration.
2. [**PostgreSQL with Python: Advanced Relational Databases**](https://github.com/Goliath-Research/PostgreSQL-with-Python) — PostgreSQL server roles & transactions, **DuckDB 2.0** analytical workflows, **SQLAlchemy 2.0** Core/ORM + Alembic migrations, and MCP servers.
3. [**Exograph with PostgreSQL: Semantic Modeling & MCP**](https://github.com/Goliath-Research/Exograph-with-PostgreSQL) — Declarative domain modeling, row-level authorization boundaries, and MCP tool exposure.
