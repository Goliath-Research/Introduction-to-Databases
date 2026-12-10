import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium", app_title="Module 5: Real-Time & Time-Series")


@app.cell
def _():
    import sqlite3

    import marimo as mo
    import numpy as np

    return mo, np, sqlite3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 5: Real-Time and Time-Series Databases
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Contrast real-time state sync (**Firebase Realtime Database**) with time-series engines (**InfluxDB**, **TimescaleDB**).
    2. Understand **in-memory/streaming** telemetry pipelines and **IoT** ingestion patterns.
    3. Explore time-bucket **downsampling** and threshold alerting over synthetic sensor ticks.
    """)
    return


@app.cell
def _(np, sqlite3):
    # Generate 240 synthetic 1-minute readings across two devices deterministically
    _rng = np.random.default_rng(42)
    _minutes = np.arange(240)
    _base_a = 22.0 + 1.5 * np.sin(_minutes / 20.0) + _rng.normal(0, 0.25, size=240)
    _base_b = 26.0 + 1.2 * np.cos(_minutes / 18.0) + _rng.normal(0, 0.35, size=240)
    # Inject two synthetic thermal spikes
    _base_a[95] = 31.8
    _base_b[180] = 33.4

    telemetry_conn = sqlite3.connect(":memory:")
    telemetry_conn.row_factory = sqlite3.Row
    telemetry_conn.execute(
        """
        CREATE TABLE sensor_ticks (
            minute_idx INTEGER NOT NULL,
            device_id TEXT NOT NULL,
            temp_c REAL NOT NULL,
            PRIMARY KEY (device_id, minute_idx)
        );
        """
    )
    _rows = []
    for _m in range(240):
        _rows.append((int(_m), "sensor-lab-01", round(float(_base_a[_m]), 2)))
        _rows.append((int(_m), "sensor-lab-02", round(float(_base_b[_m]), 2)))
    telemetry_conn.executemany("INSERT INTO sensor_ticks VALUES (?, ?, ?);", _rows)
    telemetry_conn.commit()
    return (telemetry_conn,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 5.1 Interactive Telemetry Downsampling & Spike Detector

    Time-series stores compress raw per-second or per-minute ticks into rollup buckets (`5m`, `15m`, `60m`) so dashboards load instantly while keeping anomaly `MAX` spikes visible. Adjust the controls below:
    """)
    return


@app.cell
def _(mo):
    bucket_minutes = mo.ui.dropdown(
        options={"5 minutes": 5, "15 minutes": 15, "60 minutes": 60},
        value="15 minutes",
        label="Downsample rollup window",
    )
    spike_threshold = mo.ui.slider(
        start=25.0,
        stop=33.0,
        step=0.5,
        value=29.0,
        label="Alert threshold (°C)",
        show_value=True,
    )
    mo.hstack([bucket_minutes, spike_threshold], justify="start", gap=2)
    return bucket_minutes, spike_threshold


