# Module 9: Security, Privacy and Governance

**Course:** Introduction to Databases: Choosing the Right Database — Goliath Research Academy  
**Implementation File:** `09_security_privacy_and_governance.py`  
**Estimated Effort:** 0.75 hours

## Overview & Learning Objectives

Choosing the fastest or cheapest database fails immediately if unauthorized callers can read restricted rows, credentials leak into notebook outputs, or backups cannot be restored during an incident.

By the end of this module, you will be able to:
1. Distinguish **authentication** (who are you?) from **authorization** (what rows/columns/actions may you touch?) and apply the **principle of least privilege**.
2. Explain **encryption in transit (TLS)** versus **encryption at rest** and why key separation matters.
3. Explain **backup strategies** (snapshots, Write-Ahead Log / Point-in-Time Recovery) and why **an untested restore is not a backup**.
4. Summarize the core database implications of **HIPAA**, **FERPA**, **GDPR**, and **PCI-DSS**.

---

## Section Summary

| Section | Topic |
| --- | --- |
| 9.1 | Access control, least privilege, and row/column boundaries |
| 9.2 | Encryption in transit and at rest |
| 9.3 | Backups, RPO/RTO targets, PITR, and restore verification |
| 9.4 | Regulatory overview: HIPAA, FERPA, GDPR, and PCI-DSS |


### Notebook Lab Map

The notebook (`09_security_privacy_and_governance.py`) numbers its hands-on sections as **Labs** so they are not confused with the reading sections above:

| Notebook Section | Lab Topic |
| --- | --- |
| Lab 9.1 | Least-Privilege Role & Column Masking Demo |
| Lab 9.2 | Online Backup & Restore Integrity Check |
| Lab 9.3 | Compliance Quick Reference: HIPAA, FERPA, GDPR & PCI-DSS |
| Lab 9.4 | Concept Check |

---

## Detailed Section Explanations

### 9.1 Access control and least privilege

Never connect application or reporting workloads as a database superuser:
- **Separate identities by job:** A migration role alters schemas; an application role reads/writes permitted operational tables; an analyst role runs `SELECT` only (a pattern enforced throughout *PostgreSQL with Python*).
- **Row- and column-level boundaries:** Operational screens should never return sensitive columns unnecessarily, and multi-tenant APIs must scope rows strictly by verified caller identity (covered deeply via Exograph in Course 3).

### 9.2 Encryption in transit and at rest

- **In transit (TLS):** Protects credentials and query results traveling across networks from eavesdropping or tampering.
- **At rest:** Protects physical disks, snapshots, and WAL archives if drives or backup media are lost—using keys stored separately in a Key Management Service (KMS), never checked into Git.

### 9.3 Backups, RPO/RTO targets, and restore drills

- **RPO (Recovery Point Objective):** Maximum acceptable data loss measured in time (for example, `RPO <= 5 minutes` requires continuous WAL archiving/PITR, not just a nightly dump).
- **RTO (Recovery Time Objective):** Maximum acceptable downtime until the database is restored and serving requests again.
- **Logical dumps (`pg_dump`) vs. physical snapshots + WAL / Point-in-Time Recovery (PITR):** Logical exports capture portable SQL/data; continuous WAL archiving lets operators rewind to a specific second before an accidental `DELETE`.
- **Verification rule:** Regularly restore backups into an isolated scratch instance and verify `PRAGMA integrity_check` (SQLite) or checksums + row counts—never assume a backup succeeded just because the cron job exited zero.

### 9.4 Compliance overview (`HIPAA`, `FERPA`, `GDPR`, `PCI-DSS`)

| Framework | Domain | Core Database & Governance Expectations |
| --- | --- | --- |
| **HIPAA** | Healthcare / Protected Health Information (PHI) | Minimum-necessary access, unique user IDs, audit logging of PHI reads/writes, encryption in transit and at rest, Business Associate Agreements (BAAs) with cloud/DB vendors. |
| **FERPA** | Education / Student Education Records | Clear separation between public directory flags and protected records, access restricted to officials with "legitimate educational interest," strict third-party sharing/consent controls. |
| **GDPR** | EU Personal Data | Explicit legal basis/consent, data residency controls, and **right to erasure** across live tables, analytical warehouses, and backup retention workflows. |
| **PCI-DSS** | Payment Card Data | Isolate/tokenize cardholder data (prefer payment processors over storing raw PANs), strict network segmentation, strong key rotation and access logging. |

---

**Next Step:** Open `10 - Capstone/10_capstone.py` to apply everything across four architecture scenarios.
