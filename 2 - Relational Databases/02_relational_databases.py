import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 2: Relational Databases")


@app.cell
def _():
    import sqlite3

    import marimo as mo

    return mo, sqlite3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 2: Relational Databases
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Understand **tables**, **primary keys**, **foreign keys**, and **1:1 / 1:N / M:N** relationships.
    2. Tour major RDBMS engines: **Oracle**, **SQL Server**, **MySQL / MariaDB**, **PostgreSQL**, **SQLite**, and **Sybase** (history).
    3. Complete ~1.25 hours of hands-on **read-only SQL** (`SELECT`, filtering, aggregates, `INNER JOIN`, and `LEFT JOIN`) in SQLite.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.1 Relational Keys & Schema Overview

    Our synthetic mini-store dataset uses four normalized tables with obviously synthetic identifiers:
    - `accounts` (`account_id` PK)
    - `items` (`sku` PK)
    - `orders` (`order_id` PK, `account_id` FK -> `accounts`)
    - `order_lines` (`line_id` PK, `order_id` FK -> `orders`, `sku` FK -> `items`)

    Notice `ACCT-04` has zero orders and `SKU-104` has zero order lines—deliberately included so you can observe how `INNER JOIN` and `LEFT JOIN` differ!
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.mermaid(
        """
erDiagram
    accounts ||--o{ orders : places
    orders ||--o{ order_lines : contains
    items ||--o{ order_lines : ordered_in
"""
    )
    return


