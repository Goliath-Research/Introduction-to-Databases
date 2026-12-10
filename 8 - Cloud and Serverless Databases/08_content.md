# Module 8: Cloud and Serverless Databases

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `08_cloud_and_serverless.py`  
**Estimated Effort:** 0.75 hours

## Overview & Learning Objectives

Once you choose a database paradigm (relational, document, time-series, analytical, or vector), you still have to decide **how to operate and pay for it**. Running PostgreSQL yourself on a virtual machine feels very different from using a managed cloud service or a serverless branching platform.

By the end of this module, you will be able to:
1. Weigh **managed cloud databases** against **self-hosted deployments** across patching, high availability, backups, control, and vendor lock-in.
2. Compare **provisioned vs. serverless cost models** (fixed instance hours vs. scale-to-zero compute, storage, I/O, and cold-start trade-offs).
3. Explain **copy-on-write database branching** in **Neon** and how it transforms CI testing and preview environments.
4. Apply a structured **database decision matrix** across operational, consistency, and cost dimensions.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 8.1 | Managed vs. self-hosted trade-offs |
| 8.2 | Cloud cost models (provisioned vs. serverless) |
| 8.3 | Database branching (`Neon`) |
| 8.4 | Interactive workload & hosting decision matrix |
| 8.5 | Scale & architecture inflection points |


### Notebook Lab Map

The notebook (`08_cloud_and_serverless.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 8.1 | Interactive Hosting & Cost Model Decision Matrix |
| Lab 8.2 | Provisioned vs. Serverless Monthly Cost Break-Even Estimator |
| Lab 8.3 | Summary Decision Matrix |
| Lab 8.4 | Concept Check |

---

## Detailed Section Explanations

### 8.1 Managed vs. self-hosted

- **Self-hosted** (VM, bare metal, or self-managed Kubernetes/Docker): Maximum control over OS tuning, custom extensions, on-prem residency, and zero managed markup—but **you** own backups, failover drills, security patches, disk expansion, and 2 a.m. outages.
- **Managed provisioned** (e.g., AWS RDS, Azure Database for PostgreSQL, Google Cloud SQL): The provider automates OS patching, automated snapshots, and Multi-AZ standby failover while you choose fixed compute/RAM tiers.

### 8.2 Cost models: provisioned vs. serverless

- **Provisioned (always-on):** You pay hourly for reserved vCPU and RAM whether traffic is 10,000 requests/second or zero. Predictable and cost-effective for steady 24/7 production traffic.
- **Serverless (scale-to-zero / elastic):** Compute scales automatically with demand and suspends during idle periods, billing per active compute unit and storage GB. Ideal for intermittent workloads, dev/staging environments, and spiky SaaS apps—with **cold-start latency** and burst-cost limits to watch.

### 8.3 Database branching (`Neon`)

Traditional databases treat staging copies as slow dump-and-restore jobs. **Neon** separates stateless PostgreSQL compute from a copy-on-write page store:
- Creating a branch for a pull request or migration rehearsal completes in seconds without duplicating gigabytes of unchanged pages.
- Each branch gets an isolated database endpoint so developers and CI pipelines test schema changes against realistic data shapes safely, then discard the branch on merge.

---

## 8.5 Scale & Architecture Inflection Points

Most projects do not start at web scale. A clean progression avoids premature infrastructure:
| Stage | Typical Architecture | Trigger to Move Up |
| --- | --- | --- |
| **1. Local / Single-Node** | Embedded **SQLite** (single file, WAL mode) | Multiple concurrent app servers need shared network writes or client/server RBAC |
| **2. Core Production** | Single **Managed PostgreSQL** (multi-model: `JSONB`, `tsvector`, `pgvector`) | Heavy read traffic or regional latency saturates one primary instance |
| **3. Scaled OLTP** | Primary + **Read Replicas**, table partitioning, and **Redis** hot cache | Multi-million-row BI scans slow live customer transactions |
| **4. Analytical / Specialized** | Dedicated **OLAP** (`DuckDB` + `Parquet` / `Snowflake` / `BigQuery`) or specialized time-series/search stores | Workload physically outgrows general-purpose row storage |

**Next Step:** Open `9 - Security, Privacy and Governance/09_security_privacy_and_governance.py` to review access control, backups, and regulatory compliance.
