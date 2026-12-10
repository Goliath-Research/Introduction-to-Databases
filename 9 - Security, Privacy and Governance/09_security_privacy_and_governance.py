import marimo

__generated_with = "0.23.9"
app = marimo.App(
    width="medium",
    app_title="Module 9: Security, Privacy & Governance",
)


@app.cell
def _():
    import sqlite3

    import marimo as mo

    return mo, sqlite3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 9: Security, Privacy and Governance
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Apply **least privilege** and **role-based access control (RBAC)**.
    2. Distinguish **encryption in transit** vs. **encryption at rest**, and verify **backup restores**.
    3. Understand database governance requirements under **HIPAA**, **FERPA**, **GDPR**, and **PCI-DSS**.

    All examples below use strictly abstract synthetic placeholder rows (no real or invented personal, student, or patient records).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 9.1 Least-Privilege Role & Column Masking Demo

    Switch roles below to see how an access boundary projects only the columns a caller's job requires:
    """)
    return


@app.cell
def _(mo):
    role_choice = mo.ui.dropdown(
        options=["public_viewer", "analyst_readonly", "compliance_auditor"],
        value="analyst_readonly",
        label="Active caller role",
    )
    role_choice
    return (role_choice,)


@app.cell
def _(mo, role_choice, sqlite3):
    # Abstract synthetic governance placeholders (no realistic PII/PHI/student data)
    _synthetic_records = [
        ("SYNTH-001", "Cohort-Alpha", "Tier-1", "[SYNTH-PROTECTED-ATTR-A]"),
        ("SYNTH-002", "Cohort-Beta", "Tier-2", "[SYNTH-PROTECTED-ATTR-B]"),
        ("SYNTH-003", "Cohort-Alpha", "Tier-1", "[SYNTH-PROTECTED-ATTR-C]"),
    ]

    _conn = sqlite3.connect(":memory:")
    _conn.row_factory = sqlite3.Row
    try:
        _conn.execute(
            """
            CREATE TABLE governance_records (
                record_id TEXT PRIMARY KEY,
                group_label TEXT NOT NULL,
                sensitivity_tier TEXT NOT NULL,
                restricted_payload TEXT NOT NULL
            );
            """
        )
        _conn.executemany("INSERT INTO governance_records VALUES (?, ?, ?, ?);", _synthetic_records)

        _role = role_choice.value
        if _role == "public_viewer":
            _rows = [
                dict(r)
                for r in _conn.execute(
                    "SELECT group_label, COUNT(*) AS record_count FROM governance_records GROUP BY group_label ORDER BY group_label;"
                ).fetchall()
            ]
            _policy_note = "**public_viewer:** Only aggregate group counts allowed; individual IDs and protected fields are hidden."
        elif _role == "analyst_readonly":
            _rows = [
                dict(r)
                for r in _conn.execute(
                    "SELECT record_id, group_label, sensitivity_tier, '***MASKED***' AS restricted_payload FROM governance_records ORDER BY record_id;"
                ).fetchall()
            ]
            _policy_note = "**analyst_readonly:** Can join on synthetic IDs and tiers, while restricted payloads remain masked."
        else:
            _rows = [
                dict(r)
                for r in _conn.execute(
                    "SELECT record_id, group_label, sensitivity_tier, restricted_payload FROM governance_records ORDER BY record_id;"
                ).fetchall()
            ]
            _policy_note = "**compliance_auditor:** Full access granted for audited inspection; every read must be logged."
    finally:
        _conn.close()

    mo.vstack([
        mo.callout(mo.md(_policy_note), kind="info"),
        mo.ui.table(_rows, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 9.2 Online Backup & Restore Integrity Check

    A backup is only trustworthy once restored and checked. Below, SQLite copies a live in-memory database to an independent target connection and runs `PRAGMA integrity_check`:
    """)
    return


