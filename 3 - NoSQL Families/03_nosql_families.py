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
    ## 3.1 Explore the Four NoSQL Data Models Offline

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
    ## 3.2 Interactive CAP Theorem & Eventual Consistency Simulator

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
    ## 3.3 When NoSQL Is the Wrong Choice

    | Scenario | Why NoSQL Hurts | Better Fit |
    | --- | --- | --- |
    | Financial ledger or double-entry transfers | Needs multi-row ACID guarantees | Relational (`PostgreSQL`, `SQLite`) |
    | Evolving ad-hoc BI reports across many entities | Lack of declarative `JOIN`s forces app-side stitching | Relational / Analytical (`PostgreSQL`, `DuckDB`) |
    | Highly normalized domain with strict foreign keys | Denormalized copies drift out of sync | Relational |

    ---
    ### TODO: Optional Deeper Explorations
    - **TODO:** Compare DynamoDB single-table design patterns against normalized relational tables.
    - **Next Module:** Open `4 - Object-Oriented and Multi-Model Databases/04_object_oriented_and_multi_model.py`.
    """)
    return


if __name__ == "__main__":
    app.run()
