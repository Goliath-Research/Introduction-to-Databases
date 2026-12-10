import marimo

__generated_with = "0.23.9"
app = marimo.App(
    width="medium",
    app_title="Module 8: Cloud & Serverless Databases",
)


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Module 8: Cloud and Serverless Databases
    **Goliath Research Academy — Introduction to Databases**

    ### Learning Objectives
    1. Compare **managed** vs. **self-hosted** database operations.
    2. Understand **provisioned** vs. **serverless** cost models (including scale-to-zero and cold starts).
    3. Understand copy-on-write **database branching** (**Neon**) and apply a **decision matrix**.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 8.1 Interactive Hosting & Cost Model Decision Matrix

    Adjust your workload profile below to score three deployment models offline: **Self-Hosted**, **Managed Provisioned Cloud**, and **Serverless Branching (Neon)**.
    """)
    return


@app.cell
def _(mo):
    traffic_pattern = mo.ui.dropdown(
        options=["Intermittent / Dev & Preview", "Steady 24/7 Production", "Unpredictable Spikes"],
        value="Intermittent / Dev & Preview",
        label="Traffic pattern",
    )
    ops_team = mo.ui.dropdown(
        options=["Small team (no dedicated DBA)", "Dedicated platform/DBA team"],
        value="Small team (no dedicated DBA)",
        label="Operations capacity",
    )
    needs_branching = mo.ui.checkbox(
        value=True,
        label="Needs fast copy-on-write DB branches for PRs / CI testing",
    )
    strict_onprem = mo.ui.checkbox(
        value=False,
        label="Must run strictly on-premises / air-gapped hardware",
    )
    mo.vstack([
        mo.hstack([traffic_pattern, ops_team], justify="start", gap=2),
        needs_branching,
        strict_onprem,
    ])
    return needs_branching, ops_team, strict_onprem, traffic_pattern


@app.cell
def _(mo, needs_branching, ops_team, strict_onprem, traffic_pattern):
    _scores = {
        "Self-Hosted (VM / Containers)": 0,
        "Managed Provisioned (e.g., RDS / Cloud SQL)": 0,
        "Serverless Branching (e.g., Neon)": 0,
    }

    if strict_onprem.value:
        _scores["Self-Hosted (VM / Containers)"] += 15
    else:
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 3
        _scores["Serverless Branching (e.g., Neon)"] += 3

    if ops_team.value.startswith("Small"):
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 4
        _scores["Serverless Branching (e.g., Neon)"] += 4
    else:
        _scores["Self-Hosted (VM / Containers)"] += 4
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 3

    if traffic_pattern.value == "Intermittent / Dev & Preview":
        _scores["Serverless Branching (e.g., Neon)"] += 6
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 1
    elif traffic_pattern.value == "Steady 24/7 Production":
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 7
        _scores["Self-Hosted (VM / Containers)"] += 4
        _scores["Serverless Branching (e.g., Neon)"] += 1
    else:
        _scores["Serverless Branching (e.g., Neon)"] += 5
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 2

    if needs_branching.value:
        _scores["Serverless Branching (e.g., Neon)"] += 3

    _ranked = sorted(
        [
            {
                "Deployment Model": k,
                "Fit Score": v,
                "Key Consideration": (
                    "Full hardware/network control; you manage failover & upgrades."
                    if k.startswith("Self-Hosted")
                    else (
                        "Predictable 24/7 sizing & managed HA; pays even when idle."
                        if k.startswith("Managed")
                        else "Instant CoW branches & scale-to-zero; mind cold starts & burst spend."
                    )
                ),
            }
            for k, v in _scores.items()
        ],
        key=lambda row: row["Fit Score"],
        reverse=True,
    )

    mo.vstack([
        mo.callout(
            mo.md(f"**Top Fit:** `{_ranked[0]['Deployment Model']}` (score `{_ranked[0]['Fit Score']}`)"),
            kind="success",
        ),
        mo.ui.table(_ranked, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 8.2 Provisioned vs. Serverless Monthly Cost Break-Even Estimator

    Serverless billing charges a higher rate *per active compute hour* (e.g., `$0.35/hr`) while scaling to zero when idle; provisioned instances charge a lower hourly rate *for all 730 hours/month* (e.g., `$0.20/hr`). Slide **Active compute hours per day** below to see where always-on provisioned becomes cheaper:
    """)
    return


@app.cell
def _(mo):
    active_hours_per_day = mo.ui.slider(
        start=1,
        stop=24,
        step=1,
        value=8,
        label="Active database hours per day",
        show_value=True,
    )
    active_hours_per_day
    return (active_hours_per_day,)


