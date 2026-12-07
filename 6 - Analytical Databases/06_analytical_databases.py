import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 6: Analytical Databases")


@app.cell
def _():
    import tempfile
    from pathlib import Path
    from time import perf_counter

    import duckdb
    import marimo as mo

    return Path, duckdb, mo, perf_counter, tempfile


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
    ## 6.1 Offline DuckDB Columnar Aggregation & Parquet Demo

    Choose a synthetic dataset size below. DuckDB generates rows in memory, writes only the selected columns to a temporary **Parquet** file inside an isolated directory, and aggregates straight from Parquet using vectorized columnar execution.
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
def _(Path, duckdb, mo, perf_counter, row_scale, tempfile):
    _n = int(row_scale.value)

    with tempfile.TemporaryDirectory() as _tmp:
        _parquet_path = Path(_tmp) / "synthetic_lines.parquet"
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
            _parquet_bytes = _parquet_path.stat().st_size

            _t0 = perf_counter()
            _summary = _con.execute(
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
            _elapsed_ms = round((perf_counter() - _t0) * 1000.0, 2)

    _summary_rows = [
        {
            "category": r[0],
            "line_count": r[1],
            "total_units": r[2],
            "total_cents": r[3],
        }
        for r in _summary
    ]

    mo.vstack([
        mo.callout(
            mo.md(
                f"Aggregated **{_n:,} synthetic rows** from Parquet (`{_parquet_bytes:,} bytes` compressed on temp disk) in **{_elapsed_ms} ms**."
            ),
            kind="success",
        ),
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

    ---
    ### TODO: Optional Deeper Explorations
    - **TODO:** Compare uncompressed CSV size vs. Parquet compressed size on disk for the same synthetic table.
    - **Next Module:** Open `7 - Vector Databases for AI/07_vector_databases_for_ai.py`.
    """)
    return


if __name__ == "__main__":
    app.run()
