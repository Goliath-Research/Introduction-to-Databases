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
    3. Complete ~1.25 hours of hands-on **read-only SQL**: nine auto-checked exercises covering `SELECT`, `DISTINCT`, filtering, `NULL` logic, aggregates, `INNER JOIN`, and `LEFT JOIN` in SQLite.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 2.1 Relational Keys & Schema Overview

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
def _(mo, sqlite3):
    SCHEMA_SQL = """    CREATE TABLE accounts (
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
    """

    DATASETS = {
        # The sample data learners see and explore.
        "sample": """    INSERT INTO accounts VALUES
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
        """,
        # Same schema, different rows. Used only for grading so hard-coded answers cannot pass.
        "hidden": """    INSERT INTO accounts VALUES
        ('ACCT-21', 'Mock Foundry Inc', 'North', 'Priority'),
        ('ACCT-22', 'Placeholder Labs', 'South', 'Standard'),
        ('ACCT-23', 'Example Makers', 'North', 'Priority'),
        ('ACCT-24', 'Fixture Supply', 'South', 'Trial'),
        ('ACCT-25', 'Stub Systems', 'West', 'Standard');

    INSERT INTO items VALUES
        ('SKU-201', 'Mock SATA Drive 2TB', 'Storage', 6400),
        ('SKU-202', 'Test Radiator Kit', 'Cooling', 4500),
        ('SKU-203', 'Demo HDMI Cable', 'Accessories', 900),
        ('SKU-204', 'Sample Thermal Paste', 'Cooling', 1200),
        ('SKU-205', 'Spare Rack Rail', 'Hardware', 5100),
        ('SKU-206', 'Fixture SSD 4TB', 'Storage', 12000);

    INSERT INTO orders VALUES
        ('ORD-201', 'ACCT-21', '2026-09-15', 'SHIPPED', 'Leave at front desk'),
        ('ORD-202', 'ACCT-22', '2026-11-03', 'PAID', NULL),
        ('ORD-203', 'ACCT-21', '2026-11-04', 'SHIPPED', 'Express delivery'),
        ('ORD-204', 'ACCT-23', '2026-10-28', 'PAID', 'Gift wrap'),
        ('ORD-205', 'ACCT-25', '2026-11-06', 'PENDING', NULL);

    INSERT INTO order_lines VALUES
        (1, 'ORD-201', 'SKU-201', 1, 6400),
        (2, 'ORD-201', 'SKU-203', 4, 900),
        (3, 'ORD-202', 'SKU-202', 2, 4300),
        (4, 'ORD-203', 'SKU-201', 3, 6000),
        (5, 'ORD-203', 'SKU-204', 1, 1200),
        (6, 'ORD-204', 'SKU-206', 1, 12000),
        (7, 'ORD-205', 'SKU-203', 2, 900);
        """,
    }

    def run_readonly_sql(sql: str, dataset: str = "sample"):
        """Run one read-only query against a fresh in-memory copy of the chosen dataset."""
        with sqlite3.connect(":memory:") as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.executescript(SCHEMA_SQL + DATASETS[dataset])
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
        "lesson_1": "SELECT sku, item_name, ROUND(list_price_cents / 100.0, 2) AS list_price_dollars\nFROM items\nORDER BY sku;",
        "lesson_1_distinct": "SELECT DISTINCT region\nFROM accounts\nORDER BY region;",
        "lesson_2": "SELECT sku, item_name, category, list_price_cents\nFROM items\nWHERE category IN ('Storage', 'Cooling')\n  AND list_price_cents BETWEEN 2000 AND 9000\nORDER BY list_price_cents DESC;",
        "lesson_2_null_like": "SELECT order_id, notes\nFROM orders\nWHERE notes LIKE '%delivery%'\n   OR notes IS NULL\nORDER BY order_id;",
        "lesson_2_precedence": "SELECT order_id, status, ordered_at\nFROM orders\nWHERE (status = 'SHIPPED' OR status = 'PAID')\n  AND ordered_at >= '2026-10-02'\nORDER BY order_id;",
        "lesson_3": "SELECT sku,\n       COUNT(*) AS line_count,\n       SUM(quantity) AS total_units,\n       SUM(quantity * unit_price_cents) AS total_cents\nFROM order_lines\nGROUP BY sku\nHAVING SUM(quantity) >= 2\nORDER BY total_cents DESC, sku ASC;",
        "lesson_3_where_having": "SELECT order_id,\n       SUM(quantity) AS total_units\nFROM order_lines\nWHERE unit_price_cents >= 2000\nGROUP BY order_id\nHAVING SUM(quantity) >= 2\nORDER BY order_id;",
        "lesson_4_inner": "SELECT o.order_id, a.org_label, o.status\nFROM orders AS o\nINNER JOIN accounts AS a ON a.account_id = o.account_id\nORDER BY o.order_id;",
        "lesson_4": "SELECT i.sku, i.item_name\nFROM items AS i\nLEFT JOIN order_lines AS l ON l.sku = i.sku\nWHERE l.line_id IS NULL\nORDER BY i.sku;",
    }

    STARTERS = {
        "lesson_1": "SELECT sku, item_name, list_price_cents\nFROM items\nORDER BY sku;",
        "lesson_1_distinct": "SELECT region\nFROM accounts\nORDER BY region;",
        "lesson_2": "SELECT sku, item_name, category, list_price_cents\nFROM items\n-- Add a WHERE filter for category and price range\nORDER BY list_price_cents DESC;",
        "lesson_2_null_like": "SELECT order_id, notes\nFROM orders\nWHERE notes = NULL\nORDER BY order_id;",
        "lesson_2_precedence": "SELECT order_id, status, ordered_at\nFROM orders\nWHERE status = 'SHIPPED' OR status = 'PAID' AND ordered_at >= '2026-10-02'\nORDER BY order_id;",
        "lesson_3": "SELECT sku,\n       COUNT(*) AS line_count\nFROM order_lines\nGROUP BY sku\nORDER BY sku ASC;",
        "lesson_3_where_having": "SELECT order_id,\n       SUM(quantity) AS total_units\nFROM order_lines\nGROUP BY order_id\nORDER BY order_id;",
        "lesson_4_inner": "SELECT o.order_id, o.account_id, o.status\nFROM orders AS o\nORDER BY o.order_id;",
        "lesson_4": "SELECT a.account_id,\n       a.org_label,\n       COUNT(o.order_id) AS order_count\nFROM accounts AS a\nLEFT JOIN orders AS o ON o.account_id = a.account_id\nGROUP BY a.account_id, a.org_label\nORDER BY a.account_id;",
    }

    def check_sql_exercise(exercise_id: str, sql: str) -> tuple[bool, str]:
        """Grade a learner query against the reference on both the sample and the hidden dataset."""
        if exercise_id not in REFERENCE_SOLUTIONS:
            return False, f"Unknown exercise id: {exercise_id}"
        try:
            cols, rows, _ = run_readonly_sql(sql, "sample")
            _hcols, hidden_rows, _ = run_readonly_sql(sql, "hidden")
        except ValueError as exc:
            return False, f"SQL Error: {exc}"
        exp_cols, exp_rows, _ = run_readonly_sql(REFERENCE_SOLUTIONS[exercise_id], "sample")
        _ecols, exp_hidden, _ = run_readonly_sql(REFERENCE_SOLUTIONS[exercise_id], "hidden")
        if cols != exp_cols:
            return False, f"Expected columns {exp_cols}, got {cols}."
        if rows != exp_rows:
            return (
                False,
                (
                    f"Query ran, but returned {len(rows)} row(s) that do not match the expected result "
                    f"({len(exp_rows)} expected). Check your filters, grouping, and ORDER BY."
                ),
            )
        if hidden_rows != exp_hidden:
            return (
                False,
                (
                    "Your result matches the sample data but not the hidden grading dataset. "
                    "Look for hard-coded values, or a clause that happens not to matter on the "
                    "sample rows (a missing DISTINCT, WHERE, or parentheses)."
                ),
            )
        return True, f"Passed on both datasets! Returned {len(rows)} matching row(s) with columns {cols}."

    def render_exercise(exercise_id: str, label: str, submitted):
        """Show the learner's result table plus a pass/fail callout."""
        starter = STARTERS[exercise_id]
        query = submitted or starter
        try:
            cols, rows, _ = run_readonly_sql(query)
        except ValueError as exc:
            return mo.callout(mo.md(f"**SQL Error:** `{exc}`"), kind="danger")
        ok, msg = check_sql_exercise(exercise_id, query)
        kind = "success" if ok else ("info" if query.strip() == starter.strip() else "warn")
        return mo.vstack([
            mo.md(f"**Columns:** {', '.join(cols)} · **Rows:** {len(rows)}"),
            mo.ui.table(rows, selection=None) if rows else mo.md("No matching rows."),
            mo.callout(mo.md(f"**{label} check:** {msg}"), kind=kind),
        ])

    return REFERENCE_SOLUTIONS, STARTERS, check_sql_exercise, render_exercise, run_readonly_sql


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 2.2 Tour of Major Relational Engines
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
            "Notable Strengths": "Shared early SQL Server roots (OS/2, 1989) before the Microsoft/Sybase split",
            "Typical Fit": "Legacy financial systems & historical RDBMS lineage",
        },
    ]
    mo.ui.table(_engines, selection=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 2.3 — Lesson 1: `SELECT`, Expressions, and `DISTINCT`

    Edit any query below and click **Submit** to run it against the read-only in-memory SQLite database. Each exercise is checked against the sample data you can see **and** a second hidden dataset with the same schema, so a query only passes if its logic is right (typing the expected values directly will not pass).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 1.1 — Computed column

    Return `sku`, `item_name`, and a computed column named `list_price_dollars` that converts `list_price_cents` to dollars rounded to 2 decimal places. Order by `sku`.

    *Hint:* dividing two integers in SQLite truncates (`1550 / 100` is `15`). Divide by a decimal literal instead, and look up `ROUND(value, digits)`.
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_1 = mo.ui.code_editor(
        value=STARTERS["lesson_1"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_1
    return (sql_lesson_1,)


@app.cell
def _(render_exercise, sql_lesson_1):
    render_exercise("lesson_1", "Exercise 1.1", sql_lesson_1.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 1.2 — `DISTINCT`

    Return each `region` that appears in `accounts` exactly once (no duplicates), in alphabetical order. Run the starter query first and notice the repeated value.
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_1_distinct = mo.ui.code_editor(
        value=STARTERS["lesson_1_distinct"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_1_distinct
    return (sql_lesson_1_distinct,)


@app.cell
def _(render_exercise, sql_lesson_1_distinct):
    render_exercise("lesson_1_distinct", "Exercise 1.2", sql_lesson_1_distinct.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 2.4 — Lesson 2: `WHERE`, `AND`/`OR`, `IN`, `BETWEEN`, `LIKE`, and `IS NULL`

    `NULL` means *unknown*. Comparisons with `NULL` (including `= NULL` and `LIKE`) return unknown, which `WHERE` treats as false. Use `IS NULL` / `IS NOT NULL`. `AND` is evaluated before `OR`, so add parentheses when you mix them.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 2.1 — `IN` and `BETWEEN`

    Return `sku`, `item_name`, `category`, and `list_price_cents` for items in the `Storage` or `Cooling` categories priced from 2000 to 9000 cents inclusive, ordered by `list_price_cents` descending.
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_2 = mo.ui.code_editor(
        value=STARTERS["lesson_2"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_2
    return (sql_lesson_2,)


@app.cell
def _(render_exercise, sql_lesson_2):
    render_exercise("lesson_2", "Exercise 2.1", sql_lesson_2.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 2.2 — `LIKE` and `IS NULL`

    Return `order_id` and `notes` for every order whose notes mention the word `delivery` anywhere, **or** that has no notes at all. Order by `order_id`.

    *Hint:* `notes = NULL` is never true. What does `NULL LIKE '%x%'` return?
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_2_null_like = mo.ui.code_editor(
        value=STARTERS["lesson_2_null_like"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_2_null_like
    return (sql_lesson_2_null_like,)


@app.cell
def _(render_exercise, sql_lesson_2_null_like):
    render_exercise("lesson_2_null_like", "Exercise 2.2", sql_lesson_2_null_like.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 2.3 — `AND` / `OR` precedence

    Return `order_id`, `status`, and `ordered_at` for orders whose status is `SHIPPED` or `PAID` **and** that were placed on or after `2026-10-02`. Order by `order_id`.

    The starter query looks right but is wrong: `AND` binds tighter than `OR`. Run it, find the order that should not be there, then fix it.
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_2_precedence = mo.ui.code_editor(
        value=STARTERS["lesson_2_precedence"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_2_precedence
    return (sql_lesson_2_precedence,)


@app.cell
def _(render_exercise, sql_lesson_2_precedence):
    render_exercise("lesson_2_precedence", "Exercise 2.3", sql_lesson_2_precedence.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 2.5 — Lesson 3: Aggregates, `GROUP BY`, and `HAVING`

    `WHERE` filters rows **before** grouping; `HAVING` filters groups **after** aggregation. Always ask: what does one output row represent (the *grain*)?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 3.1 — `GROUP BY` and `HAVING`

    Summarize `order_lines` by `sku` with `line_count` (number of lines), `total_units` (sum of quantity), and `total_cents` (sum of quantity × unit price). Keep only SKUs with at least 2 total units, and order by `total_cents` descending, then `sku` ascending as a tie-breaker.
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_3 = mo.ui.code_editor(
        value=STARTERS["lesson_3"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_3
    return (sql_lesson_3,)


@app.cell
def _(render_exercise, sql_lesson_3):
    render_exercise("lesson_3", "Exercise 3.1", sql_lesson_3.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 3.2 — `WHERE` before, `HAVING` after

    Considering only order lines with a `unit_price_cents` of at least 2000, return each `order_id` with `total_units` (sum of quantity). Keep only orders whose `total_units` is at least 2. Order by `order_id`.

    Decide which condition filters **rows** (before grouping) and which filters **groups** (after grouping).
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_3_where_having = mo.ui.code_editor(
        value=STARTERS["lesson_3_where_having"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_3_where_having
    return (sql_lesson_3_where_having,)


@app.cell
def _(render_exercise, sql_lesson_3_where_having):
    render_exercise("lesson_3_where_having", "Exercise 3.2", sql_lesson_3_where_having.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 2.6 — Lesson 4: `INNER JOIN` vs. `LEFT JOIN`

    `INNER JOIN` keeps only rows with a match on both sides, so `ACCT-04` (no orders) and `SKU-104` (never ordered) drop out. `LEFT JOIN` keeps every row from the left table and fills unmatched right-side columns with `NULL`.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 4.1 — `INNER JOIN`

    Return `order_id`, `org_label`, and `status` for every order, pulling `org_label` from the matching account. Order by `order_id`.
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_4_inner = mo.ui.code_editor(
        value=STARTERS["lesson_4_inner"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_4_inner
    return (sql_lesson_4_inner,)


@app.cell
def _(render_exercise, sql_lesson_4_inner):
    render_exercise("lesson_4_inner", "Exercise 4.1", sql_lesson_4_inner.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exercise 4.2 — `LEFT JOIN` to find missing matches

    First, run the starter query, then change `LEFT JOIN` to `INNER JOIN` and watch `ACCT-04` disappear. Then write a new query that returns `sku` and `item_name` (ordered by `sku`) for every item that has **never** appeared in `order_lines`.
    """)
    return


@app.cell
def _(STARTERS, mo):
    sql_lesson_4 = mo.ui.code_editor(
        value=STARTERS["lesson_4"],
        language="sql",
        min_height=120,
    ).form()
    sql_lesson_4
    return (sql_lesson_4,)


@app.cell
def _(render_exercise, sql_lesson_4):
    render_exercise("lesson_4", "Exercise 4.2", sql_lesson_4.value)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### Deeper Practice & Next Module
    - **Stretch Exercise (ungraded):** Use a Common Table Expression to compute total spend per account. First build `WITH order_totals AS (SELECT order_id, SUM(quantity * unit_price_cents) AS order_cents FROM order_lines GROUP BY order_id)`, then join `order_totals` to `orders` and `accounts`. Should `ACCT-04` appear with `0` or not at all? Decide, then pick the join type that does it.
    - **Next Module:** Open `3 - NoSQL Families/03_nosql_families.py` to explore document, key-value, wide-column, and graph databases.
    """)
    return


@app.cell(hide_code=True)
def _(REFERENCE_SOLUTIONS, mo):
    _labels = {
        "lesson_1": "Exercise 1.1 \u2014 Computed column",
        "lesson_1_distinct": "Exercise 1.2 \u2014 `DISTINCT`",
        "lesson_2": "Exercise 2.1 \u2014 `IN` and `BETWEEN`",
        "lesson_2_null_like": "Exercise 2.2 \u2014 `LIKE` and `IS NULL`",
        "lesson_2_precedence": "Exercise 2.3 \u2014 `AND` / `OR` precedence",
        "lesson_3": "Exercise 3.1 \u2014 `GROUP BY` and `HAVING`",
        "lesson_3_where_having": "Exercise 3.2 \u2014 `WHERE` before, `HAVING` after",
        "lesson_4_inner": "Exercise 4.1 \u2014 `INNER JOIN`",
        "lesson_4": "Exercise 4.2 \u2014 `LEFT JOIN` to find missing matches",
    }
    mo.vstack([
        mo.md(
            "## Answer Key\n\nTry every exercise before opening these. "
            "Many queries are correct; yours passes if it returns the same columns and rows on both datasets."
        ),
        mo.accordion(
            {
                _labels[_eid]: mo.md(f"```sql\n{_sql}\n```")
                for _eid, _sql in REFERENCE_SOLUTIONS.items()
            }
        ),
    ])
    return


if __name__ == "__main__":
    app.run()