@app.cell
def _(bucket_minutes, mo, spike_threshold, telemetry_conn):
    _win = int(bucket_minutes.value)
    _thresh = float(spike_threshold.value)

    _rollups = [
        dict(r)
        for r in telemetry_conn.execute(
            """
            SELECT device_id,
                   (minute_idx / ?) * ? AS bucket_start_min,
                   COUNT(*) AS samples,
                   ROUND(MIN(temp_c), 2) AS min_c,
                   ROUND(AVG(temp_c), 2) AS avg_c,
                   ROUND(MAX(temp_c), 2) AS max_c
            FROM sensor_ticks
            GROUP BY device_id, bucket_start_min
            ORDER BY device_id, bucket_start_min
            LIMIT 16;
            """,
            (_win, _win),
        ).fetchall()
    ]

    _alerts = [
        dict(r)
        for r in telemetry_conn.execute(
            """
            SELECT device_id, minute_idx, temp_c
            FROM sensor_ticks
            WHERE temp_c >= ?
            ORDER BY temp_c DESC, minute_idx;
            """,
            (_thresh,),
        ).fetchall()
    ]

    mo.vstack([
        mo.callout(
            mo.md(
                f"Detected **{len(_alerts)} synthetic reading(s)** at or above `{_thresh:.1f} °C` across 480 total ticks."
            ),
            kind="warn" if _alerts else "success",
        ),
        mo.md("### Threshold Alerts"),
        mo.ui.table(_alerts, selection=None) if _alerts else mo.md("No ticks above threshold."),
        mo.md(f"### Downsampled `{_win}-Minute` Buckets (first 16 rows)"),
        mo.ui.table(_rollups, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 5.2 Real-Time & Time-Series Landscape

    | Engine | Category | Core Strength | Watch-Out |
    | --- | --- | --- | --- |
    | **Firebase Realtime Database** | Real-time JSON state sync | Instant push listeners + offline mobile sync | Weak analytical aggregations & ad-hoc joins |
    | **InfluxDB** | Purpose-built time-series | Fast metric ingestion + built-in retention policies | High tag cardinality increases memory pressure |
    | **TimescaleDB** | PostgreSQL extension | Hypertable time chunks + full SQL & joins | Single-node scaling limits vs. specialized clusters |
    | **Redis (Streams / Pub-Sub)** | In-memory cache & stream | Sub-millisecond reads and ephemeral messaging | RAM cost for large multi-year history |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 5.3 Concept Check
    """)
    return


@app.cell
def _(mo):
    m5_q1 = mo.ui.radio(
        options={
            "TimescaleDB or InfluxDB — optimized for high-rate timestamped ingestion, chunk retention, and rollups": "timeseries",
            "Firebase Realtime Database — designed for syncing live JSON trees to mobile cursors and presence": "firebase",
            "A single unindexed JSON log file on disk": "json_file",
        },
        value=None,
        label="1. Thousands of factory sensors emit temperature readings every second and need 15-minute rollups and 1-year retention. Which category fits best?",
    )
    m5_q2 = mo.ui.radio(
        options={
            "It shrinks disk storage because UUIDs compress to zero bytes": "shrinks",
            "It creates millions of unique index series, causing memory blowups in time-series stores": "cardinality",
            "It automatically enables ACID cross-table foreign keys": "acid",
        },
        value=None,
        label="2. Why is storing an unbounded per-event `request_uuid` as an indexed time-series tag an anti-pattern?",
    )
    mo.vstack([m5_q1, m5_q2])
    return m5_q1, m5_q2


@app.cell
def _(m5_q1, m5_q2, mo):
    _checks = []
    if m5_q1.value is None:
        _checks.append(mo.callout(mo.md("**Q1:** Select an answer above."), kind="info"))
    elif m5_q1.value == "timeseries":
        _checks.append(
            mo.callout(
                mo.md("**Q1 Correct:** Time-series databases partition data into time chunks with built-in downsampling and retention drops."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q1 Review:** Firebase Realtime DB syncs live UI state; continuous sensor telemetry belongs in **TimescaleDB or InfluxDB**."),
                kind="warn",
            )
        )

    if m5_q2.value is None:
        _checks.append(mo.callout(mo.md("**Q2:** Select an answer above."), kind="info"))
    elif m5_q2.value == "cardinality":
        _checks.append(
            mo.callout(
                mo.md("**Q2 Correct:** Unbounded unique tag values explode series cardinality and exhaust index RAM."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q2 Review:** Indexed tags should have bounded cardinality (e.g., `region`, `device_id`), never unique per-event UUIDs."),
                kind="warn",
            )
        )

    _correct = sum([m5_q1.value == "timeseries", m5_q2.value == "cardinality"])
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
    - Open `6 - Analytical Databases/06_analytical_databases.py` to compare OLTP row stores against OLAP columnar engines.
    """)
    return


if __name__ == "__main__":
    app.run()
