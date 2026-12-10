# Module 5: Real-Time and Time-Series

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `05_real_time_and_time_series.py`  
**Estimated Effort:** 1.0 hour

## Overview & Learning Objectives

IoT sensors, server telemetry, financial ticks, and collaborative live apps produce streams of events where **time ordering** or **instant push updates** matter far more than complex multi-entity transactions.

By the end of this module, you will be able to:
1. Distinguish **real-time state-sync databases** (**Firebase Realtime Database**) from **time-series databases** (**InfluxDB**, **TimescaleDB**).
2. Explain **in-memory** caching/pub-sub versus durable **streaming** event pipelines.
3. Describe why **IoT and telemetry** workloads require append-friendly storage, time-partitioned chunks, **downsampling**, and **retention policies**.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 5.1 | Real-time state sync (`Firebase Realtime Database`) |
| 5.2 | Time-series databases (`InfluxDB`, `TimescaleDB`) |
| 5.3 | In-memory caches and streaming logs |
| 5.4 | Offline IoT telemetry downsampling demo (`NumPy` + `SQLite`) |
| 5.5 | Time-series compression & high-cardinality tag pitfalls |


### Notebook Lab Map

The notebook (`05_real_time_and_time_series.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 5.1 | Interactive Telemetry Downsampling & Spike Detector |
| Lab 5.2 | Real-Time & Time-Series Landscape |
| Lab 5.3 | Concept Check |

---

## Detailed Section Explanations

### 5.1 Real-time state synchronization (`Firebase Realtime Database`)

Unlike traditional request/response databases where clients poll repeatedly for changes, **Firebase Realtime Database** maintains a cloud-hosted JSON tree and pushes state deltas over persistent WebSockets to subscribed mobile/web clients within milliseconds, including local offline buffering.
- **Great for:** Live presence indicators, collaborative cursors, scoreboard state, lightweight chat sync.
- **Limitation:** Flat or deeply nested JSON trees become awkward for complex analytical queries, joins, or strict multi-document constraints.

### 5.2 Time-series databases (`InfluxDB`, `TimescaleDB`)

Time-series workloads share a predictable pattern: millions of timestamped measurements (`timestamp`, `device_id` tag, numeric fields) arrive continuously, are **rarely updated in place**, and are queried across recent time ranges (`WHERE ts >= NOW() - INTERVAL '1 hour'`).
- **InfluxDB:** Purpose-built time-series engine optimized for high-rate ingestion, tag indexing, Flux/SQL querying, and automated retention/downsampling.
- **TimescaleDB:** PostgreSQL extension that partitions time-series tables automatically into time-ordered chunks ("hypertables"), letting teams combine SQL joins with columnar compression and continuous aggregates.

### 5.3 In-memory state and streaming

- **In-memory engines (e.g., Redis):** Hold hot state in RAM for sub-millisecond reads/writes, leaderboards, and pub/sub notifications.
- **Streaming logs:** Durable append-only event feeds decouple high-velocity producers (thousands of sensors) from downstream consumers (alerting rules, time-series writers, cold Parquet archives).

---

## 5.5 Time-Series Compression & High-Cardinality Tag Pitfalls

- **Why time-series compression is so effective:** Monotonic timestamps compress cleanly using **delta-of-delta encoding**, and slowly changing floating-point sensor values compress tightly with XOR/Gorilla-style encoding inside columnar chunks.
- **Watch out for high-cardinality tags:** Tags are indexed in memory for fast filtering (`device_id`, `region`). Putting unbounded values like `request_uuid` or `trace_id` into a tag column causes index cardinality explosions and out-of-memory failures—store high-cardinality IDs as unindexed fields instead.

**Next Step:** Open `6 - Analytical Databases/06_analytical_databases.py` to explore OLTP vs. OLAP and columnar analytics.
