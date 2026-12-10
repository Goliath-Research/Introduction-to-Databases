import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium", app_title="Module 1: Data Fundamentals")


@app.cell
def _():
    import json
    import sqlite3
    from time import perf_counter

    import marimo as mo

    return json, mo, perf_counter, sqlite3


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
    ## Lab 1.1 Structured, Semi-Structured, and Unstructured Data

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
    ## Lab 1.2 Why Databases vs. Spreadsheets & Flat Files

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
    ## Lab 1.3 Transactions and ACID in Plain Terms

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
    _raw_amount = _cfg["amount"]
    _amount = int(_raw_amount) if isinstance(_raw_amount, (int, float)) else 300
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
    mo.vstack([
        mo.md("### How Durability Works: Write-Ahead Logging (WAL)"),
        mo.mermaid(
            """
    flowchart LR
    tx["Transaction Writes"] --> wal["Append to Write-Ahead Log (WAL)"]
    wal --> commit{"COMMIT Flushed\\nto Disk?"}
    commit -- "Yes" --> cp["Checkpoint:\\nApply to Main DB Pages"]
    commit -- "No (Crash)" --> rec["Startup Recovery:\\nDiscard Uncommitted Entries"]
    """
        ),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 1.4 Benchmark: CSV Linear Scan vs. Indexed SQLite Lookup

    Flat CSV files require scanning row by row until a match is found. Databases maintain **B-tree indexes** that jump straight to matching keys in logarithmic time. Pick a synthetic dataset size below to time looking up a record near the end of the dataset:
    """)
    return


@app.cell
def _(mo):
    lookup_rows = mo.ui.dropdown(
        options={"10,000 rows": 10_000, "50,000 rows": 50_000, "100,000 rows": 100_000},
        value="50,000 rows",
        label="Synthetic dataset size",
    )
    lookup_rows
    return (lookup_rows,)


@app.cell
def _(lookup_rows, mo, perf_counter, sqlite3):
    _n = int(lookup_rows.value)
    _target_key = f"ITEM-{_n - 1:06d}"

    # 1. In-memory CSV-style row list (linear scan)
    _csv_lines = [f"ITEM-{i:06d},Category-{i % 5},{100 + (i % 50)}" for i in range(_n)]
    _runs = 7  # repeat each lookup and report the median, since single sub-millisecond timings are noisy

    def _csv_scan():
        for _line in _csv_lines:
            _parts = _line.split(",")
            if _parts[0] == _target_key:
                return _parts
        return None

    _csv_times = []
    for _ in range(_runs):
        _t0 = perf_counter()
        _csv_match = _csv_scan()
        _csv_times.append((perf_counter() - _t0) * 1000.0)
    _csv_ms = sorted(_csv_times)[_runs // 2]

    # 2. Indexed SQLite table (B-tree PRIMARY KEY lookup)
    _idx_conn = sqlite3.connect(":memory:")
    try:
        _idx_conn.execute(
            "CREATE TABLE items_bench (sku TEXT PRIMARY KEY, category TEXT NOT NULL, price_cents INTEGER NOT NULL);"
        )
        _idx_conn.executemany(
            "INSERT INTO items_bench VALUES (?, ?, ?);",
            ((f"ITEM-{i:06d}", f"Category-{i % 5}", 100 + (i % 50)) for i in range(_n)),
        )
        _db_times = []
        for _ in range(_runs):
            _t1 = perf_counter()
            _db_match = _idx_conn.execute(
                "SELECT sku, category, price_cents FROM items_bench WHERE sku = ?;",
                (_target_key,),
            ).fetchone()
            _db_times.append((perf_counter() - _t1) * 1000.0)
        _db_ms = sorted(_db_times)[_runs // 2]
    finally:
        _idx_conn.close()

    _rows = [
        {
            "Method": "CSV Linear Scan (split + compare)",
            "Target Found": str(_csv_match is not None),
            "Median Lookup Time (ms)": round(_csv_ms, 4),
        },
        {
            "Method": "SQLite B-Tree Primary Key Index",
            "Target Found": str(_db_match is not None),
            "Median Lookup Time (ms)": round(_db_ms, 4),
        },
    ]
    if _db_ms < _csv_ms:
        _verdict = f"The indexed lookup was ~**{_csv_ms / max(_db_ms, 1e-6):.1f}x** faster on this run."
        _kind = "success"
    else:
        _verdict = (
            "The linear scan was not slower on this run. At small sizes, fixed per-query overhead can dominate; "
            "try a larger dataset and the gap should open up as scan time grows with row count."
        )
        _kind = "info"
    mo.vstack([
        mo.callout(
            mo.md(
                f"Searched **{_n:,} synthetic records** for `{_target_key}` ({_runs} runs each, median shown): "
                f"indexed SQLite **{_db_ms:.4f} ms** vs. linear CSV scan **{_csv_ms:.4f} ms**. {_verdict} "
                "Timing excludes the one-time cost of loading the table and building the index."
            ),
            kind=_kind,
        ),
        mo.ui.table(_rows, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 1.5 Concept Check

    Test your understanding of Module 1 before moving on:
    """)
    return


@app.cell
def _(mo):
    m1_q1 = mo.ui.radio(
        options={
            "Last writer silently overwrites the other process's edits or corrupts the file": "corrupt",
            "The OS automatically merges conflicting CSV rows using ACID isolation": "os_merge",
            "CSV files automatically enforce CHECK constraints on concurrent edits": "csv_check",
        },
        value=None,
        label="1. What happens when two application processes rewrite the same shared CSV file concurrently?",
    )
    m1_q2 = mo.ui.radio(
        options={
            "Isolation — readers see uncommitted balances mid-transfer": "isolation",
            "Atomicity — both debit and credit succeed together, or neither persists": "atomicity",
            "Durability — data is compressed on disk using columnar encoding": "durability",
        },
        value=None,
        label="2. Which ACID property guarantees that a failed credit-transfer step leaves both accounts unchanged?",
    )
    mo.vstack([m1_q1, m1_q2])
    return m1_q1, m1_q2


@app.cell
def _(m1_q1, m1_q2, mo):
    _feedback = []
    if m1_q1.value is None:
        _feedback.append(mo.callout(mo.md("**Q1:** Select an answer above."), kind="info"))
    elif m1_q1.value == "corrupt":
        _feedback.append(
            mo.callout(
                mo.md("**Q1 Correct:** Flat files lack concurrency control, so simultaneous rewrites overwrite or truncate data."),
                kind="success",
            )
        )
    else:
        _feedback.append(
            mo.callout(
                mo.md("**Q1 Review:** Operating systems do not merge CSV rows or enforce SQL constraints—without a database, concurrent writers clobber or corrupt files."),
                kind="warn",
            )
        )

    if m1_q2.value is None:
        _feedback.append(mo.callout(mo.md("**Q2:** Select an answer above."), kind="info"))
    elif m1_q2.value == "atomicity":
        _feedback.append(
            mo.callout(
                mo.md("**Q2 Correct:** Atomicity ensures all operations in a transaction commit together or roll back together."),
                kind="success",
            )
        )
    else:
        _feedback.append(
            mo.callout(
                mo.md("**Q2 Review:** Rolling back a partial failure so neither debit nor credit persists is **Atomicity**."),
                kind="warn",
            )
        )

    _correct = sum([m1_q1.value == "corrupt", m1_q2.value == "atomicity"])
    _score = mo.callout(
        mo.md(
            f"**Concept check score: {_correct} / 2**. Record this score for the Module 1, 3–9 "
            "concept-check component of the course rubric (see the README)."
        ),
        kind="success" if _correct == 2 else "neutral",
    )
    mo.vstack([*_feedback, _score])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### Further Exploration & Next Module
    - **Practice Idea:** Try raising the transfer slider to `1100` (or higher) in Section 1.3 and observe how `CHECK (balance_credits >= 0)` rejects the update before `COMMIT` can happen.
    - **Next Module:** Open `2 - Relational Databases/02_relational_databases.py` for an engine tour and hands-on read-only SQL.
    """)
    return


if __name__ == "__main__":
    app.run()
