import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 3: NoSQL Families")


@app.cell
def _():
    import json

    import marimo as mo

    return json, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 3: NoSQL Families
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Compare the four NoSQL families: **Document** (`MongoDB`, `Azure Cosmos DB`), **Key-Value** (`Redis`, `DynamoDB`), **Wide-Column** (`Cassandra`), and **Graph** (`Neo4j`).
    2. Understand the **CAP theorem** and **eventual consistency**.
    3. Recognize when NoSQL is the **wrong** choice compared to a relational engine.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 3.1 Explore the Four NoSQL Data Models Offline

    Every NoSQL family organizes the same underlying domain differently in Python memory. Select a family below to inspect its representation and run a sample lookup.
    """)
    return


@app.cell
def _(mo):
    family_select = mo.ui.dropdown(
        options=[
            "Document (MongoDB / Azure Cosmos DB)",
            "Key-Value (Redis / DynamoDB)",
            "Wide-Column (Cassandra)",
            "Graph (Neo4j)",
        ],
        value="Document (MongoDB / Azure Cosmos DB)",
        label="Select a NoSQL family",
    )
    family_select
    return (family_select,)


@app.cell
def _(family_select, json, mo):
    _choice = family_select.value

    if _choice.startswith("Document"):
        _doc = {
            "_id": "ITEM-CATALOG-900",
            "sku": "SKU-DEMO-10",
            "title": "Sample Environmental Sensor",
            "specs": {"voltage_v": 5, "protocols": ["I2C", "SPI"]},
            "tags": ["lab", "telemetry"],
        }
        _out = mo.vstack([
            mo.callout(
                mo.md("**Document model:** Self-contained JSON/BSON documents. Great when an entire object is read/written together without cross-collection joins."),
                kind="info",
            ),
            mo.md(f"```json\n{json.dumps(_doc, indent=2)}\n```"),
        ])
    elif _choice.startswith("Key-Value"):
        _kv_store = {
            "session:TOK-1042": {"role": "viewer", "ttl_seconds": 900},
            "rate_limit:api_client_7": {"count": 14, "ttl_seconds": 60},
        }
        _out = mo.vstack([
            mo.callout(
                mo.md("**Key-Value model:** O(1) lookup by exact key plus optional TTL expiration (like Redis) or partition/sort keys (like DynamoDB)."),
                kind="info",
            ),
            mo.md(f"```json\n{json.dumps(_kv_store, indent=2)}\n```"),
        ])
    elif _choice.startswith("Wide-Column"):
        _partition = {
            "partition_key": "sensor-lab-01|2026-10-01",
            "clustering_rows_sorted_by_ts": [
                {"ts": "12:00:00Z", "temp_c": 21.4},
                {"ts": "12:01:00Z", "temp_c": 21.5, "alert_flag": True},
                {"ts": "12:02:00Z", "temp_c": 21.3},
            ],
        }
        _out = mo.vstack([
            mo.callout(
                mo.md("**Wide-Column model (Cassandra):** Rows are grouped by partition key and sorted by clustering columns on disk; sparse columns cost nothing when omitted."),
                kind="info",
            ),
            mo.md(f"```json\n{json.dumps(_partition, indent=2)}\n```"),
        ])
    else:
        _graph = {
            "service-gateway": ["service-orders", "service-auth"],
            "service-orders": ["db-postgres-primary", "cache-redis"],
            "service-auth": ["db-postgres-primary"],
            "db-postgres-primary": [],
            "cache-redis": [],
        }

        def _reachable(start: str) -> list[str]:
            seen, stack = [], [start]
            while stack:
                node = stack.pop(0)
                for nxt in _graph.get(node, []):
                    if nxt not in seen:
                        seen.append(nxt)
                        stack.append(nxt)
            return seen

        _deps = _reachable("service-gateway")
        _out = mo.vstack([
            mo.callout(
                mo.md("**Graph model (Neo4j):** Nodes and edges support multi-hop traversal in constant time per hop without expensive multi-way SQL self-joins."),
                kind="info",
            ),
            mo.md(f"Downstream dependencies reachable from `service-gateway`: `{_deps}`"),
            mo.md(f"```json\n{json.dumps(_graph, indent=2)}\n```"),
        ])

    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 3.2 Interactive CAP Theorem & Eventual Consistency Simulator

    Suppose two database replicas (`Node A` and `Node B`) hold `stock_units = 5`. A write updates `Node A` to `stock_units = 4`. Choose a network condition below:
    """)
    return


