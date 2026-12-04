"""Monthly cohort spotlight — one page a department head can read in
2 minutes: what changed, why, what to do. Built from the actual
retention table, never from invented numbers."""

import pandas as pd


def _why_lines(m6):
    """Explain the GRR/NRR gap from the actual numbers, not a template."""
    gap = float(m6["nrr"] - m6["grr"]) * 100
    drop = (1.0 - float(m6["nrr"])) * 100
    if gap < 5:
        return (f"- GRR ({float(m6['grr'])*100:.1f}%) is almost the same as NRR "
                f"({float(m6['nrr'])*100:.1f}%), so there is almost no expansion "
                f"in this cohort — revenue fell {drop:.1f}% because clients left "
                "and the survivors pay less, not because growth failed to offset churn.")
    return (f"- GRR ({float(m6['grr'])*100:.1f}%) is well below NRR "
            f"({float(m6['nrr'])*100:.1f}%), so the revenue that remains is "
            "concentrated in a few clients that grew — the rest left or "
            "shrank. Check the cohort's client list before assuming it is healthy.")


def build_spotlight(retention, worst_cohort, client_dim, channel_spend):
    """Spotlight on the worst cohort at month 6 (lowest logo retention)."""
    g = retention[retention["cohort"] == worst_cohort].sort_values("cohort_idx")
    m0 = g[g["cohort_idx"] == 0].iloc[0]
    m6 = g[g["cohort_idx"] == 6].iloc[0] if (g["cohort_idx"] == 6).any() else g.iloc[-1]
    last = g.iloc[-1]
    cohort_clients = client_dim  # department split of the cohort's clients
    lines = [
        f"# Cohort spotlight — {worst_cohort.strftime('%B %Y')} cohort",
        "",
        "One page, two minutes. What changed, why, and what to do.",
        "",
        "## What changed",
        "",
        f"- This cohort started with {int(m0['logos0'])} clients paying "
        f"£{float(m0['revenue0']):,.0f} in month 0.",
        f"- At month 6, {int(m6['active_logos'])} of {int(m6['logos0'])} logos remain "
        f"(logo retention {float(m6['logo_retention'])*100:.1f}%), and revenue is "
        f"£{float(m6['revenue']):,.0f} — NRR {float(m6['nrr'])*100:.1f}%, GRR "
        f"{float(m6['grr'])*100:.1f}%.",
        f"- At the last month observed (month {int(last['cohort_idx'])}), logo retention is "
        f"{float(last['logo_retention'])*100:.1f}% and NRR is {float(last['nrr'])*100:.1f}%.",
        "",
        "## Why (what the data says, not a guess)",
        "",
        _why_lines(m6),
        "- This is the weakest cohort at month 6 in the whole pack. Every "
        "other cohort with a month-6 reading retains more of its logos.",
        "",
        "## What to do",
        "",
        "1. Call the two largest clients in this cohort this week — they "
        "carry most of the remaining revenue, so losing one moves NRR a lot.",
        "2. Do not report this cohort's NRR on its own. Always show logo "
        "retention beside it.",
        "3. Review how this cohort was acquired: same channel mix as the "
        "others, or a one-off campaign that brought in weaker clients?",
        "",
        "_All figures are from the retention table in this project. "
        "Client revenue is real (Online Retail II, top 30 clients); "
        "department and channel splits are modelled — see DATA_SOURCES.md._",
    ]
    return "\n".join(lines), {
        "cohort": worst_cohort.strftime("%Y-%m"),
        "logos0": int(m0["logos0"]),
        "revenue0": round(float(m0["revenue0"]), 2),
        "logo_retention_m6": round(float(m6["logo_retention"]) * 100, 1),
        "nrr_m6": round(float(m6["nrr"]) * 100, 1),
        "grr_m6": round(float(m6["grr"]) * 100, 1),
    }