@app.cell
def _(sqlite3):
    def run_readonly_sql(sql: str):
        with sqlite3.connect(":memory:") as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.executescript(
                """
                CREATE TABLE accounts (
                    account_id TEXT PRIMARY KEY,
                    org_label TEXT NOT NULL,
                    region TEXT NOT NULL,
                    tier TEXT NOT NULL
                );
                CREATE TABLE items (
                    sku TEXT PRIMARY KEY,
                    item_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    list_price_cents INTEGER NOT NULL CHECK (list_price_cents >= 0)
                );
                CREATE TABLE orders (
                    order_id TEXT PRIMARY KEY,
                    account_id TEXT NOT NULL REFERENCES accounts(account_id),
                    ordered_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    notes TEXT
                );
                CREATE TABLE order_lines (
                    line_id INTEGER PRIMARY KEY,
                    order_id TEXT NOT NULL REFERENCES orders(order_id),
                    sku TEXT NOT NULL REFERENCES items(sku),
                    quantity INTEGER NOT NULL CHECK (quantity > 0),
                    unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0)
                );

                INSERT INTO accounts VALUES
                    ('ACCT-01', 'Sample Retail Co', 'East', 'Standard'),
                    ('ACCT-02', 'Demo Workshop LLC', 'West', 'Priority'),
                    ('ACCT-03', 'Test Studio Org', 'Central', 'Standard'),
                    ('ACCT-04', 'Sandbox Partner', 'East', 'Trial');

                INSERT INTO items VALUES
                    ('SKU-101', 'Demo USB-C Cable', 'Accessories', 1500),
                    ('SKU-102', 'Sample NVMe Drive 1TB', 'Storage', 8900),
                    ('SKU-103', 'Lab Cooling Fan', 'Cooling', 2400),
                    ('SKU-104', 'Prototype Mount Bracket', 'Hardware', 3200);

                INSERT INTO orders VALUES
                    ('ORD-101', 'ACCT-01', '2026-10-01', 'SHIPPED', 'Standard parcel'),
                    ('ORD-102', 'ACCT-01', '2026-10-05', 'PAID', NULL),
                    ('ORD-103', 'ACCT-02', '2026-10-06', 'DELIVERED', 'Priority bench delivery'),
                    ('ORD-104', 'ACCT-03', '2026-10-09', 'PENDING', NULL);

                INSERT INTO order_lines VALUES
                    (1, 'ORD-101', 'SKU-101', 2, 1500),
                    (2, 'ORD-101', 'SKU-102', 1, 8900),
                    (3, 'ORD-102', 'SKU-103', 3, 2400),
                    (4, 'ORD-103', 'SKU-102', 2, 8500),
                    (5, 'ORD-104', 'SKU-101', 1, 1500);
                """
            )
            conn.commit()
            conn.execute("PRAGMA query_only = ON;")
            try:
                cursor = conn.execute(sql)
            except sqlite3.Error as exc:
                raise ValueError(str(exc)) from exc
            if cursor.description is None:
                raise ValueError("Only read-only SELECT queries are permitted in this module.")
            cols = [d[0] for d in cursor.description]
            rows = [dict(r) for r in cursor.fetchmany(201)]
            return cols, rows[:200], len(rows) > 200

    REFERENCE_SOLUTIONS = {
        "lesson_1": (
            "SELECT sku, item_name, ROUND(list_price_cents / 100.0, 2) AS list_price_dollars\n"
            "FROM items\n"
            "ORDER BY sku;"
        ),
        "lesson_2": (
            "SELECT sku, item_name, category, list_price_cents\n"
            "FROM items\n"
            "WHERE category IN ('Storage', 'Cooling')\n"
            "  AND list_price_cents BETWEEN 2000 AND 9000\n"
            "ORDER BY list_price_cents DESC;"
        ),
        "lesson_3": (
            "SELECT sku,\n"
            "       COUNT(*) AS line_count,\n"
            "       SUM(quantity) AS total_units,\n"
            "       SUM(quantity * unit_price_cents) AS total_cents\n"
            "FROM order_lines\n"
            "GROUP BY sku\n"
            "HAVING SUM(quantity) >= 2\n"
            "ORDER BY total_cents DESC, sku ASC;"
        ),
        "lesson_4": (
            "SELECT i.sku, i.item_name\n"
            "FROM items AS i\n"
            "LEFT JOIN order_lines AS l ON l.sku = i.sku\n"
            "WHERE l.line_id IS NULL\n"
            "ORDER BY i.sku;"
        ),
    }

    def check_sql_exercise(exercise_id: str, sql: str) -> tuple[bool, str]:
        """Validate a student's read-only SQL query against the lesson reference output."""
        if exercise_id not in REFERENCE_SOLUTIONS:
            return False, f"Unknown exercise id: {exercise_id}"
        try:
            cols, rows, _ = run_readonly_sql(sql)
        except ValueError as exc:
            return False, f"SQL Error: {exc}"
        exp_cols, exp_rows, _ = run_readonly_sql(REFERENCE_SOLUTIONS[exercise_id])
        if cols != exp_cols:
            return False, f"Expected columns {exp_cols}, got {cols}."
        if rows != exp_rows:
            return (
                False,
                f"Query ran, but returned {len(rows)} row(s) that do not match the expected result ({len(exp_rows)} expected).",
            )
        return True, f"Passed! Returned {len(rows)} matching row(s) with columns {cols}."

    return REFERENCE_SOLUTIONS, check_sql_exercise, run_readonly_sql


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.2 Tour of Major Relational Engines
    """)
    return


@app.cell
def _(mo):
    _engines = [
        {
            "Engine": "SQLite",
            "Architecture": "Embedded library (single file)",
            "Notable Strengths": "Zero admin, ubiquitous, ideal for local apps & edge storage",
            "Typical Fit": "Desktop/mobile apps, embedded analytics, prototyping",
        },
        {
            "Engine": "PostgreSQL",
            "Architecture": "Client/server (open source)",
            "Notable Strengths": "Strict SQL standards, MVCC, JSONB, extensions (pgvector, PostGIS)",
            "Typical Fit": "General-purpose OLTP backends, geospatial, multi-model apps",
        },
        {
            "Engine": "MySQL / MariaDB",
            "Architecture": "Client/server (open source)",
            "Notable Strengths": "Fast simple reads, wide hosting ecosystem, pluggable engines",
            "Typical Fit": "Web applications, CMS/e-commerce platforms",
        },
        {
            "Engine": "SQL Server",
            "Architecture": "Client/server (Microsoft)",
            "Notable Strengths": "T-SQL, deep .NET/Azure/Windows integration, BI stack",
            "Typical Fit": "Enterprise Microsoft shops and internal corporate systems",
        },
        {
            "Engine": "Oracle",
            "Architecture": "Client/server (Oracle)",
            "Notable Strengths": "RAC clustering, partitioning, high-throughput enterprise OLTP",
            "Typical Fit": "Large financial, ERP, and telecom workloads",
        },
        {
            "Engine": "Sybase (History)",
            "Architecture": "Early client/server pioneer",
            "Notable Strengths": "Shared early SQL Server roots before Microsoft/Sybase split",
            "Typical Fit": "Legacy financial systems & historical RDBMS lineage",
        },
    ]
    mo.ui.table(_engines, selection=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.3 Read-Only SQL Lab — Lesson 1: `SELECT`, Expressions, and `DISTINCT`

    Edit any query below and click **Submit** to run it against the read-only in-memory SQLite database.

    **Exercise 1:** Return `sku`, `item_name`, and a computed `list_price_dollars` (`ROUND(list_price_cents / 100.0, 2)`) for all items ordered by `sku`. Also test `SELECT DISTINCT category FROM items;` while exploring.
    """)
    return