@app.cell
def _(mo):
    cap_mode = mo.ui.dropdown(
        options=[
            "Healthy Network (Connected)",
            "Network Partition — CP Mode (Consistency First)",
            "Network Partition — AP Mode (Availability First / Eventual Consistency)",
        ],
        value="Healthy Network (Connected)",
        label="Cluster behavior during write/read",
    )
    cap_mode
    return (cap_mode,)


@app.cell
def _(cap_mode, mo):
    _mode = cap_mode.value
    if _mode.startswith("Healthy"):
        _rows = [
            {"Node": "Node A (Primary)", "State": "stock_units = 4", "Client Read": "4 (current)"},
            {"Node": "Node B (Replica)", "State": "stock_units = 4", "Client Read": "4 (synced)"},
        ]
        _note = mo.callout(
            mo.md("When no network partition exists, replication succeeds and both Consistency and Availability hold."),
            kind="success",
        )
    elif "CP Mode" in _mode:
        _rows = [
            {"Node": "Node A (Majority / Quorum)", "State": "stock_units = 4", "Client Read": "4 (if quorum reached)"},
            {"Node": "Node B (Isolated Side)", "State": "stock_units = 5 (stale)", "Client Read": "ERROR: Unavailable (refuses stale read)"},
        ]
        _note = mo.callout(
            mo.md("**CP choice:** The isolated side rejects requests rather than returning stale data. Accuracy wins over uptime during a split."),
            kind="warn",
        )
    else:
        _rows = [
            {"Node": "Node A (Receives Write)", "State": "stock_units = 4", "Client Read": "4"},
            {"Node": "Node B (Isolated Side)", "State": "stock_units = 5 (stale until healed)", "Client Read": "5 (stale, eventually syncs to 4)"},
        ]
        _note = mo.callout(
            mo.md("**AP choice (Eventual Consistency):** Both sides stay writable/readable, risking temporary stale reads or conflicts until the network heals."),
            kind="info",
        )

    mo.vstack([_note, mo.ui.table(_rows, selection=None)])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 3.3 Quorum Consistency Calculator (`W + R > N`)

    In replicated stores (such as Cassandra or Dynamo-style rings), `N` is the replication factor, `W` is how many replicas must acknowledge a write, and `R` is how many replicas are queried on a read. Adjust the sliders below:
    """)
    return


@app.cell
def _(mo):
    q_n = mo.ui.slider(start=3, stop=7, step=2, value=3, label="Replicas (N)", show_value=True)
    q_w = mo.ui.slider(start=1, stop=7, step=1, value=2, label="Write acks (W)", show_value=True)
    q_r = mo.ui.slider(start=1, stop=7, step=1, value=2, label="Read acks (R)", show_value=True)
    mo.hstack([q_n, q_w, q_r], justify="start", gap=2)
    return q_n, q_r, q_w


@app.cell
def _(mo, q_n, q_r, q_w):
    _n = int(q_n.value)
    _w = min(int(q_w.value), _n)
    _r = min(int(q_r.value), _n)
    _strong_overlap = (_w + _r) > _n
    _write_fault_tol = _n - _w
    _read_fault_tol = _n - _r

    _summary = (
        f"**Quorum Overlap Holds (`W + R = {_w + _r} > N = {_n}`):** At least one node in the read set holds the latest acknowledged write. "
        f"Cluster tolerates **{_write_fault_tol}** down node(s) for writes and **{_read_fault_tol}** for reads."
        if _strong_overlap
        else f"**Stale Reads Possible (`W + R = {_w + _r} <= N = {_n}`):** Write and read sets may not overlap, giving eventual consistency with lower latency. "
        f"Cluster tolerates **{_write_fault_tol}** down node(s) for writes and **{_read_fault_tol}** for reads."
    )
    mo.callout(mo.md(_summary), kind="success" if _strong_overlap else "warn")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 3.4 When NoSQL Is the Wrong Choice (and Full-Text Search)

    | Scenario | Why NoSQL Hurts (or What to Use) | Better Fit |
    | --- | --- | --- |
    | Financial ledger or double-entry transfers | Needs multi-row ACID guarantees | Relational (`PostgreSQL`, `SQLite`) |
    | Evolving ad-hoc BI reports across many entities | Lack of declarative `JOIN`s forces app-side stitching | Relational / Analytical (`PostgreSQL`, `DuckDB`) |
    | Highly normalized domain with strict foreign keys | Denormalized copies drift out of sync | Relational |
    | Typo-tolerant faceted catalog or log search | SQL `LIKE '%term%'` and basic KV lookups fall short | Full-Text Search (`Elasticsearch`, `OpenSearch`, `Meilisearch`) or PostgreSQL `tsvector` |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 3.5 Concept Check
    """)
    return


