# Introduction to Databases: Choosing the Right Database

**Institution:** Goliath Research Academy  
**Delivery Format:** Interactive Marimo Reactive Notebooks (`.py`), Module Reference Guides (`*_content.md`), Offline In-Memory SQLite & DuckDB Labs, and Automated Verification  
**Estimated Effort:** ~10.5 hours (8–12 hours across 10 modules)  
**Prerequisites:** Basic computer literacy and familiarity with spreadsheets or files; minimal Python curiosity (no prior SQL, cloud, or database administration experience required)

---

## 1. Course Overview & Pedagogical Philosophy

This 10-module, low-coding practical guide teaches learners how to evaluate, compare, and select the right database paradigm for real engineering and data workloads. Designed as a standalone course—and as an optional gateway before diving deep into the **Relational Databases with Python** track (covering SQLite, PostgreSQL, DuckDB, SQLAlchemy, and Exograph)—learners explore why databases exist beyond spreadsheets and flat files, practice foundational read-only SQL in SQLite, tour the major relational and NoSQL engines, compare transactional (OLTP) and analytical (OLAP) architectures, explore real-time, time-series, vector/AI, and serverless cloud databases, and review security, privacy, and compliance essentials.

```mermaid
flowchart LR
    intro["Introduction to Databases\n(Standalone Practical Guide · ~8–12 hrs)"]
    sqlite["Course 1: SQLite with Python\n(Relational Foundations)"]
    postgres["Course 2: PostgreSQL with Python\n(DuckDB 2.0 & SQLAlchemy 2.0)"]
    exograph["Course 3: Exograph with PostgreSQL\n(Semantic Modeling & MCP)"]
    intro -. "Optional deep dive" .-> sqlite --> postgres --> exograph
```

### Design Principles
1. **Concept-First, Low-Coding Survey:** Every module prioritizes architectural intuition, failure modes, and workload tradeoffs over boilerplate setup.
2. **100% Offline & Zero-Secret Execution:** Every runnable notebook cell uses free, open-source Python packages (`sqlite3`, `duckdb`, `numpy`, `marimo`, and the Python standard library) with small, obviously synthetic sample data—never external services, cloud accounts, or API keys.
3. **Practical Decision Discipline:** Learners finish with a concrete database selection framework applied across four realistic architecture scenarios in the Module 10 Capstone.

---

## 2. Ten-Module Syllabus & Repository Structure

| Module | Directory & Files | Est. Hours | Focus |
| :---: | :--- | :---: | :--- |
| **1** | [`1 - Data Fundamentals/`](1%20-%20Data%20Fundamentals/01_content.md) · `01_data_fundamentals.py` | 1.0 | Structured, semi-structured, and unstructured data; why databases beat flat files (with CSV vs. indexed SQLite benchmark); ACID transactions & concept check |
| **2** | [`2 - Relational Databases/`](2%20-%20Relational%20Databases/02_content.md) · `02_relational_databases.py` | 2.0 | Tables, keys, relationships; tour of Oracle, SQL Server, MySQL/MariaDB, PostgreSQL, SQLite (and Sybase history); ~1.25 hours of read-only SQL in SQLite: nine auto-checked exercises (`SELECT`, `DISTINCT`, filtering, `NULL` logic, `AND`/`OR` precedence, aggregation, `INNER`/`LEFT JOIN`) graded against a hidden second dataset |
| **3** | [`3 - NoSQL Families/`](3%20-%20NoSQL%20Families/03_content.md) · `03_nosql_families.py` | 1.25 | Document (MongoDB, Azure Cosmos DB), key-value (Redis, DynamoDB), wide-column (Cassandra), graph (Neo4j), full-text search (Elasticsearch/OpenSearch/Meilisearch); CAP theorem, quorum calculator (`W + R > N`), and when NoSQL is the wrong fit |
| **4** | [`4 - Object-Oriented and Multi-Model Databases/`](4%20-%20Object-Oriented%20and%20Multi-Model%20Databases/04_content.md) · `04_object_oriented_and_multi_model.py` | 0.75 | Object databases, why ORMs (such as SQLAlchemy) mostly replaced them, polyglot persistence tax, and modern multi-model engines (PostgreSQL and Azure Cosmos DB) |
| **5** | [`5 - Real-Time and Time-Series/`](5%20-%20Real-Time%20and%20Time-Series/05_content.md) · `05_real_time_and_time_series.py` | 1.0 | Firebase Realtime Database, InfluxDB, TimescaleDB; in-memory state, compression, high-cardinality tag pitfalls, and IoT downsampling |
| **6** | [`6 - Analytical Databases/`](6%20-%20Analytical%20Databases/06_content.md) · `06_analytical_databases.py` | 1.0 | OLTP vs. OLAP; columnar storage, data warehouses (DuckDB, Snowflake, BigQuery), Apache Parquet & lakehouse formats, plus CSV vs. Parquet & SQLite vs. DuckDB benchmark |
| **7** | [`7 - Vector Databases for AI/`](7%20-%20Vector%20Databases%20for%20AI/07_content.md) · `07_vector_databases_for_ai.py` | 1.0 | Embeddings, cosine similarity, pgvector, Pinecone, Milvus; pre-filtering vs. post-filtering, hybrid search (BM25 + RRF), and RAG retrieval (offline NumPy simulator) |
| **8** | [`8 - Cloud and Serverless Databases/`](8%20-%20Cloud%20and%20Serverless%20Databases/08_content.md) · `08_cloud_and_serverless.py` | 0.75 | Managed vs. self-hosted trade-offs, provisioned vs. serverless cost break-even estimator, database branching (Neon), scale inflection points, and workload decision matrix |
| **9** | [`9 - Security, Privacy and Governance/`](9%20-%20Security%2C%20Privacy%20and%20Governance/09_content.md) · `09_security_privacy_and_governance.py` | 0.75 | Access control, encryption at rest/in transit, backups, RPO/RTO & restore testing, and compliance overview (HIPAA, FERPA, GDPR, PCI-DSS) |
| **10** | [`10 - Capstone/`](10%20-%20Capstone/10_content.md) · `10_capstone.py` | 1.0 | Independent 4-scenario architecture workbook (e-commerce, IoT sensors, AI chatbot, sales dashboard) with exportable Markdown brief; no coding |

