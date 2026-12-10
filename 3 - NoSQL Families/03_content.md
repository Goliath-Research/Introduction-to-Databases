# Module 3: NoSQL Families

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `03_nosql_families.py`  
**Estimated Effort:** 1.25 hours

## Overview & Learning Objectives

"NoSQL" does not mean "anti-SQL"—it covers four distinct non-relational data models designed to optimize horizontal scaling, flexible shapes, low-latency key lookups, or graph traversals when rigid relational joins are not the primary bottleneck.

By the end of this module, you will be able to:
1. Distinguish the four major NoSQL families and recognize representative products:
   - **Document:** **MongoDB**, **Azure Cosmos DB**
   - **Key-Value:** **Redis**, **DynamoDB**
   - **Wide-Column:** **Cassandra**
   - **Graph:** **Neo4j**
2. Explain the **CAP theorem** (Consistency, Availability, Partition tolerance) and **eventual consistency** in plain engineering terms.
3. Identify clear warning signs for **when NoSQL is the wrong choice**.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 3.1 | Document databases (MongoDB, Azure Cosmos DB) |
| 3.2 | Key-value stores (Redis, DynamoDB) |
| 3.3 | Wide-column stores (Cassandra) |
| 3.4 | Graph databases (Neo4j) |
| 3.5 | CAP theorem and eventual consistency |
| 3.6 | Full-text search engines (`Elasticsearch`, `OpenSearch`, `Meilisearch` vs. `PostgreSQL`) |
| 3.7 | When NoSQL is the wrong fit & quorum design (`W + R > N`) |


### Notebook Lab Map

The notebook (`03_nosql_families.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 3.1 | Explore the Four NoSQL Data Models Offline |
| Lab 3.2 | Interactive CAP Theorem & Eventual Consistency Simulator |
| Lab 3.3 | Quorum Consistency Calculator (`W + R > N`) |
| Lab 3.4 | When NoSQL Is the Wrong Choice (and Full-Text Search) |
| Lab 3.5 | Concept Check |

---

## Detailed Section Explanations

### 3.1 Document databases (`MongoDB`, `Azure Cosmos DB`)

Document stores persist self-describing JSON/BSON documents grouped into collections. Related sub-items (such as tags, configuration attributes, or line items owned strictly by one parent) can be embedded right inside a single document so a single read returns the whole aggregate without a join.
- **Best fit:** Content catalogs, user profiles/settings, event payloads with evolving optional attributes.
- **Pitfall:** Embedding data that is updated independently across many documents creates update anomalies similar to flat files.

### 3.2 Key-value stores (`Redis`, `DynamoDB`)

Key-value stores behave like a distributed hash map: you look up an opaque value (or structured item in **DynamoDB**) by an exact primary key in single-digit milliseconds.
- **Redis** runs primarily in memory with optional persistence, data structures (hashes, sorted sets), and Time-To-Live (TTL) expiration—ideal for session tokens, rate limiters, and hot caches.
- **Amazon DynamoDB** is a fully managed serverless key-value and document engine offering predictable latency at massive scale when access patterns are designed upfront around partition keys and sort keys.

### 3.3 Wide-column stores (`Cassandra`)

Wide-column engines like **Apache Cassandra** store rows partitioned across a ring of nodes using a **partition key** plus optional **clustering columns** that sort records physically on disk within each partition.
- **Best fit:** Write-heavy append logs, time-ordered device telemetry, distributed multi-datacenter availability with no single point of failure.
- **Trade-off:** You model tables strictly around known queries (`SELECT ... WHERE partition_key = ?`). Ad-hoc filtering across unindexed columns is slow or disallowed.

### 3.4 Graph databases (`Neo4j`)

Graph databases store **nodes** (entities) and **directed typed edges** (relationships) as first-class physical pointers ("index-free adjacency").
- **Best fit:** Multi-hop network dependencies, fraud rings, recommendation paths, dependency graphs ("find every downstream service affected if node X fails").
- **Why SQL struggles on deep hops:** Self-joining a relational table 5–8 hops deep becomes verbose and expensive compared to graph pointer traversal.

### 3.5 CAP theorem and eventual consistency

In a distributed cluster spanning multiple servers, network **Partitions (`P`)** eventually happen. During a partition, a distributed database must trade off:
- **Consistency (`C`):** Every read returns the most recent write or fails with an error (CP systems refuse potentially stale reads during a split).
- **Availability (`A`):** Every healthy node answers every request, even if its replica hasn't received the newest write from the other side of the split (AP systems favor availability and reconcile later via **eventual consistency**).

In normal non-partitioned operation, the **PACELC** lens adds a practical insight: systems also trade **Latency (`L`)** versus **Consistency (`C`)** depending on whether replicas acknowledge writes synchronously or asynchronously.

### 3.6 Full-text search engines (`Elasticsearch`, `OpenSearch`, `Meilisearch` vs. `PostgreSQL`)

When users search product catalogs, support tickets, or logs with typos, stemming, synonyms, and relevance ranking, plain SQL `LIKE '%term%'` scans fail to scale and score poorly:
- **PostgreSQL full-text search (`tsvector` + GIN index):** Handles moderate search workloads right inside your primary ACID database without extra infrastructure.
- **Dedicated search engines (`Elasticsearch`, `OpenSearch`, `Meilisearch`):** Build inverted indexes for faceted filtering, typo tolerance, BM25 relevance scoring, and high-throughput log analytics—at the operational cost of keeping search indexes synced with your primary database.

### 3.7 When NoSQL is the wrong fit & quorum design (`W + R > N`)

Choosing NoSQL for hype creates real pain when the workload actually needs:
- **Multi-table ACID invariants** (financial ledgers, inventory reservations, double-entry accounting).
- **Unknown future reporting queries** (BI teams wanting arbitrary `GROUP BY`, `JOIN`, and ad-hoc filters).
- **Strict schema governance** across highly interconnected entities where duplication causes subtle bugs.

In leaderless/quorum-replicated stores (such as Cassandra or Dynamo-style clusters with `N` replicas), setting write acknowledgments `W` and read replicas `R` such that **`W + R > N`** ensures at least one overlapping node holds the newest write, trading higher latency for stronger read freshness.

---

**Next Step:** Open `4 - Object-Oriented and Multi-Model Databases/04_object_oriented_and_multi_model.py` to explore OODBMS history, ORMs, and multi-model engines.
