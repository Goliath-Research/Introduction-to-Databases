# Module 4: Object-Oriented and Multi-Model Databases

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `04_object_oriented_and_multi_model.py`  
**Estimated Effort:** 0.75 hours

## Overview & Learning Objectives

Developers write applications using objects, classes, and nested lists, while relational databases store flat rows in normalized tables. This module explores how **object-oriented databases** tried to eliminate that gap, why **Object-Relational Mappers (ORMs)** mostly replaced them, and how modern **multi-model databases** combine multiple paradigms cleanly.

By the end of this module, you will be able to:
1. Explain the **object-relational impedance mismatch** (object references vs. foreign keys, inheritance hierarchies, and nested collections).
2. Explain **why ORMs (such as SQLAlchemy in Python) mostly replaced pure object databases** in mainstream engineering.
3. Describe how **PostgreSQL** and **Azure Cosmos DB** act as multi-model engines serving relational, document/JSON, key-value, vector, or graph workloads from one platform.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 4.1 | Object-oriented databases and the impedance mismatch |
| 4.2 | Why ORMs mostly replaced object databases |
| 4.3 | Multi-model databases: PostgreSQL and Azure Cosmos DB |
| 4.4 | The polyglot persistence tax & "Default to PostgreSQL" rule |


### Notebook Lab Map

The notebook (`04_object_oriented_and_multi_model.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 4.1 | Object Graph vs. Relational Tables (Why ORMs Won) |
| Lab 4.2 | Comparing Paradigms & Multi-Model Engines |
| Lab 4.3 | The Polyglot Persistence Tax & "Default to PostgreSQL" |
| Lab 4.4 | Concept Check |

---

## Detailed Section Explanations

### 4.1 Object-oriented databases and the impedance mismatch

In the 1990s and early 2000s, Object-Oriented Database Management Systems (OODBMS, such as ObjectStore and db4o) stored in-memory language objects directly on disk. They aimed to erase the **impedance mismatch**:
- **Nested trees vs. flat tables:** A Python `Order` object holds a list of `OrderLine` objects; relational databases split them across `orders` and `order_lines` linked by foreign keys.
- **Object pointers vs. value keys:** Memory uses pointers; relational tables use primary/foreign key values.
- **Class inheritance vs. normalized tables:** Mapping subclasses to tables requires single-table, class-table, or concrete-table strategies.

### 4.2 Why ORMs mostly replaced object databases

Pure object databases never displaced relational systems because tying disk layout directly to one programming language's class definitions caused major operational problems:
1. **Language lock-in:** A database optimized for Java or C++ class layouts was painful to query from Python, BI dashboards, or ad-hoc SQL tools.
2. **Schema evolution fragility:** Renaming a class field or refactoring inheritance broke persisted object graphs.
3. **Weak declarative reporting:** Traversing pointers object-by-object (`N+1` reads) could not compete with relational query planners executing set-based joins and aggregations.

Instead, teams kept relational engines as the durable source of truth and used **ORMs** (like **SQLAlchemy** in Python, covered in Course 2) to map rows into application objects at runtime while preserving full SQL access for analytics and migrations.

### 4.3 Multi-model databases (`PostgreSQL`, `Azure Cosmos DB`)

Rather than running five separate database servers for slight variations in data shape, modern **multi-model databases** support several paradigms inside one engine:
- **PostgreSQL:** Core ACID relational tables alongside `JSONB` (indexed semi-structured documents), full-text search (`tsvector`), geospatial types (PostGIS), time-series (TimescaleDB), and vectors (`pgvector`).
- **Azure Cosmos DB:** Cloud-native globally distributed engine exposing multiple wire APIs—NoSQL JSON, MongoDB, Cassandra wide-column, Gremlin graph, and Table key-value—over a unified partitioned storage layer.

---

### 4.4 The polyglot persistence tax & "Default to PostgreSQL" rule

Adding a second database engine (for example, running PostgreSQL *plus* MongoDB *plus* a standalone vector store) introduces the **polyglot persistence tax**:
- **Dual-write consistency bugs:** If an API writes to Database A and then crashes before updating Database B, the two stores silently drift unless you maintain an outbox table or Change Data Capture (CDC) pipeline.
- **Operational sprawl:** Every extra database brings its own backups, access controls, monitoring, upgrades, and failure modes.
- **Pragmatic default:** Start with a single multi-model database such as **PostgreSQL** (`JSONB`, `tsvector`, `pgvector`) until a measured scale or latency bottleneck proves a specialized second engine is worth the operational cost.

---

**Track Preview:** Course 2 (*PostgreSQL with Python*) teaches SQLAlchemy 2.0 Core + ORM, and Course 3 (*Exograph with PostgreSQL*) adds declarative semantic modeling over PostgreSQL. Next: `5 - Real-Time and Time-Series/05_real_time_and_time_series.py`.
