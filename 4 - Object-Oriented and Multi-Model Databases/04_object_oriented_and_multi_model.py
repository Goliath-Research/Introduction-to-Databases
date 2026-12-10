import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 4: Object-Oriented & Multi-Model")


@app.cell
def _():
    import json
    import sqlite3

    import marimo as mo

    return json, mo, sqlite3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 4: Object-Oriented and Multi-Model Databases
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Understand **object databases** and the **object-relational impedance mismatch**.
    2. Explain why **ORMs** (like SQLAlchemy) mostly replaced pure object databases.
    3. See how **PostgreSQL** and **Azure Cosmos DB** act as **multi-model** databases.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 4.1 Object Graph vs. Relational Tables (Why ORMs Won)

    Application code naturally thinks in nested objects (`SampleOrder` containing a `list[SampleLine]`). An ORM translates that object tree into normalized relational rows—preserving SQL interoperability, multi-language access, and schema governance.
    """)
    return


@app.cell
def _(json, mo, sqlite3):
    from dataclasses import asdict, dataclass


    @dataclass
    class SampleLine:
        sku: str
        qty: int
        unit_cents: int

    @dataclass
    class SampleOrder:
        order_id: str
        account_code: str
        lines: list[SampleLine]

    _sample_obj = SampleOrder(
        order_id="ORD-DEMO-1",
        account_code="ACCT-01",
        lines=[
            SampleLine(sku="SKU-A", qty=2, unit_cents=1200),
            SampleLine(sku="SKU-B", qty=1, unit_cents=4500),
        ],
    )

    # Persist the object tree into normalized SQLite tables + an optional JSONB-style metadata column
    _conn = sqlite3.connect(":memory:")
    _conn.row_factory = sqlite3.Row
    try:
        _conn.executescript(
            """
            CREATE TABLE orders (
                order_id TEXT PRIMARY KEY,
                account_code TEXT NOT NULL,
                metadata_json TEXT NOT NULL CHECK (json_valid(metadata_json))
            );
            CREATE TABLE order_lines (
                line_id INTEGER PRIMARY KEY,
                order_id TEXT NOT NULL REFERENCES orders(order_id),
                sku TEXT NOT NULL,
                qty INTEGER NOT NULL,
                unit_cents INTEGER NOT NULL
            );
            """
        )
        _meta = json.dumps({"channel": "web-demo", "flags": ["priority-pack"]})
        _conn.execute(
            "INSERT INTO orders VALUES (?, ?, ?);",
            (_sample_obj.order_id, _sample_obj.account_code, _meta),
        )
        for _idx, _line in enumerate(_sample_obj.lines, start=1):
            _conn.execute(
                "INSERT INTO order_lines VALUES (?, ?, ?, ?, ?);",
                (_idx, _sample_obj.order_id, _line.sku, _line.qty, _line.unit_cents),
            )
        _joined = [
            dict(r)
            for r in _conn.execute(
                """
                SELECT o.order_id,
                       o.account_code,
                       json_extract(o.metadata_json, '$.channel') AS channel,
                       l.sku,
                       l.qty,
                       l.unit_cents
                FROM orders o
                JOIN order_lines l ON l.order_id = o.order_id
                ORDER BY l.line_id;
                """
            ).fetchall()
        ]
    finally:
        _conn.close()

    mo.vstack([
        mo.md("### Python Object Representation"),
        mo.md(f"```json\n{json.dumps(asdict(_sample_obj), indent=2)}\n```"),
        mo.md("### Multi-Model SQL Query (Relational Join + JSON Attribute Extraction)"),
        mo.ui.table(_joined, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 4.2 Comparing Paradigms & Multi-Model Engines
    """)
    return


