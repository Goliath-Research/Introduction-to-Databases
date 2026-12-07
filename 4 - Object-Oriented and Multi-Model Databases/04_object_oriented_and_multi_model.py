import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 4: Object-Oriented & Multi-Model")


@app.cell
def _():
    import json
    import sqlite3
    from dataclasses import asdict, dataclass

    import marimo as mo

    return asdict, dataclass, json, mo, sqlite3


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
    ## 4.1 Object Graph vs. Relational Tables (Why ORMs Won)

    Application code naturally thinks in nested objects (`SampleOrder` containing a `list[SampleLine]`). An ORM translates that object tree into normalized relational rows—preserving SQL interoperability, multi-language access, and schema governance.
    """)
    return


@app.cell
def _(asdict, dataclass, json, mo, sqlite3):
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
    ## 4.2 Comparing Paradigms & Multi-Model Engines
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
    ---
    ### TODO: Optional Deeper Explorations
    - **TODO:** Compare single-table vs. joined-table inheritance mapping strategies in SQLAlchemy.
    - **Next Module:** Open `5 - Real-Time and Time-Series/05_real_time_and_time_series.py`.
    """)
    return


if __name__ == "__main__":
    app.run()