@app.cell
def _(mo):
    m3_q1 = mo.ui.radio(
        options={
            "Graph database (Neo4j) — models multi-hop service/fraud dependencies via direct node-edge pointers": "graph",
            "Key-Value store (Redis) — forces multi-hop traversals to be stitched via repeated app lookups": "kv",
            "Wide-Column store (Cassandra) — requires knowing every traversal query path in one partition key": "wide",
        },
        value=None,
        label="1. Which database family is designed specifically for 5-to-8-hop impact and dependency traversals?",
    )
    m3_q2 = mo.ui.radio(
        options={
            "AP — return the replica's local value so the app stays responsive during a split": "ap",
            "CP — reject reads/writes on the isolated minority side rather than serve stale inventory": "cp",
            "Disable replication completely so partitions cannot occur": "none",
        },
        value=None,
        label="2. During a network partition, a ticket-booking system must never double-sell the last seat. Which CAP posture fits?",
    )
    mo.vstack([m3_q1, m3_q2])
    return m3_q1, m3_q2


@app.cell
def _(m3_q1, m3_q2, mo):
    _checks = []
    if m3_q1.value is None:
        _checks.append(mo.callout(mo.md("**Q1:** Select an answer above."), kind="info"))
    elif m3_q1.value == "graph":
        _checks.append(
            mo.callout(
                mo.md("**Q1 Correct:** Graph engines traverse connected edges directly without multi-way join overhead."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q1 Review:** Multi-hop relationship traversal is the sweet spot of a **Graph database (Neo4j)**."),
                kind="warn",
            )
        )

    if m3_q2.value is None:
        _checks.append(mo.callout(mo.md("**Q2:** Select an answer above."), kind="info"))
    elif m3_q2.value == "cp":
        _checks.append(
            mo.callout(
                mo.md("**Q2 Correct:** Choosing **CP** prioritizes consistency over minority-side availability to prevent double-selling."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q2 Review:** Network partitions happen in distributed systems; preventing stale oversells requires **CP**."),
                kind="warn",
            )
        )

    _correct = sum([m3_q1.value == "graph", m3_q2.value == "cp"])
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
    - Open `4 - Object-Oriented and Multi-Model Databases/04_object_oriented_and_multi_model.py` to explore OODBMS, ORMs, and multi-model databases.
    """)
    return


if __name__ == "__main__":
    app.run()