@app.cell
def _(mo, sqlite3):
    _src = sqlite3.connect(":memory:")
    _dst = sqlite3.connect(":memory:")
    try:
        _src.execute("CREATE TABLE audit_events (event_id INTEGER PRIMARY KEY, action TEXT NOT NULL);")
        _src.execute("INSERT INTO audit_events VALUES (1, 'POLICY_CHECK'), (2, 'BACKUP_TEST');")
        _src.commit()

        _src.backup(_dst)
        _dst_count = _dst.execute("SELECT COUNT(*) FROM audit_events;").fetchone()[0]
        _integrity = _dst.execute("PRAGMA integrity_check;").fetchone()[0]
    finally:
        _src.close()
        _dst.close()

    mo.callout(
        mo.md(f"**Restore verification passed:** Restored `{_dst_count}` rows; `PRAGMA integrity_check` returned `{_integrity}`."),
        kind="success",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 9.3 Compliance Quick Reference: HIPAA, FERPA, GDPR & PCI-DSS

    | Standard | Protected Scope | Key Database Controls |
    | --- | --- | --- |
    | **HIPAA** | Protected Health Information (PHI) | Encryption in transit (TLS) & at rest, unique credentials, minimum-necessary projection, immutable audit trails, signed BAA with cloud vendor |
    | **FERPA** | Student Education Records | Role authorization ("legitimate educational interest"), directory vs. restricted record separation, export/sharing governance |
    | **GDPR** | EU Personal Data | Data residency, consent tracking, and right-to-erasure across live tables, analytics exports, and backup lifecycles |
    | **PCI-DSS** | Payment Card Data | Tokenization / offloading via payment providers, strict network isolation, key rotation, and access auditing |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 9.4 Concept Check
    """)
    return


@app.cell
def _(mo):
    m9_q1 = mo.ui.radio(
        options={
            "Separate least-privilege roles (migration, app read/write, read-only analyst) with TLS and KMS-managed encryption keys": "least_priv",
            "Share one database superuser password across the web app, BI dashboards, and CI scripts": "superuser",
            "Check database credentials into `.env` inside the Git repository for convenience": "git_secret",
        },
        value=None,
        label="1. Which access-control pattern aligns with the principle of least privilege?",
    )
    m9_q2 = mo.ui.radio(
        options={
            "A backup is verified only after a test restore into an isolated scratch instance passes integrity and row-count checks": "test_restore",
            "A nightly backup cron job returning exit code 0 guarantees full recoverability": "cron_zero",
            "Nightly snapshots guarantee zero data loss (RPO = 0) without WAL archiving": "nightly_rpo",
        },
        value=None,
        label="2. Which statement about database backups and RPO (Recovery Point Objective) is accurate?",
    )
    mo.vstack([m9_q1, m9_q2])
    return m9_q1, m9_q2


@app.cell
def _(m9_q1, m9_q2, mo):
    _checks = []
    if m9_q1.value is None:
        _checks.append(mo.callout(mo.md("**Q1:** Select an answer above."), kind="info"))
    elif m9_q1.value == "least_priv":
        _checks.append(
            mo.callout(
                mo.md("**Q1 Correct:** Separating identities by workload limits blast radius if any single credential is compromised."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q1 Review:** Never share superuser credentials across workloads or commit secrets to Git—use separate least-privilege roles."),
                kind="warn",
            )
        )

    if m9_q2.value is None:
        _checks.append(mo.callout(mo.md("**Q2:** Select an answer above."), kind="info"))
    elif m9_q2.value == "test_restore":
        _checks.append(
            mo.callout(
                mo.md("**Q2 Correct:** An untested backup is not a trustworthy backup—periodic scratch restores confirm integrity and RTO."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q2 Review:** Nightly snapshots leave up to 24h of data at risk (high RPO), and exit-0 cron jobs can still produce unreadable backups without restore testing."),
                kind="warn",
            )
        )

    _correct = sum([m9_q1.value == "least_priv", m9_q2.value == "test_restore"])
    _score = mo.callout(
        mo.md(
            f"**Concept check score: {_correct} / 2**. Record this score for the Module 1, 3–9 "
            "concept-check component of the course rubric (see the README)."
        ),
        kind="success" if _correct == 2 else "neutral",
    )
    mo.vstack([*_checks, _score])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### Next Module
    - Open `10 - Capstone/10_capstone.py` to complete the architecture selection capstone.
    """)
    return


if __name__ == "__main__":
    app.run()