@app.cell
def _(mo):
    _matrix = [
        {
            "Approach": "Pure Object Database (OODBMS)",
            "Core Idea": "Persist language objects directly on disk",
            "Strength": "Zero mapping code for one language",
            "Why Replaced / Trade-off": "Language lock-in, brittle schema changes, weak ad-hoc BI SQL",
        },
        {
            "Approach": "RDBMS + ORM (e.g., PostgreSQL + SQLAlchemy)",
            "Core Idea": "Normalized tables on disk; ORM maps rows to objects in code",
            "Strength": "ACID, universal SQL tooling, independent schema evolution",
            "Why Replaced / Trade-off": "Small mapping layer needed for complex graphs",
        },
        {
            "Approach": "PostgreSQL (Multi-Model RDBMS)",
            "Core Idea": "Strict relational tables + JSONB + full-text + pgvector + PostGIS",
            "Strength": "Keep transactional core relational while flexing semi-structured/vector needs",
            "Why Replaced / Trade-off": "Single-cluster vertical scaling unless sharded/distributed",
        },
        {
            "Approach": "Azure Cosmos DB (Multi-Model Cloud)",
            "Core Idea": "Distributed partitioned store with NoSQL, MongoDB, Cassandra, Gremlin, Table APIs",
            "Strength": "Global multi-region distribution and choice of data API",
            "Why Replaced / Trade-off": "Provisioned/serverless RU cost modeling & partition key discipline",
        },
    ]
    mo.ui.table(_matrix, selection=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 4.3 The Polyglot Persistence Tax & "Default to PostgreSQL"

    Every additional database engine in your architecture adds **dual-write sync complexity**, separate **backups and access controls**, and extra **operational overhead**.

    | Situation | Recommended Choice | Why |
    | --- | --- | --- |
    | Core relational data + occasional flexible metadata | Single **PostgreSQL** (`tables` + `JSONB`) | Keeps ACID transactions and single backup/restore boundary |
    | Core relational data + moderate semantic/text search | Single **PostgreSQL** (`pgvector` / `tsvector`) | Avoids CDC pipelines and permission drift |
    | Proven hot-path bottleneck (e.g., sub-ms session cache or 100k+ ticks/sec) | Add specialized store (**Redis**, **TimescaleDB/InfluxDB**, or **DuckDB/Parquet**) | Justified when one engine's physical limits are measured |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 4.4 Concept Check
    """)
    return


@app.cell
def _(mo):
    m4_q1 = mo.ui.radio(
        options={
            "Pure OODBMS coupled disk layout tightly to one language's classes and lacked universal SQL/BI reporting": "oodbms_lockin",
            "ORMs eliminated the need for primary keys and foreign keys inside relational tables": "no_keys",
            "Object databases could not store nested objects or collections": "no_nested",
        },
        value=None,
        label="1. Why did RDBMS + ORMs (such as PostgreSQL + SQLAlchemy) largely replace pure object-oriented databases?",
    )
    m4_q2 = mo.ui.radio(
        options={
            "Run MongoDB alongside PostgreSQL right away and write every request to both from the API handler": "dual_write",
            "Store core relational tables and flexible per-item attributes as JSONB inside PostgreSQL first": "pg_jsonb",
            "Store everything in a flat CSV file to avoid schema migrations": "csv",
        },
        value=None,
        label="2. A product catalog needs strict ACID orders plus flexible per-category specs. Which starting design avoids polyglot persistence tax?",
    )
    mo.vstack([m4_q1, m4_q2])
    return m4_q1, m4_q2


@app.cell
def _(m4_q1, m4_q2, mo):
    _checks = []
    if m4_q1.value is None:
        _checks.append(mo.callout(mo.md("**Q1:** Select an answer above."), kind="info"))
    elif m4_q1.value == "oodbms_lockin":
        _checks.append(
            mo.callout(
                mo.md("**Q1 Correct:** Keeping durable relational tables while mapping to code objects via an ORM preserves SQL interoperability and safe schema evolution."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q1 Review:** Pure OODBMS failed mainly due to **language lock-in, fragile class-schema evolution, and weak set-based SQL reporting**."),
                kind="warn",
            )
        )

    if m4_q2.value is None:
        _checks.append(mo.callout(mo.md("**Q2:** Select an answer above."), kind="info"))
    elif m4_q2.value == "pg_jsonb":
        _checks.append(
            mo.callout(
                mo.md("**Q2 Correct:** Multi-model PostgreSQL (`tables + JSONB`) gives you transactional guarantees and flexible attributes without dual-write sync bugs."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q2 Review:** Dual-writing two databases from an API creates drift; starting with **PostgreSQL + JSONB** avoids polyglot sprawl."),
                kind="warn",
            )
        )

    _correct = sum([m4_q1.value == "oodbms_lockin", m4_q2.value == "pg_jsonb"])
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
    - Open `5 - Real-Time and Time-Series/05_real_time_and_time_series.py` to explore real-time sync and time-series engines.
    """)
    return


if __name__ == "__main__":
    app.run()
