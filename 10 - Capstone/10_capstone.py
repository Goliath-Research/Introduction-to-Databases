import marimo

__generated_with = "0.23.9"
app = marimo.App(
    width="medium",
    app_title="Module 10: Database Architecture Capstone",
)


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 10: Capstone — Choosing the Right Database
    **Goliath Research Academy — Introduction to Databases**

    This final module requires **no coding**. Complete all four scenario tabs below (each tab preserves its own answers independently), compare your design against the instructor reference notes, and export your completed Markdown architecture brief at the bottom.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.vstack([
        mo.md("## Database Selection Flowchart"),
        mo.mermaid(
            """
    flowchart TD
    start["Identify Primary Workload"] --> shape{"Core Access Pattern?"}
    shape -- "ACID Transactions & Joins" --> scale{"Single-Node / Embedded?"}
    scale -- "Yes" --> sqlite["SQLite"]
    scale -- "No (Shared Multi-User)" --> pg["PostgreSQL (Multi-Model Default:\\nTables + JSONB + tsvector + pgvector)"]
    shape -- "Timestamped Sensor / Metric Streams" --> ts["TimescaleDB / InfluxDB\\n(+ Cold Parquet Archive)"]
    shape -- "Large-Scale Columnar BI / OLAP" --> olap["DuckDB + Parquet\\n/ Snowflake / BigQuery"]
    shape -- "Sub-ms Cache / Key-Value Lookup" --> kv["Redis / DynamoDB"]
    shape -- "Multi-Hop Graph Traversals" --> graph["Neo4j"]
    shape -- "Semantic / RAG Vector Search" --> vec{"Need Relational RBAC\\nin Same DB?"}
    vec -- "Yes" --> pgvec["PostgreSQL + pgvector"]
    vec -- "No (Billion-Scale / SaaS)" --> vdb["Pinecone / Milvus"]
    """
        ),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 10.1 Four-Scenario Decision Workbook
    """)
    return


@app.cell
def _(mo):
    ENGINE_OPTIONS = [
        "PostgreSQL (Relational ACID)",
        "TimescaleDB / InfluxDB (Time-Series)",
        "pgvector / Pinecone / Milvus (Vector + Metadata)",
        "DuckDB + Parquet / Snowflake / BigQuery (Columnar OLAP)",
        "Redis / DynamoDB (Key-Value)",
        "MongoDB / Azure Cosmos DB (Document)",
        "Neo4j (Graph)",
    ]
    SUPPORTING_OPTIONS = [
        "None (single database avoids polyglot tax)",
        "Redis (ephemeral cache / session state)",
        "Parquet cold archive (object storage)",
        "Elasticsearch / OpenSearch (full-text search)",
        "PostgreSQL (relational metadata & RBAC)",
    ]
    HOSTING_OPTIONS = [
        "Managed Provisioned Cloud (e.g., RDS / Cloud SQL)",
        "Serverless + Branching (e.g., Neon)",
        "Self-Hosted (VM / Containers / On-Prem)",
        "Embedded / In-Process",
    ]

    def _make_scenario_form(default_engine: str, default_hosting: str):
        return mo.ui.dictionary(
            {
                "primary_engine": mo.ui.dropdown(
                    options=ENGINE_OPTIONS,
                    value=default_engine,
                    label="Primary database engine",
                ),
                "supporting_store": mo.ui.dropdown(
                    options=SUPPORTING_OPTIONS,
                    value="None (single database avoids polyglot tax)",
                    label="Supporting store (only if needed)",
                ),
                "hosting_model": mo.ui.dropdown(
                    options=HOSTING_OPTIONS,
                    value=default_hosting,
                    label="Hosting & cost model",
                ),
                "rationale": mo.ui.text_area(
                    value="",
                    placeholder="Justify data shape, consistency/ACID posture, security/backups, and at least one rejected alternative (>= 40 chars)...",
                    label="Written architectural justification",
                    full_width=True,
                ),
            }
        )

    CAPSTONE_SCENARIOS = [
        {
            "key": "1. E-Commerce",
            "title": "1. E-Commerce Order & Inventory Platform",
            "prompt": "Multi-line orders, customer accounts, inventory counts that must never oversell, and strict financial auditability.",
            "recommended": "PostgreSQL (Relational ACID)",
            "why": (
                "Multi-line orders, foreign keys, exact integer-cent arithmetic, and atomic inventory/status transitions require strict multi-row ACID guarantees. "
                "Eventual consistency risks overselling stock or orphaned order lines."
            ),
            "ops_security": "Least-privilege app vs. analyst roles, TLS + encryption at rest, PITR backups with tested restores.",
        },
        {
            "key": "2. IoT Fleet",
            "title": "2. Industrial IoT Sensor Fleet Telemetry",
            "prompt": "Thousands of devices emit temperature, vibration, and power readings every second; dashboards need 5-minute rollups and 1-year retention.",
            "recommended": "TimescaleDB / InfluxDB (Time-Series)",
            "why": (
                "Append-heavy timestamped readings benefit from time-chunk partitioning, compression, retention policies, and automatic downsampling rollups. "
                "A bare key-value cache or document store lacks native time-bucket compression and range rollups."
            ),
            "ops_security": "Device token authentication, bounded tag cardinality, automated retention drops + cold Parquet archival.",
        },
        {
            "key": "3. AI Chatbot (RAG)",
            "title": "3. Internal AI Knowledge Chatbot (RAG)",
            "prompt": "Employees query 100,000 internal technical documents in natural language and must only retrieve documents their role is authorized to read.",
            "recommended": "pgvector / Pinecone / Milvus (Vector + Metadata)",
            "why": (
                "Semantic search matches embeddings via cosine similarity (HNSW/ANN) while metadata pre-filters enforce document-level permissions. "
                "PostgreSQL + pgvector avoids syncing two databases when relational access control already lives in Postgres."
            ),
            "ops_security": "Enforce caller authorization in metadata pre-filters BEFORE returning chunks to the LLM.",
        },
        {
            "key": "4. Sales Analytics",
            "title": "4. Executive Sales Analytics Dashboard",
            "prompt": "Analysts slice and aggregate 50 million historical order lines across regions, quarters, and categories without slowing down live checkouts.",
            "recommended": "DuckDB + Parquet / Snowflake / BigQuery (Columnar OLAP)",
            "why": (
                "Wide multi-million-row GROUP BYs and window rankings belong on columnar storage (projection pushdown + vectorized scans), isolated from live OLTP checkout traffic. "
                "Running heavy full-table scans on a transactional primary degrades customer latency."
            ),
            "ops_security": "Read-only analytical credentials, masked/aggregated views instead of raw PII exports.",
        },
    ]

    scenario_1_form = _make_scenario_form(ENGINE_OPTIONS[0], HOSTING_OPTIONS[0])
    scenario_2_form = _make_scenario_form(ENGINE_OPTIONS[1], HOSTING_OPTIONS[0])
    scenario_3_form = _make_scenario_form(ENGINE_OPTIONS[2], HOSTING_OPTIONS[0])
    scenario_4_form = _make_scenario_form(ENGINE_OPTIONS[3], HOSTING_OPTIONS[3])
    return (
        CAPSTONE_SCENARIOS,
        scenario_1_form,
        scenario_2_form,
        scenario_3_form,
        scenario_4_form,
    )


@app.cell
def _(
    CAPSTONE_SCENARIOS,
    mo,
    scenario_1_form,
    scenario_2_form,
    scenario_3_form,
    scenario_4_form,
):
    _forms = [scenario_1_form, scenario_2_form, scenario_3_form, scenario_4_form]
    _tabs = {}
    for _spec, _form in zip(CAPSTONE_SCENARIOS, _forms):
        _val = _form.value
        _matched = _val["primary_engine"] == _spec["recommended"]
        _rationale_len = len(_val["rationale"].strip())
        _tabs[_spec["key"]] = mo.vstack([
            mo.md(f"### {_spec['title']}\n{_spec['prompt']}"),
            _form,
            mo.callout(
                mo.md(
                    f"**Selected:** `{_val['primary_engine']}` (`{_val['hosting_model']}`) · Justification length: **{_rationale_len}** chars — "
                    + (
                        "Matches the primary reference architecture!"
                        if _matched
                        else f"Compare carefully against the reference fit (`{_spec['recommended']}`)."
                    )
                ),
                kind="success" if _matched else "info",
            ),
            mo.accordion(
                {
                    "Instructor Reference Rationale": mo.md(
                        f"- **Recommended Family:** `{_spec['recommended']}`\n"
                        f"- **Why:** {_spec['why']}\n"
                        f"- **Security & Operations:** {_spec['ops_security']}"
                    )
                }
            ),
        ])

    mo.ui.tabs(_tabs)
    return


@app.cell
def _(
    CAPSTONE_SCENARIOS,
    mo,
    scenario_1_form,
    scenario_2_form,
    scenario_3_form,
    scenario_4_form,
):
    _forms = [scenario_1_form, scenario_2_form, scenario_3_form, scenario_4_form]
    _summary_rows = []
    _brief_lines = ["# Capstone Architecture Brief — Introduction to Databases", ""]
    _completed = 0

    for _spec, _form in zip(CAPSTONE_SCENARIOS, _forms):
        _v = _form.value
        _text = _v["rationale"].strip()
        _ready = len(_text) >= 40
        if _ready:
            _completed += 1
        _summary_rows.append(
            {
                "Scenario": _spec["key"],
                "Primary Engine": _v["primary_engine"],
                "Supporting Store": _v["supporting_store"],
                "Hosting": _v["hosting_model"],
                "Justification": "Complete" if _ready else f"Needs >= 40 chars ({len(_text)})",
            }
        )
        _brief_lines.extend([
            f"## {_spec['title']}",
            f"- **Primary Engine:** {_v['primary_engine']}",
            f"- **Supporting Store:** {_v['supporting_store']}",
            f"- **Hosting Model:** {_v['hosting_model']}",
            f"- **Justification:** {_text or '[Not yet entered]'}",
            "",
        ])

    _brief_md = "\n".join(_brief_lines)
    mo.vstack([
        mo.md("## 10.2 Completion Summary & Exportable Architecture Brief"),
        mo.callout(
            mo.md(f"**Progress:** `{_completed} / 4` scenarios have a complete written justification (>= 40 chars)."),
            kind="success" if _completed == 4 else "info",
        ),
        mo.ui.table(_summary_rows, selection=None),
        mo.accordion({"Exportable Markdown Architecture Brief (copy for submission)": mo.md(f"```markdown\n{_brief_md}\n```")}),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 10.2 Ready for the Hands-On Track?

    Continue to **Relational Databases with Python**:
    1. **Course 1 — `SQLite-with-Python`:** Relational foundations, normalization (1NF–3NF), SQL, B-tree indexes, window functions, and Python integration.
    2. **Course 2 — `PostgreSQL-with-Python`:** Client/server PostgreSQL, **DuckDB 2.0**, **SQLAlchemy 2.0**, Alembic migrations, and MCP servers.
    3. **Course 3 — `Exograph-with-PostgreSQL`:** Semantic modeling, authorization boundaries, and MCP tool exposure.
    """)
    return


if __name__ == "__main__":
    app.run()
