# Module 2: Relational Databases

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `02_relational_databases.py`  
**Estimated Effort:** 2.0 hours (~0.75 hours concepts + ~1.25 hours read-only SQL lab)

## Overview & Learning Objectives

Relational databases have powered software systems for over half a century because **tables, keys, constraints, and declarative SQL** separate *what* answer you want from *how* the storage engine fetches it.

By the end of this module, you will be able to:
1. Explain **tables**, **primary keys**, **foreign keys**, and **1:1**, **1:N**, and **M:N** relationships.
2. Compare the major relational database engines—**Oracle**, **SQL Server**, **MySQL / MariaDB**, **PostgreSQL**, **SQLite**, and **Sybase** as historical context—and identify where each shines.
3. Write confident **read-only SQL** (`SELECT`, `DISTINCT`, `WHERE`, boolean operators, `IN`/`BETWEEN`/`LIKE`, `IS NULL`, `ORDER BY`/`LIMIT`, aggregates, `GROUP BY`/`HAVING`, `INNER JOIN`, and `LEFT JOIN`) in an interactive SQLite environment.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 2.1 | Tables, keys, and relationships (1:1, 1:N, M:N) |
| 2.2 | Tour of major relational engines (Oracle, SQL Server, MySQL/MariaDB, PostgreSQL, SQLite, Sybase) |
| 2.3 | Read-only SQL Lab: Selecting, filtering, sorting, and NULL logic |
| 2.4 | Read-only SQL Lab: Aggregations (`GROUP BY` / `HAVING`) and `JOIN`s |
| 2.5 | Next steps & bridge to *SQLite with Python* |


### Notebook Lab Map

The notebook (`02_relational_databases.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 2.1 | Relational Keys & Schema Overview |
| Lab 2.2 | Tour of Major Relational Engines |
| Lab 2.3 | SQL Lab, Lesson 1: `SELECT`, Expressions, and `DISTINCT` |
| Lab 2.4 | SQL Lab, Lesson 2: `WHERE`, `AND`/`OR`, `IN`, `BETWEEN`, `LIKE`, and `IS NULL` |
| Lab 2.5 | SQL Lab, Lesson 3: Aggregates, `GROUP BY`, and `HAVING` |
| Lab 2.6 | SQL Lab, Lesson 4: `INNER JOIN` vs. `LEFT JOIN` |

---

## Detailed Section Explanations

### 2.1 Tables, keys, and relationships

A relational database models business entities as separate normalized tables linked by keys:
- **Primary Key (PK):** Uniquely identifies every row in a table (`account_id`, `sku`, `order_id`).
- **Foreign Key (FK):** Stores a reference to a parent table's primary key (`orders.account_id -> accounts.account_id`), preventing orphan records.
- **Cardinality:**
  - **One-to-One (`1:1`):** One account has at most one compliance profile row.
  - **One-to-Many (`1:N`):** One account places many orders (`accounts ||--o{ orders`).
  - **Many-to-Many (`M:N`):** Orders contain many items, and items appear in many orders—resolved via a junction table (`order_lines`).

```mermaid
erDiagram
    accounts ||--o{ orders : places
    orders ||--o{ order_lines : contains
    items ||--o{ order_lines : referenced_by
```

### 2.2 Tour of major relational engines

- **SQLite:** Embedded, serverless C library storing an entire database in a single portable file (or `:memory:`). Dominant on mobile phones, browsers, edge devices, and local Python analysis—featured in Course 1 (*SQLite with Python*).
- **PostgreSQL:** Open-source, standards-compliant client/server database known for strict ACID reliability, rich data types (`JSONB`, `TIMESTAMPTZ`, arrays), window functions, and extensibility (`pgvector`, PostGIS, TimescaleDB)—featured in Course 2 (*PostgreSQL with Python*) and Course 3 (*Exograph with PostgreSQL*).
- **MySQL & MariaDB:** Widely deployed open-source client/server RDBMS popular across web applications (LAMP stack, SaaS backends). MariaDB forked from MySQL to stay fully community-governed with additional storage engines.
- **Microsoft SQL Server:** Enterprise relational server deeply integrated with Windows, Azure, .NET, T-SQL, and BI tooling.
- **Oracle Database:** Long-standing enterprise RDBMS powering high-volume mission-critical banking, ERP, and telecommunications systems with deep partitioning and clustering capabilities.
- **Sybase (Historical Lineage):** Pioneered commercial client/server SQL databases in the late 1980s; Microsoft originally licensed Sybase SQL Server code for its first SQL Server release (on OS/2, 1989) and later ported it to Windows NT before the two codebases diverged into Microsoft SQL Server and SAP Sybase ASE.

### 2.3–2.4 Read-only SQL Lab (~1.25 hours)

In `02_relational_databases.py`, every SQL cell runs against a fresh in-memory SQLite database protected by `PRAGMA query_only = ON`, so you can experiment freely without modifying any files. There are **nine auto-checked exercises** across four lessons:

1. **Lesson 1 (`SELECT`, expressions, `DISTINCT`):** Compute a dollars column from integer cents (and avoid integer-division truncation), then remove duplicate values with `DISTINCT`.
2. **Lesson 2 (`WHERE`, `IN`, `BETWEEN`, `LIKE`, `IS NULL`, `AND`/`OR` precedence):** Filter by category and price range, find missing values with `IS NULL` (never `= NULL`) combined with a `LIKE` pattern, and fix a query that mixes `AND` and `OR` without parentheses.
3. **Lesson 3 (`COUNT`, `SUM`, `GROUP BY`, `HAVING`):** Summarize order lines per SKU with deterministic tie-breakers, then separate a row-level `WHERE` filter from a group-level `HAVING` filter.
4. **Lesson 4 (`INNER JOIN` and `LEFT JOIN`):** Attach account names to orders with an `INNER JOIN`, then use a `LEFT JOIN` + `IS NULL` to find items that were never ordered (`SKU-104`) and see accounts with zero orders (`ACCT-04`).

**How grading works:** Each exercise is checked on the sample data you can see **and** on a second hidden dataset with the same schema but different rows. A query passes only when it returns the expected columns and rows on both, so hard-coded answers do not pass. Reference solutions are collected in an **Answer Key** at the end of the notebook rather than next to each exercise.

---

## 2.5 Next Steps & Bridge to *SQLite with Python*

- **Stretch Practice (ungraded):** Use a Common Table Expression (`WITH order_totals AS (...)`) to total each order's lines, then join the result to `orders` and `accounts` to calculate total spend per account. Decide whether `ACCT-04` should appear with `0` or not at all, and pick the join type that does it.
- **Next Step in the Series:** When you finish this survey, **Course 1: *SQLite with Python*** takes you deep into normalization (1NF–3NF), transactions, B-tree indexes, window functions, and Python `sqlite3` application development.
