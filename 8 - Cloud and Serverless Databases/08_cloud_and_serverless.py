import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Module 8: Cloud & Serverless Databases")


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
    ## 8.1 Interactive Hosting & Cost Model Decision Matrix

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
        _scores["Self-Hosted (VM / Containers)"] += 10
    else:
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 3
        _scores["Serverless Branching (e.g., Neon)"] += 3

    if ops_team.value.startswith("Small"):
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 4
        _scores["Serverless Branching (e.g., Neon)"] += 5
    else:
        _scores["Self-Hosted (VM / Containers)"] += 4
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 3

    if traffic_pattern.value == "Intermittent / Dev & Preview":
        _scores["Serverless Branching (e.g., Neon)"] += 5
    elif traffic_pattern.value == "Steady 24/7 Production":
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 5
        _scores["Self-Hosted (VM / Containers)"] += 3
    else:
        _scores["Serverless Branching (e.g., Neon)"] += 4
        _scores["Managed Provisioned (e.g., RDS / Cloud SQL)"] += 2

    if needs_branching.value:
        _scores["Serverless Branching (e.g., Neon)"] += 5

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
    ## 8.2 Summary Decision Matrix

    | Criterion | Self-Hosted | Managed Provisioned | Serverless + Branching (`Neon`) |
    | --- | --- | --- | --- |
    | **Setup & Patching** | Manual (team owns OS/DB) | Automated by provider | Automated by provider |
    | **Idle Cost** | Pays for VM 24/7 | Pays for reserved instance 24/7 | Can scale to zero on idle |
    | **PR / Staging Copies** | Slow dump & restore | Snapshot restore (minutes) | Copy-on-write branch (seconds) |
    | **Air-Gapped / Custom Kernel** | Yes | No | No |

    ---
    ### TODO: Optional Deeper Explorations
    - **TODO:** Estimate monthly cost break-even hours comparing an always-on instance vs. serverless active compute-hours.
    - **Next Module:** Open `9 - Security, Privacy and Governance/09_security_privacy_and_governance.py`.
    """)
    return


if __name__ == "__main__":
    app.run()