@app.cell
def _(mo):
    sql_lesson_1 = mo.ui.code_editor(
        value="SELECT sku, item_name, list_price_cents\nFROM items\nORDER BY sku;",
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_1
    return (sql_lesson_1,)


@app.cell
def _(check_sql_exercise, mo, run_readonly_sql, sql_lesson_1):
    _starter = "SELECT sku, item_name, list_price_cents\nFROM items\nORDER BY sku;"
    _q = sql_lesson_1.value or _starter
    try:
        _cols, _rows, _trunc = run_readonly_sql(_q)
        _ok, _msg = check_sql_exercise("lesson_1", _q)
        _kind = "success" if _ok else ("info" if _q.strip() == _starter.strip() else "warn")
        _out = mo.vstack([
            mo.md(f"**Columns:** {', '.join(_cols)} · **Rows:** {len(_rows)}"),
            mo.ui.table(_rows, selection=None) if _rows else mo.md("No matching rows."),
            mo.callout(mo.md(f"**Exercise 1 Check:** {_msg}"), kind=_kind),
        ])
    except ValueError as _exc:
        _out = mo.callout(mo.md(f"**SQL Error:** `{_exc}`"), kind="danger")
    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion(
        {
            "Reference solution (Lesson 1)": mo.md(
                "```sql\nSELECT sku, item_name, ROUND(list_price_cents / 100.0, 2) AS list_price_dollars\nFROM items\nORDER BY sku;\n```"
            )
        }
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.4 Read-Only SQL Lab — Lesson 2: `WHERE`, `AND`/`OR`, `LIKE`, and `IS NULL`

    Remember: `NULL` is unknown—always use `IS NULL` or `IS NOT NULL`, never `= NULL`.

    **Exercise 2:** Return `sku`, `item_name`, `category`, and `list_price_cents` for items in `('Storage', 'Cooling')` priced `BETWEEN 2000 AND 9000` cents, ordered by `list_price_cents DESC`. (You can also test `SELECT order_id FROM orders WHERE notes IS NULL;` first.)
    """)
    return


@app.cell
def _(mo):
    sql_lesson_2 = mo.ui.code_editor(
        value="SELECT sku, item_name, category, list_price_cents\nFROM items\n-- Add WHERE filter for category and price range\nORDER BY list_price_cents DESC;",
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_2
    return (sql_lesson_2,)


@app.cell
def _(check_sql_exercise, mo, run_readonly_sql, sql_lesson_2):
    _starter = "SELECT sku, item_name, category, list_price_cents\nFROM items\n-- Add WHERE filter for category and price range\nORDER BY list_price_cents DESC;"
    _q = sql_lesson_2.value or _starter
    try:
        _cols, _rows, _trunc = run_readonly_sql(_q)
        _ok, _msg = check_sql_exercise("lesson_2", _q)
        _kind = "success" if _ok else ("info" if _q.strip() == _starter.strip() else "warn")
        _out = mo.vstack([
            mo.ui.table(_rows, selection=None) if _rows else mo.md("No matching rows."),
            mo.callout(mo.md(f"**Exercise 2 Check:** {_msg}"), kind=_kind),
        ])
    except ValueError as _exc:
        _out = mo.callout(mo.md(f"**SQL Error:** `{_exc}`"), kind="danger")
    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion(
        {
            "Reference solution (Lesson 2)": mo.md(
                "```sql\nSELECT sku, item_name, category, list_price_cents\nFROM items\nWHERE category IN ('Storage', 'Cooling')\n  AND list_price_cents BETWEEN 2000 AND 9000\nORDER BY list_price_cents DESC;\n```"
            )
        }
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.5 Read-Only SQL Lab — Lesson 3: `GROUP BY`, `HAVING`, and Aggregates

    `WHERE` filters rows **before** grouping; `HAVING` filters groups **after** aggregation.

    **Exercise 3:** Summarize `order_lines` by `sku` with `COUNT(*) AS line_count`, `SUM(quantity) AS total_units`, and `SUM(quantity * unit_price_cents) AS total_cents`, keep groups with `HAVING SUM(quantity) >= 2`, and order by `total_cents DESC, sku ASC`.
    """)
    return


@app.cell
def _(mo):
    sql_lesson_3 = mo.ui.code_editor(
        value="SELECT sku,\n       COUNT(*) AS line_count\nFROM order_lines\nGROUP BY sku\nORDER BY sku ASC;",
        language="sql",
        min_height=140,
    ).form()
    sql_lesson_3
    return (sql_lesson_3,)


@app.cell
def _(check_sql_exercise, mo, run_readonly_sql, sql_lesson_3):
    _starter = "SELECT sku,\n       COUNT(*) AS line_count\nFROM order_lines\nGROUP BY sku\nORDER BY sku ASC;"
    _q = sql_lesson_3.value or _starter
    try:
        _cols, _rows, _trunc = run_readonly_sql(_q)
        _ok, _msg = check_sql_exercise("lesson_3", _q)
        _kind = "success" if _ok else ("info" if _q.strip() == _starter.strip() else "warn")
        _out = mo.vstack([
            mo.ui.table(_rows, selection=None) if _rows else mo.md("No matching rows."),
            mo.callout(mo.md(f"**Exercise 3 Check:** {_msg}"), kind=_kind),
        ])
    except ValueError as _exc:
        _out = mo.callout(mo.md(f"**SQL Error:** `{_exc}`"), kind="danger")
    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion(
        {
            "Reference solution (Lesson 3)": mo.md(
                "```sql\nSELECT sku,\n       COUNT(*) AS line_count,\n       SUM(quantity) AS total_units,\n       SUM(quantity * unit_price_cents) AS total_cents\nFROM order_lines\nGROUP BY sku\nHAVING SUM(quantity) >= 2\nORDER BY total_cents DESC, sku ASC;\n```"
            )
        }
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.6 Read-Only SQL Lab — Lesson 4: `INNER JOIN` vs. `LEFT JOIN`

    `INNER JOIN` drops unmatched parent rows (`ACCT-04` and `SKU-104`); `LEFT JOIN` keeps every parent row and fills unmatched child columns with `NULL`.

    **Exercise 4:** First try changing `LEFT JOIN` to `INNER JOIN` below to see `ACCT-04` disappear. Then replace the query to return `sku` and `item_name` (ordered by `sku`) for every item in `items` that has never appeared in `order_lines`.
    """)
    return


@app.cell
def _(mo):
    sql_lesson_4 = mo.ui.code_editor(
        value="SELECT a.account_id,\n       a.org_label,\n       COUNT(o.order_id) AS order_count\nFROM accounts AS a\nLEFT JOIN orders AS o ON o.account_id = a.account_id\nGROUP BY a.account_id, a.org_label\nORDER BY a.account_id;",
        language="sql",
        min_height=140,
    ).form()
    sql_lesson_4
    return (sql_lesson_4,)


@app.cell
def _(check_sql_exercise, mo, run_readonly_sql, sql_lesson_4):
    _starter = "SELECT a.account_id,\n       a.org_label,\n       COUNT(o.order_id) AS order_count\nFROM accounts AS a\nLEFT JOIN orders AS o ON o.account_id = a.account_id\nGROUP BY a.account_id, a.org_label\nORDER BY a.account_id;"
    _q = sql_lesson_4.value or _starter
    try:
        _cols, _rows, _trunc = run_readonly_sql(_q)
        _ok, _msg = check_sql_exercise("lesson_4", _q)
        _kind = "success" if _ok else ("info" if _q.strip() == _starter.strip() else "warn")
        _out = mo.vstack([
            mo.ui.table(_rows, selection=None) if _rows else mo.md("No matching rows."),
            mo.callout(mo.md(f"**Exercise 4 Check:** {_msg}"), kind=_kind),
        ])
    except ValueError as _exc:
        _out = mo.callout(mo.md(f"**SQL Error:** `{_exc}`"), kind="danger")
    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion(
        {
            "Reference solution (Unordered SKUs)": mo.md(
                "```sql\nSELECT i.sku, i.item_name\nFROM items AS i\nLEFT JOIN order_lines AS l ON l.sku = i.sku\nWHERE l.line_id IS NULL\nORDER BY i.sku;\n```"
            )
        }
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### Deeper Practice & Next Module
    - **Stretch Exercise:** Join all four tables (`order_lines` -> `orders` -> `accounts` and `order_lines` -> `items`) using a CTE (`WITH order_totals AS (...)`) to compute total spend per account.
    - **Next Module:** Open `3 - NoSQL Families/03_nosql_families.py` to explore document, key-value, wide-column, and graph databases.
    """)
    return


if __name__ == "__main__":
    app.run()
