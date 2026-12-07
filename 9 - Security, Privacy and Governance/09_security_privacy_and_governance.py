import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 9: Security, Privacy & Governance")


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
    3. Understand database governance requirements under **HIPAA** and **FERPA**.

    All examples below use strictly abstract synthetic placeholder rows (no real or invented personal, student, or patient records).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 9.1 Least-Privilege Role & Column Masking Demo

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
    ## 9.2 Online Backup & Restore Integrity Check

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
    ## 9.3 Compliance Quick Reference: HIPAA & FERPA

    | Standard | Protected Scope | Key Database Controls |
    | --- | --- | --- |
    | **HIPAA** | Protected Health Information (PHI) | Encryption in transit (TLS) & at rest, unique credentials, minimum-necessary projection, immutable audit trails, signed BAA with cloud vendor |
    | **FERPA** | Student Education Records | Role authorization ("legitimate educational interest"), directory vs. restricted record separation, export/sharing governance |

    ---
    ### TODO: Optional Deeper Explorations
    - **TODO:** Draft an incident-recovery checklist defining Recovery Point Objective (RPO) and Recovery Time Objective (RTO).
    - **Next Module:** Open `10 - Capstone/10_capstone.py` to complete the architecture selection capstone.
    """)
    return


if __name__ == "__main__":
    app.run()
