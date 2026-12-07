import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 10: Database Architecture Capstone")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 10: Capstone — Choosing the Right Database
    **Goliath Research Academy — Introduction to Databases**

    This final module requires **no coding**. Use the interactive decision workbook below to select and justify database architectures for four real-world scenarios, then compare your choices against the instructor reference notes.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 10.1 Scenario Decision Workbook

    Choose a scenario and select your proposed primary architecture:
    """)
    return


@app.cell
def _(mo):
    scenario_pick = mo.ui.dropdown(
        options=[
            "1. E-Commerce Order & Inventory Platform",
            "2. Industrial IoT Sensor Fleet Telemetry",
            "3. Internal AI Knowledge Chatbot (RAG)",
            "4. Executive Sales Analytics Dashboard",
        ],
        value="1. E-Commerce Order & Inventory Platform",
        label="Capstone scenario",
    )
    proposed_engine = mo.ui.dropdown(
        options=[
            "PostgreSQL (Relational ACID)",
            "TimescaleDB / InfluxDB (Time-Series)",
            "pgvector / Pinecone / Milvus (Vector + Metadata)",
            "DuckDB + Parquet / Snowflake / BigQuery (Columnar OLAP)",
            "Redis / DynamoDB (Key-Value)",
            "MongoDB / Azure Cosmos DB (Document)",
            "Neo4j (Graph)",
        ],
        value="PostgreSQL (Relational ACID)",
        label="Your primary engine choice",
    )
    rationale_notes = mo.ui.text_area(
        value="",
        placeholder="Summarize why your choice fits the data shape, consistency needs, query patterns, and security/backup requirements—and name one engine you rejected...",
        label="Your architectural justification",
        full_width=True,
    )
    mo.vstack([scenario_pick, proposed_engine, rationale_notes])
    return proposed_engine, rationale_notes, scenario_pick


@app.cell
def _(mo, proposed_engine, rationale_notes, scenario_pick):
    _guidance = {
        "1. E-Commerce Order & Inventory Platform": {
            "recommended": "PostgreSQL (Relational ACID)",
            "why": (
                "Multi-line orders, foreign keys, exact integer-cent arithmetic, and atomic inventory/status transitions require strict multi-row ACID guarantees. "
                "Pure NoSQL eventual consistency risks overselling stock or orphaned order lines."
            ),
            "ops_security": "Least-privilege app vs. analyst roles, TLS + encryption at rest, PITR backups with tested restores.",
        },
        "2. Industrial IoT Sensor Fleet Telemetry": {
            "recommended": "TimescaleDB / InfluxDB (Time-Series)",
            "why": (
                "Append-heavy timestamped readings benefit from time-chunk partitioning, compression, retention policies, and automatic downsampling rollups. "
                "A bare key-value cache or document store lacks native time-bucket compression and range rollups."
            ),
            "ops_security": "Device token authentication, automated retention drops + cold Parquet export.",
        },
        "3. Internal AI Knowledge Chatbot (RAG)": {
            "recommended": "pgvector / Pinecone / Milvus (Vector + Metadata)",
            "why": (
                "Semantic search matches embeddings via cosine similarity (HNSW/ANN) while metadata filters enforce document-level permissions. "
                "PostgreSQL + pgvector avoids syncing two databases when relational access control already lives in Postgres."
            ),
            "ops_security": "Enforce caller authorization in metadata filters BEFORE returning chunks to the LLM.",
        },
        "4. Executive Sales Analytics Dashboard": {
            "recommended": "DuckDB + Parquet / Snowflake / BigQuery (Columnar OLAP)",
            "why": (
                "Wide multi-million-row GROUP BYs and window rankings belong on columnar storage (projection pushdown + vectorized scans), isolated from live OLTP checkout traffic. "
                "Running heavy full-table scans on a transactional primary degrades customer latency."
            ),
            "ops_security": "Read-only analytical credentials, masked/aggregated views instead of raw PII exports.",
        },
    }

    _sc = scenario_pick.value
    _ref = _guidance[_sc]
    _matched = proposed_engine.value == _ref["recommended"]

    mo.vstack([
        mo.callout(
            mo.md(
                f"**Selected:** `{proposed_engine.value}` for `{_sc}` — "
                + (
                    "Matches the primary reference architecture!"
                    if _matched
                    else f"Compare carefully against the reference fit (`{_ref['recommended']}`)."
                )
            ),
            kind="success" if _matched else "info",
        ),
        mo.md(
            f"**Notes recorded ({len(rationale_notes.value.strip())} chars):** "
            + (rationale_notes.value.strip() or "_Enter your written justification above._")
        ),
        mo.accordion(
            {
                "Instructor Reference Rationale": mo.md(
                    f"- **Recommended Family:** `{_ref['recommended']}`\n"
                    f"- **Why:** {_ref['why']}\n"
                    f"- **Security & Operations:** {_ref['ops_security']}"
                )
            }
        ),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 10.2 Ready for the Hands-On Track?

    Continue to **Relational Databases with Python**:
    1. **Course 1 — `SQLite-with-Python`:** Relational foundations, normalization (1NF–3NF), SQL, B-tree indexes, window functions, and Python integration.
    2. **Course 2 — `PostgreSQL-with-Python`:** Client/server PostgreSQL, **DuckDB 2.0**, **SQLAlchemy 2.0**, Alembic migrations, and MCP servers.
    3. **Course 3 — `Exograph-with-PostgreSQL`:** Semantic modeling, authorization boundaries, and MCP tool exposure.
    """)
    return


if __name__ == "__main__":
    app.run()