### Repository Layout

```text
Introduction-to-Databases/
├── .gitignore
├── .vscode/
│   └── settings.json
├── LICENSE
├── README.md
├── pyproject.toml
├── tests/
│   └── test_course.py
├── 1 - Data Fundamentals/
│   ├── 01_content.md
│   └── 01_data_fundamentals.py
├── 2 - Relational Databases/
│   ├── 02_content.md
│   └── 02_relational_databases.py
├── 3 - NoSQL Families/
│   ├── 03_content.md
│   └── 03_nosql_families.py
├── 4 - Object-Oriented and Multi-Model Databases/
│   ├── 04_content.md
│   └── 04_object_oriented_and_multi_model.py
├── 5 - Real-Time and Time-Series/
│   ├── 05_content.md
│   └── 05_real_time_and_time_series.py
├── 6 - Analytical Databases/
│   ├── 06_content.md
│   └── 06_analytical_databases.py
├── 7 - Vector Databases for AI/
│   ├── 07_content.md
│   └── 07_vector_databases_for_ai.py
├── 8 - Cloud and Serverless Databases/
│   ├── 08_content.md
│   └── 08_cloud_and_serverless.py
├── 9 - Security, Privacy and Governance/
│   ├── 09_content.md
│   └── 09_security_privacy_and_governance.py
└── 10 - Capstone/
    ├── 10_content.md
    └── 10_capstone.py
```

---

## 3. Assessment & Grading Rubric

| Component | Weight | Deliverable & Evaluation Criteria |
| :--- | :---: | :--- |
| **Interactive Concept Labs & Checks (Modules 1, 3–9)** | **40%** | Completion of interactive Marimo notebook explorations and benchmarks, plus the self-scored concept check at the end of each module (each notebook displays a score out of 2). |
| **Read-Only SQL Lab (Module 2)** | **25%** | Nine SQL exercises (`SELECT`, filtering, `NULL` logic, aggregations, and joins), each auto-checked against the visible sample data and a hidden second dataset so only correct query logic passes. |
| **Capstone Architecture Selection (Module 10)** | **35%** | Written justification of primary engine, supporting store, hosting model, consistency/backup posture, and trade-offs exported via the four-scenario Capstone brief. |

> **How scores are recorded:** The notebooks run locally and do not report results to a server, so there is no automatic gradebook. Learners record their Module 2 pass count and per-module concept-check scores as they go. Instructors running a cohort should collect those scores together with the exported Module 10 Capstone brief, which is the primary graded artifact.

---

## 4. Running the Notebooks

Install dependencies in a Python 3.11+ virtual environment from the repository root, then launch any module notebook with Marimo:

```bash
pip install -e ".[dev]"
marimo edit "1 - Data Fundamentals/01_data_fundamentals.py"
```

To verify notebooks and automated checks from the repository root:

```bash
pytest
marimo check "1 - Data Fundamentals/01_data_fundamentals.py"
```

All notebooks run offline without external databases, accounts, or API keys.

---

## 5. Follow-On Track: *Relational Databases with Python*

**Introduction to Databases** stands on its own and can be cloned and completed independently. Learners who want a deep hands-on specialization in relational databases can continue to the separate [**Relational Databases with Python**](https://github.com/Goliath-Research/Relational-Databases) track (each course repository also stands alone):

1. [SQLite with Python: Relational Database Foundations](https://github.com/Goliath-Research/SQLite-with-Python)
2. [PostgreSQL with Python: Advanced Relational Databases](https://github.com/Goliath-Research/PostgreSQL-with-Python)
3. [Exograph with PostgreSQL: Semantic Modeling & MCP](https://github.com/Goliath-Research/Exograph-with-PostgreSQL)

---

## 6. Institutional & Disclosure Notice

* **Non-Credit / Portfolio Alignment:** Courses offered directly through **Goliath Research Academy** (`academy.goliathresearch.com`) are non-credit professional and technical training modules. Direct college credit, if any, is awarded solely at the discretion of accredited receiving institutions.
