# Module 6: Analytical Databases

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `06_analytical_databases.py`  
**Estimated Effort:** 1.0 hour

## Overview & Learning Objectives

Operational databases are tuned to look up or update one order at a time (**OLTP**). Analytical engines are tuned to scan millions of rows across a handful of columns for reporting and machine learning (**OLAP**). Mixing heavy analytical queries onto a busy transactional database slows customer checkouts down—so teams separate them.

By the end of this module, you will be able to:
1. Contrast **OLTP** (row-oriented transactional systems) against **OLAP** (columnar analytical systems).
2. Explain why **columnar storage** and formats like **Apache Parquet** compress dramatically better and scan fewer bytes for aggregations.
3. Compare **DuckDB** (embedded in-process OLAP), **Snowflake**, and **BigQuery** (cloud data warehouses).

---

## Section Summary

| Section | Topic |
| --- | --- |
| 6.1 | OLTP vs. OLAP workloads |
| 6.2 | Row storage vs. columnar storage and Apache Parquet |
| 6.3 | Analytical engines: DuckDB, Snowflake, BigQuery |
| 6.4 | Offline DuckDB + Parquet runnable demonstration |
| 6.5 | Lakehouse formats (`Apache Iceberg`, `Delta Lake`) & track preview |


### Notebook Lab Map

The notebook (`06_analytical_databases.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 6.1 | Offline Benchmark: CSV vs. Parquet Size & SQLite (Row) vs. DuckDB (Columnar) |
| Lab 6.2 | OLTP vs. OLAP & Cloud Warehouse Landscape |
| Lab 6.3 | Concept Check |

---

## Detailed Section Explanations

### 6.1 OLTP vs. OLAP

| Dimension | OLTP (Online Transaction Processing) | OLAP (Online Analytical Processing) |
| --- | --- | --- |
| Typical Query | Point lookup or short insert/update (`WHERE order_id = ?`) | Wide scan + `GROUP BY` + `SUM` / window functions |
| Storage Layout | **Row-oriented** (fast single-row writes) | **Columnar** (fast single-column scans + vectorized CPU execution) |
| Concurrency | Thousands of tiny concurrent transactions | Fewer, heavier analytical queries |
| Examples | PostgreSQL, SQLite, MySQL, Oracle, SQL Server | DuckDB, Snowflake, BigQuery |

### 6.2 Columnar storage and Apache Parquet

In a row store, reading `SUM(amount_cents)` from a 40-column table still drags all 40 columns off disk into memory pages. In a **columnar store** or **Apache Parquet** file, every column is stored contiguously:
- Queries touching only 2 of 40 columns skip the other 38 columns completely (**projection pushdown**).
- Homogeneous data in one column (like repeated category strings or monotonic dates) compresses with dictionary and run-length encoding.
- Row-group min/max statistics allow skipping whole blocks (**predicate pushdown**).

### 6.3 Analytical engines (`DuckDB`, `Snowflake`, `BigQuery`)

- **DuckDB:** An in-process analytical SQL database ("the SQLite of analytics") that runs directly inside Python, queries Parquet/CSV/Arrow zero-copy, and powers Stage B of *PostgreSQL with Python*.
- **Snowflake:** Cloud data warehouse separating elastic compute virtual warehouses from centralized cloud object storage.
- **Google BigQuery:** Serverless petabyte-scale cloud data warehouse charging per bytes scanned or reserved compute slots.

---

## 6.5 Lakehouse Formats & Track Preview

- **Lakehouse table formats (`Apache Iceberg`, `Delta Lake`):** Plain Parquet files in object storage (such as S3 or Cloudflare R2) are immutable. Lakehouse formats add an ACID metadata/snapshot layer on top of Parquet files so multiple engines (`DuckDB`, Spark, Snowflake, BigQuery) can query consistent snapshots, support time travel, and evolve schemas safely.
- **Track Preview:** Course 2 (*PostgreSQL with Python*, Modules 4–6) demonstrates DuckDB 2.0 querying PostgreSQL and exporting Parquet/Arrow reports. Next: `7 - Vector Databases for AI/07_vector_databases_for_ai.py`.
