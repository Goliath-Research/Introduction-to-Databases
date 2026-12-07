import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium", app_title="Module 6: Analytical Databases")


@app.cell
def _():
    import sqlite3
    import tempfile
    from pathlib import Path
    from time import perf_counter

    import duckdb
    import marimo as mo

    return Path, duckdb, mo, perf_counter, sqlite3, tempfile


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 6: Analytical Databases
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Contrast **OLTP** (transactional) and **OLAP** (analytical) workloads.
    2. Understand **columnar storage** and **Apache Parquet**.
    3. Run an offline **DuckDB** aggregation and Parquet round-trip demo on synthetic data.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6.1 Offline Benchmark: CSV vs. Parquet Size & SQLite (Row) vs. DuckDB (Columnar)

    Choose a synthetic dataset size below. DuckDB exports the exact same generated table to **uncompressed CSV** and **compressed Parquet**, then we compare **file size** and **aggregation runtime** between row-oriented SQLite and columnar DuckDB over Parquet.
    """)
    return


@app.cell
def _(mo):
    row_scale = mo.ui.dropdown(
        options={"10,000 rows": 10_000, "50,000 rows": 50_000, "100,000 rows": 100_000},
        value="50,000 rows",
        label="Synthetic line-item scale",
    )
    row_scale
    return (row_scale,)


@app.cell
def _(Path, duckdb, mo, perf_counter, row_scale, sqlite3, tempfile):
    _n = int(row_scale.value)

    with tempfile.TemporaryDirectory() as _tmp:
        _parquet_path = Path(_tmp) / "synthetic_lines.parquet"
        _csv_path = Path(_tmp) / "synthetic_lines.csv"
        _sqlite_path = Path(_tmp) / "synthetic_lines.db"

        with duckdb.connect(":memory:") as _con:
            _con.execute(
                f"""
                CREATE TABLE lines AS
                SELECT i AS line_id,
                       CASE i % 4
                           WHEN 0 THEN 'Storage'
                           WHEN 1 THEN 'Cooling'
                           WHEN 2 THEN 'Accessories'
                           ELSE 'Hardware'
                       END AS category,
                       (i % 5 + 1) AS qty,
                       (500 + (i % 12) * 250) AS unit_cents,
                       'filler-description-column-' || (i % 25) AS notes
                FROM range({_n}) AS t(i);
                """
            )
            _con.execute(f"COPY lines TO '{_parquet_path.as_posix()}' (FORMAT PARQUET);")
            _con.execute(f"COPY lines TO '{_csv_path.as_posix()}' (HEADER, DELIMITER ',');")
            _parquet_bytes = _parquet_path.stat().st_size
            _csv_bytes = _csv_path.stat().st_size

            _t0 = perf_counter()
            _duck_summary = _con.execute(
                f"""
                SELECT category,
                       COUNT(*) AS line_count,
                       SUM(qty) AS total_units,
                       SUM(CAST(qty AS BIGINT) * unit_cents) AS total_cents
                FROM read_parquet('{_parquet_path.as_posix()}')
                GROUP BY category
                ORDER BY total_cents DESC;
                """
            ).fetchall()
            _duck_ms = round((perf_counter() - _t0) * 1000.0, 2)

            _rows_for_sqlite = _con.execute(
                "SELECT line_id, category, qty, unit_cents, notes FROM lines;"
            ).fetchall()

        _scon = sqlite3.connect(_sqlite_path)
        try:
            _scon.execute(
                "CREATE TABLE lines (line_id INTEGER PRIMARY KEY, category TEXT, qty INTEGER, unit_cents INTEGER, notes TEXT);"
            )
            _scon.executemany("INSERT INTO lines VALUES (?, ?, ?, ?, ?);", _rows_for_sqlite)
            _scon.commit()

            _t1 = perf_counter()
            _scon.execute(
                """
                SELECT category,
                       COUNT(*) AS line_count,
                       SUM(qty) AS total_units,
                       SUM(qty * unit_cents) AS total_cents
                FROM lines
                GROUP BY category
                ORDER BY total_cents DESC;
                """
            ).fetchall()
            _sqlite_ms = round((perf_counter() - _t1) * 1000.0, 2)
        finally:
            _scon.close()

    _ratio = round(_csv_bytes / max(_parquet_bytes, 1), 1)
    _bench_rows = [
        {
            "Engine / Format": "CSV (Uncompressed Row Text)",
            "Size on Temp Disk": f"{_csv_bytes:,} bytes",
            "Aggregation Runtime (ms)": "n/a (not indexed)",
        },
        {
            "Engine / Format": "SQLite (Row-Oriented Table)",
            "Size on Temp Disk": "Row pages on disk",
            "Aggregation Runtime (ms)": f"{_sqlite_ms} ms",
        },
        {
            "Engine / Format": "DuckDB over Apache Parquet (Columnar)",
            "Size on Temp Disk": f"{_parquet_bytes:,} bytes ({_ratio}x smaller than CSV)",
            "Aggregation Runtime (ms)": f"{_duck_ms} ms",
        },
    ]

    _summary_rows = [
        {
            "category": r[0],
            "line_count": r[1],
            "total_units": r[2],
            "total_cents": r[3],
        }
        for r in _duck_summary
    ]

    mo.vstack([
        mo.callout(
            mo.md(
                f"Over **{_n:,} synthetic rows**: Parquet used **{_parquet_bytes:,} bytes** vs. **{_csv_bytes:,} bytes** for CSV (**{_ratio}x** smaller). "
                f"Aggregation took **{_duck_ms} ms** in DuckDB vs. **{_sqlite_ms} ms** in row-oriented SQLite."
            ),
            kind="success",
        ),
        mo.ui.table(_bench_rows, selection=None),
        mo.md("### Aggregated Output by Category"),
        mo.ui.table(_summary_rows, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6.2 OLTP vs. OLAP & Cloud Warehouse Landscape

    | Engine | Placement | Pricing / Ops Model | Best Fit |
    | --- | --- | --- | --- |
    | **DuckDB** | Embedded in-process | Free OSS; zero server ops | Local notebooks, Parquet/Arrow pipelines, medium datasets |
    | **Snowflake** | Cloud warehouse | Separate compute credits + storage | Multi-team enterprise BI & shared governed warehouses |
    | **BigQuery** | Serverless cloud warehouse | Pay per TB scanned or slot capacity | Petabyte SQL analytics with zero cluster sizing |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6.3 Concept Check
    """)
    return