@app.cell
def _(active_hours_per_day, mo):
    _hrs_day = int(active_hours_per_day.value)
    _days_month = 30.4
    _prov_rate = 0.20
    _serv_rate = 0.35
    _prov_month = round(_prov_rate * 24.0 * _days_month, 2)
    _serv_month = round(_serv_rate * _hrs_day * _days_month, 2)
    _breakeven_hrs = round((_prov_rate * 24.0) / _serv_rate, 1)
    _cheaper = "Serverless (scale-to-zero)" if _serv_month < _prov_month else "Managed Provisioned (always-on)"

    _cost_rows = [
        {
            "Billing Model": "Managed Provisioned (24/7 reserved)",
            "Rate": "`$0.20` / hr (730 hrs)",
            "Monthly Compute Estimate": f"`${_prov_month:.2f}`",
        },
        {
            "Billing Model": f"Serverless ({_hrs_day} active hrs/day)",
            "Rate": "`$0.35` / active hr",
            "Monthly Compute Estimate": f"`${_serv_month:.2f}`",
        },
    ]
    mo.vstack([
        mo.callout(
            mo.md(
                f"At **{_hrs_day} active hrs/day**, **{_cheaper}** costs less (`${min(_serv_month, _prov_month):.2f}/mo`). "
                f"Break-even point is ~**{_breakeven_hrs} active hrs/day** (above that, steady 24/7 provisioned pricing wins)."
            ),
            kind="info",
        ),
        mo.ui.table(_cost_rows, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 8.3 Summary Decision Matrix

    | Criterion | Self-Hosted | Managed Provisioned | Serverless + Branching (`Neon`) |
    | --- | --- | --- | --- |
    | **Setup & Patching** | Manual (team owns OS/DB) | Automated by provider | Automated by provider |
    | **Idle Cost** | Pays for VM 24/7 | Pays for reserved instance 24/7 | Can scale to zero on idle |
    | **PR / Staging Copies** | Slow dump & restore | Snapshot restore (minutes) | Copy-on-write branch (seconds) |
    | **Air-Gapped / Custom Kernel** | Yes | No | No |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Lab 8.4 Concept Check
    """)
    return


@app.cell
def _(mo):
    m8_q1 = mo.ui.radio(
        options={
            "Managed provisioned — steady 24/7 utilization exceeds serverless break-even hours and avoids cold starts": "provisioned",
            "Serverless scale-to-zero — guaranteed to be cheaper even at 100% continuous 24/7 traffic": "serverless",
            "Self-hosted on a laptop": "laptop",
        },
        value=None,
        label="1. A SaaS production database stays busy 24 hours a day with steady traffic and a small engineering team. Which cost/hosting model usually wins?",
    )
    m8_q2 = mo.ui.radio(
        options={
            "It creates isolated copy-on-write DB endpoints in seconds without duplicating gigabytes of unchanged data pages": "cow",
            "It disables schema migrations in staging": "no_mig",
            "It converts PostgreSQL into a flat CSV file": "csv",
        },
        value=None,
        label="2. How does Neon database branching improve CI pipelines and pull-request previews?",
    )
    mo.vstack([m8_q1, m8_q2])
    return m8_q1, m8_q2


@app.cell
def _(m8_q1, m8_q2, mo):
    _checks = []
    if m8_q1.value is None:
        _checks.append(mo.callout(mo.md("**Q1:** Select an answer above."), kind="info"))
    elif m8_q1.value == "provisioned":
        _checks.append(
            mo.callout(
                mo.md("**Q1 Correct:** Always-on 24/7 workloads get better unit pricing and predictable latency on managed provisioned instances."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q1 Review:** Serverless shines on intermittent/spiky workloads; steady 24/7 traffic favors **Managed Provisioned**."),
                kind="warn",
            )
        )

    if m8_q2.value is None:
        _checks.append(mo.callout(mo.md("**Q2:** Select an answer above."), kind="info"))
    elif m8_q2.value == "cow":
        _checks.append(
            mo.callout(
                mo.md("**Q2 Correct:** Copy-on-write page storage lets every PR or migration test run against an isolated branch in seconds."),
                kind="success",
            )
        )
    else:
        _checks.append(
            mo.callout(
                mo.md("**Q2 Review:** Copy-on-write branching isolates schema and data changes cheaply without full dump/restore copies."),
                kind="warn",
            )
        )

    _correct = sum([m8_q1.value == "provisioned", m8_q2.value == "cow"])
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
    - Open `9 - Security, Privacy and Governance/09_security_privacy_and_governance.py` to review access control, backups, and regulatory compliance.
    """)
    return


if __name__ == "__main__":
    app.run()
