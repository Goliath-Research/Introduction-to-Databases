import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 1: Data Fundamentals")


@app.cell
def _():
    import json
    import sqlite3

    import marimo as mo

    return json, mo, sqlite3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 1: Data Fundamentals
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Distinguish **structured**, **semi-structured**, and **unstructured** data.
    2. Understand why applications outgrow flat CSV files and spreadsheets.
    3. See how **transactions** and **ACID** guarantees protect data integrity in plain terms.

    All examples in this notebook run offline in memory using obviously synthetic sample data.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.1 Structured, Semi-Structured, and Unstructured Data

    Pick a data shape below to inspect a synthetic example and see how storage engines treat it.
    """)
    return


@app.cell
def _(mo):
    data_shape = mo.ui.dropdown(
        options=[
            "Structured (Tabular)",
            "Semi-Structured (JSON Document)",
            "Unstructured (Text & Binary Payload)",
        ],
        value="Structured (Tabular)",
        label="Inspect a data category",
    )
    data_shape
    return (data_shape,)


@app.cell
def _(data_shape, json, mo):
    _choice = data_shape.value

    if _choice == "Structured (Tabular)":
        _rows = [
            {"device_id": "SENSOR-01", "zone": "LAB-A", "temp_c": 21.4, "status": "OK"},
            {"device_id": "SENSOR-02", "zone": "LAB-B", "temp_c": 22.1, "status": "OK"},
        ]
        _view = mo.vstack([
            mo.callout(
                mo.md("Every row shares the exact same columns and types. Ideal for relational tables."),
                kind="info",
            ),
            mo.ui.table(_rows, selection=None),
        ])
    elif _choice == "Semi-Structured (JSON Document)":
        _doc = {
            "device_id": "SENSOR-01",
            "readings": {"temp_c": 21.4, "humidity_pct": 44},
            "tags": ["calibration-v2", "bench-top"],
            "optional_note": "Battery swapped during scheduled check",
        }
        _view = mo.vstack([
            mo.callout(
                mo.md("Self-describing keys and nested lists/objects; individual records can omit or add optional fields."),
                kind="info",
            ),
            mo.md(f"```json\n{json.dumps(_doc, indent=2)}\n```"),
        ])
    else:
        _text = (
            "Maintenance Log Note [SYNTHETIC]: Bench cooling fan emitted mild vibration "
            "after reboot; attached raw audio waveform (48 kHz WAV, 1.2 MB in object storage)."
        )
        _view = mo.vstack([
            mo.callout(
                mo.md("No fixed row/column schema. Typically stored in object storage with metadata or vector embeddings in a database."),
                kind="info",
            ),
            mo.md(f"> {_text}"),
        ])

    _view
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.2 Why Databases vs. Spreadsheets & Flat Files

    Spreadsheets and CSV exports shine for one-off human inspection, but databases solve five core engineering problems:
    """)
    return


@app.cell
def _(mo):
    _comparison = [
        {
            "Dimension": "Schema & Validation",
            "CSV / Spreadsheet": "Any cell can hold mismatched text or blanks",
            "Database": "Enforces types, NOT NULL, CHECK, and keys",
        },
        {
            "Dimension": "Concurrency",
            "CSV / Spreadsheet": "Last save wins; file corruption risk",
            "Database": "Locks / MVCC coordinate concurrent writers",
        },
        {
            "Dimension": "Lookup Speed",
            "CSV / Spreadsheet": "Must scan full file from top to bottom",
            "Database": "B-tree or hash indexes jump straight to matches",
        },
        {
            "Dimension": "Partial Failure",
            "CSV / Spreadsheet": "Crash mid-write leaves broken output",
            "Database": "Transactions commit all-or-nothing",
        },
        {
            "Dimension": "Security",
            "CSV / Spreadsheet": "All-or-nothing file permissions",
            "Database": "Role-based access per schema, table, or row",
        },
    ]
    mo.ui.table(_comparison, selection=None)
    return


