# Module 1: Data Fundamentals

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `01_data_fundamentals.py`  
**Estimated Effort:** 1.0 hour

## Overview & Learning Objectives

Before comparing specialized database engines, you need a clear mental model of **data shape**, **why files and spreadsheets break down under real workloads**, and **what guarantees a database provides**.

By the end of this module, you will be able to:
1. Classify data as **structured**, **semi-structured**, or **unstructured** and explain the storage trade-offs of each.
2. Identify the concrete failure modes of CSV files and spreadsheets: data redundancy, missing validation, concurrent overwrite hazards, and sluggish lookup/recovery.
3. Explain **schemas**, **constraints**, and **types** as tools that catch bad data before it corrupts downstream reports.
4. Define **transactions** and the four **ACID** properties (**Atomicity**, **Consistency**, **Isolation**, **Durability**) in plain, non-jargon language.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 1.1 | Structured, semi-structured, and unstructured data |
| 1.2 | Why databases beat flat files and spreadsheets |
| 1.3 | Schemas, types, and integrity constraints |
| 1.4 | Transactions and ACID in plain terms |
| 1.5 | Further exploration: WAL checkpoints and next steps |


### Notebook Lab Map

The notebook (`01_data_fundamentals.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 1.1 | Structured, Semi-Structured, and Unstructured Data |
| Lab 1.2 | Why Databases vs. Spreadsheets & Flat Files |
| Lab 1.3 | Transactions and ACID in Plain Terms |
| Lab 1.4 | Benchmark: CSV Linear Scan vs. Indexed SQLite Lookup |
| Lab 1.5 | Concept Check |

---

## Detailed Section Explanations

### 1.1 Structured, semi-structured, and unstructured data

Not all data fits neatly into rows and columns:

- **Structured data** follows a fixed, predefined schema where every record shares the same columns and data types (for example, a table of SKU codes, quantities, and unit prices in cents). Relational databases excel here because the engine knows the exact column layout ahead of time.
- **Semi-structured data** carries self-describing tags or keys without requiring every record to share identical fields (for example, JSON payloads, API event logs, or configuration trees). One sensor packet might include a `firmware_note` key while another omits it.
- **Unstructured data** has no internal record schema recognizable to a tabular query engine (for example, free-form text notes, audio recordings, PDFs, or camera frames). Databases usually store unstructured artifacts in object storage (like S3-compatible buckets) and keep only metadata or vector embeddings inside a database.

### 1.2 Why databases beat flat files and spreadsheets

Spreadsheets and CSV files are fantastic for quick exploration and sharing small tables, yet they break down quickly as soon as an application grows:

1. **Redundancy and conflicting edits:** Repeating attributes across rows leads to typos and drift when only some rows get updated.
2. **Weak type and constraint enforcement:** A CSV cell happily accepts `"N/A"` in a numeric price column or a negative quantity.
3. **Concurrent writes:** If two processes rewrite a CSV file simultaneously, one overwrites the other's work or leaves a truncated half-written file on disk.
4. **Lookup performance:** Finding one record in a 5-million-row CSV requires scanning line by line; a database uses indexes to jump directly to matching records.
5. **Crash recovery:** A power failure while saving a flat file can corrupt the entire file; a database uses write-ahead logging (WAL) to recover cleanly.

### 1.3 Schemas, types, and integrity constraints

A **schema** is an explicit contract describing what tables exist, what columns they have, and what values are valid. Constraints turn business rules into guarantees enforced by the database engine itself:
- `NOT NULL` rejects missing required values.
- `CHECK (...)` enforces value ranges (such as `balance >= 0` or `quantity > 0`).
- `PRIMARY KEY` and `UNIQUE` prevent accidental duplicate identifiers.

### 1.4 Transactions and ACID in plain terms

A **transaction** groups multiple reads and writes into a single logical unit of work—such as moving credits from `ACCT-ALPHA` to `ACCT-BETA`:

- **Atomicity (All or Nothing):** Either both the debit and the credit succeed, or neither does. A crash halfway through leaves no half-finished transfer.
- **Consistency (Rules Stay Valid):** Every committed transaction moves the database from one valid state to another, respecting all `CHECK`, `UNIQUE`, and foreign-key rules.
- **Isolation (No Messy Interference):** Concurrent transactions do not observe each other's uncommitted, half-finished edits.
- **Durability (Committed Means Saved):** Once the database reports `COMMIT` succeeded, the change survives process restarts or crashes.

---

## 1.5 Further Exploration: WAL Checkpoints & Next Steps

Modern databases like SQLite and PostgreSQL use **Write-Ahead Logging (WAL)** so crashes never leave half-written tables:
1. New changes are appended sequentially to a write-ahead log file before modifying main table pages.
2. Each committed transaction ends with a durable commit record on disk.
3. If power fails mid-operation, startup recovery replays only committed transactions and discards uncommitted ones, then periodic **checkpoints** fold log pages cleanly back into the main database file.

```mermaid
flowchart LR
    tx["Transaction Writes"] --> wal["Append to Write-Ahead Log (WAL)"]
    wal --> commit{"COMMIT Flushed\nto Disk?"}
    commit -- "Yes" --> cp["Checkpoint:\nApply to Main DB Pages"]
    commit -- "No (Crash)" --> rec["Startup Recovery:\nDiscard Uncommitted Entries"]
```

**Next Step:** Open `2 - Relational Databases/02_relational_databases.py` to explore relational tables, keys, engines, and hands-on read-only SQL.