@app.cell
def _(mo):
    m6_q1 = mo.ui.radio(
        options={
            "Columnar layout skips unused columns (projection pushdown) and compresses homogeneous column values tightly": "columnar",
            "Columnar stores duplicate every row across 40 files to avoid compression": "dup",
            "Parquet disables numeric aggregation so queries return cached text": "nocache",
        },
        value=None,
        label="1. Why does Apache Parquet + DuckDB outperform row-oriented CSV/OLTP tables on wide `GROUP BY` aggregations?",
    )
    m6_q2 = mo.ui.radio(
        options={
            "Heavy full-table analytical scans contend for CPU, RAM, and I/O, slowing down customer checkout transactions": "isolation",
            "OLTP databases cannot execute SELECT queries": "no_select",
            "OLAP warehouses require disabling backups": "no_backup",
        },
        value=None,
        label="2. Why do engineering teams separate heavy executive BI dashboards onto an OLAP store instead of running them on the live checkout database?",
    )
    mo.vstack([m6_q1, m6_q2])
    return m6_q1, m6_q2


@app.cell
def _(m6_q1, m6_q2, mo):
    _checks = []
    if m6_q1.value is None:
        _checks.append(mo.callout(mo.md("**Q1:** Select an answer above."), kind="info"))
    elif m6_q1.value == "columnar":
        _checks.append(
            mo.callout(
                mo.md("**Q1 Correct:** Storing each column contiguously enables projection pushdown, vectorized execution, and high compression ratios."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q1 Review:** Columnar storage reads **only the queried columns** and compresses repeated values per column."),
                kind="warn",
            )
        )

    if m6_q2.value is None:
        _checks.append(mo.callout(mo.md("**Q2:** Select an answer above."), kind="info"))
    elif m6_q2.value == "isolation":
        _checks.append(
            mo.callout(
                mo.md("**Q2 Correct:** Isolating OLAP workloads protects live OLTP latency from multi-million-row analytical scans."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q2 Review:** Heavy BI scans compete for buffer pool, I/O, and CPU with latency-sensitive customer transactions."),
                kind="warn",
            )
        )

    mo.vstack(_checks)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### Next Module
    - Open `7 - Vector Databases for AI/07_vector_databases_for_ai.py` to explore embeddings, cosine similarity, and RAG retrieval.
    """)
    return


if __name__ == "__main__":
    app.run()