@app.cell(hide_code=True)
def _(mo, sqlite3):
    # Demonstrate schema constraint enforcement in SQLite vs a permissive Python list/CSV
    _db = sqlite3.connect(":memory:")
    _db.execute(
        """
        CREATE TABLE synthetic_ledger (
            account_code TEXT PRIMARY KEY,
            balance_credits INTEGER NOT NULL CHECK (balance_credits >= 0)
        );
        """
    )
    try:
        _db.execute("INSERT INTO synthetic_ledger VALUES ('ACCT-TEST', -50);")
        _constraint_msg = "Unexpectedly allowed negative balance."
    except sqlite3.IntegrityError as _err:
        _constraint_msg = f"Database blocked invalid row automatically: `{_err}`"
    finally:
        _db.close()

    mo.callout(
        mo.md(
            f"**Schema Guardrail Demo:** Trying to insert `-50` into a `CHECK (balance_credits >= 0)` column -> {_constraint_msg}"
        ),
        kind="success",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.3 Transactions and ACID in Plain Terms

    - **Atomicity:** All steps in a transaction succeed together, or all are undone (`ROLLBACK`).
    - **Consistency:** Constraints (`CHECK`, `UNIQUE`, foreign keys) remain valid before and after every transaction.
    - **Isolation:** Concurrent users do not read half-finished changes from another active transaction.
    - **Durability:** Once `COMMIT` finishes, data survives restarts.

    Try transferring credits between two synthetic accounts (`ACCT-ALPHA` starts with `1000`, `ACCT-BETA` starts with `500`). Test what happens when the transfer exceeds `ACCT-ALPHA`'s balance or when a simulated failure interrupts step 2!
    """)
    return


@app.cell
def _(mo):
    transfer_form = mo.ui.dictionary(
        {
            "amount": mo.ui.slider(
                start=100,
                stop=1400,
                step=100,
                value=300,
                label="Transfer credits (ACCT-ALPHA -> ACCT-BETA)",
                show_value=True,
            ),
            "simulate_failure": mo.ui.checkbox(
                value=False,
                label="Simulate a failure after debiting ACCT-ALPHA (before crediting ACCT-BETA)",
            ),
        }
    ).form(submit_button_label="Run Atomic Transfer")
    transfer_form
    return (transfer_form,)


@app.cell
def _(mo, sqlite3, transfer_form):
    _cfg = transfer_form.value or {"amount": 300, "simulate_failure": False}
    _amount = int(_cfg["amount"])
    _fail = bool(_cfg["simulate_failure"])

    _conn = sqlite3.connect(":memory:", isolation_level=None)
    _conn.row_factory = sqlite3.Row
    try:
        _conn.execute(
            """
            CREATE TABLE accounts (
                account_code TEXT PRIMARY KEY,
                balance_credits INTEGER NOT NULL CHECK (balance_credits >= 0)
            );
            """
        )
        _conn.execute("INSERT INTO accounts VALUES ('ACCT-ALPHA', 1000), ('ACCT-BETA', 500);")

        _conn.execute("BEGIN")
        try:
            _conn.execute(
                "UPDATE accounts SET balance_credits = balance_credits - ? WHERE account_code = 'ACCT-ALPHA';",
                (_amount,),
            )
            if _fail:
                raise RuntimeError("Simulated mid-transaction crash before crediting ACCT-BETA")
            _conn.execute(
                "UPDATE accounts SET balance_credits = balance_credits + ? WHERE account_code = 'ACCT-BETA';",
                (_amount,),
            )
            _conn.execute("COMMIT")
            _kind = "success"
            _status = f"**COMMIT succeeded:** Moved `{_amount}` credits atomically. Total across both accounts remains `1500`."
        except (sqlite3.Error, RuntimeError) as _exc:
            _conn.execute("ROLLBACK")
            _kind = "warn"
            _status = (
                f"**ROLLBACK triggered:** `{_exc}`. Neither account changed—atomicity and consistency preserved!"
            )

        _rows = [dict(r) for r in _conn.execute("SELECT * FROM accounts ORDER BY account_code;").fetchall()]
    finally:
        _conn.close()

    mo.vstack([
        mo.callout(mo.md(_status), kind=_kind),
        mo.ui.table(_rows, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### TODO: Optional Deeper Explorations
    - **TODO (Exercise):** Explain why checking `balance >= amount` in Python *before* starting a transaction is unsafe under concurrency without database-level constraints or transactions.
    - **Next Module:** Open `2 - Relational Databases/02_relational_databases.py` for an engine tour and ~2 hours of hands-on read-only SQL.
    """)
    return


if __name__ == "__main__":
    app.run()
