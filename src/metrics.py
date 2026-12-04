"""Retention, revenue and concentration metrics.

All formulas are in METRIC_DEFINITIONS.md. NRR and GRR are computed
per cohort-month from the cohort matrices; GRR caps each client at
its month-0 level, so it can never exceed 100% or NRR.
"""

import numpy as np
import pandas as pd


def retention_table(cm):
    """One row per cohort per cohort_idx with logo retention, NRR, GRR."""
    sizes = cm[cm["cohort_idx"] == 0].groupby("cohort").agg(
        logos0=("CustomerID", "nunique"), revenue0=("spend", "sum")
    )
    # Per-client revenue by cohort_idx, for the GRR cap.
    piv = cm.pivot_table(
        index=["cohort", "CustomerID"], columns="cohort_idx",
        values="spend", fill_value=0.0,
    )
    rows = []
    for cohort, g in cm.groupby("cohort"):
        rev0 = float(sizes.loc[cohort, "revenue0"])
        logos0 = int(sizes.loc[cohort, "logos0"])
        sub = piv.loc[cohort]
        for idx, gg in g.groupby("cohort_idx"):
            idx = int(idx)
            rev = float(gg["spend"].sum())
            logos = int(gg["CustomerID"].nunique())
            capped = float(np.minimum(sub[idx].values, sub[0].values).sum()) if idx in sub.columns and 0 in sub.columns else 0.0
            rows.append(
                {
                    "cohort": cohort,
                    "cohort_idx": idx,
                    "logos0": logos0,
                    "revenue0": rev0,
                    "active_logos": logos,
                    "revenue": rev,
                    "logo_retention": logos / logos0 if logos0 else 0.0,
                    "nrr": rev / rev0 if rev0 else 0.0,
                    "grr": capped / rev0 if rev0 else 0.0,
                }
            )
    out = pd.DataFrame(rows).sort_values(["cohort", "cohort_idx"])
    return out


def agency_retention(retention):
    """Agency-level NRR / logo retention: revenue-weighted across cohorts
    with a month-0, at each cohort_idx (cohorts that reach that age)."""
    g = retention.groupby("cohort_idx").agg(
        revenue0=("revenue0", "sum"),
        revenue=("revenue", "sum"),
        logos0=("logos0", "sum"),
        active_logos=("active_logos", "sum"),
    )
    g["nrr"] = g["revenue"] / g["revenue0"]
    g["logo_retention"] = g["active_logos"] / g["logos0"]
    # GRR at agency level: weighted mean of cohort GRRs by revenue0.
    w = retention.groupby("cohort_idx").apply(
        lambda x: float((x["grr"] * x["revenue0"]).sum() / x["revenue0"].sum()),
        include_groups=False,
    )
    g["grr"] = w
    return g.reset_index()


def churn_and_ltv(retention, agency_revenue_monthly, assumptions):
    """Monthly logo churn (agency level) and LTV.

    Monthly churn = 1 - (active logos this month / active logos last
    month), averaged over months where both exist, using the cohort
    tables. LTV = avg monthly gross margin per client x (1 / churn).
    """
    monthly = retention.groupby("cohort_idx").agg(
        active_logos=("active_logos", "sum")
    )
    # Simpler, more direct churn: share of month-0 logos not active at
    # each age, averaged across cohorts weighted by logos0.
    by_age = retention.groupby("cohort_idx").apply(
        lambda x: 1.0 - float(x["active_logos"].sum() / x["logos0"].sum()),
        include_groups=False,
    )
    # Monthly churn rate: average increase in cumulative churn per month.
    ages = by_age.index.values
    if len(ages) > 1:
        monthly_churn = float(np.mean(np.diff(by_age.values) / np.diff(ages)))
        monthly_churn = max(monthly_churn, 0.001)
    else:
        monthly_churn = 0.05
    active_per_month = agency_revenue_monthly["active_clients"].mean()
    margin_per_client = (
        float(agency_revenue_monthly["agency_revenue"].mean())
        * float(assumptions["gross_margin_pct"])
        / max(active_per_month, 1)
    )
    lifetime_months = 1.0 / monthly_churn
    return {
        "monthly_logo_churn_rate": round(monthly_churn, 4),
        "avg_monthly_gross_margin_per_client": round(margin_per_client, 2),
        "expected_lifetime_months": round(lifetime_months, 1),
        "ltv": round(margin_per_client * lifetime_months, 2),
    }


def channel_summary(channel_spend, assumptions):
    """Spend, share, HHI, take rate and modelled ROI by channel."""
    tot = float(channel_spend["spend"].sum())
    g = channel_spend.groupby("channel").agg(spend=("spend", "sum")).reset_index()
    g["share"] = g["spend"] / tot
    g["take_rate"] = g["channel"].map(assumptions["take_rates"])
    g["agency_revenue"] = g["spend"] * g["take_rate"]
    g["modelled_roi"] = g["channel"].map(assumptions["channel_roi"])
    g["modelled_return"] = g["spend"] * g["modelled_roi"]
    g = g.sort_values("spend", ascending=False).reset_index(drop=True)
    hhi = float((g["share"] ** 2).sum())
    return g, {"total_spend": tot, "hhi": hhi,
        "top_channel": str(g.iloc[0]["channel"]), "top_share": float(g.iloc[0]["share"])}


def creator_summary(creator_payments):
    """Top-10 share, average price per creator by month, creators paid."""
    total = float(creator_payments["payment"].sum())
    by_creator = (
        creator_payments.groupby(["creator_id", "tier", "platform"])["payment"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    top10 = float(by_creator.head(10)["payment"].sum())
    by_month = (
        creator_payments.groupby("month")
        .agg(creator_spend=("payment", "sum"), paid_creators=("creator_id", "nunique"))
        .reset_index()
    )
    by_month["avg_price_per_creator"] = (
        by_month["creator_spend"] / by_month["paid_creators"]
    )
    return {
        "total_creator_spend": total,
        "top10_spend": top10,
        "top10_share": top10 / total if total else 0.0,
        "by_creator": by_creator,
        "by_month": by_month,
    }
