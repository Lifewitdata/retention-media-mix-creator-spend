"""Creator analysis: who we pay, average price, concentration."""

import pandas as pd


def creator_analysis(creator_payments, creators):
    """Top creators, share, average price over time, multi-client creators."""
    by_creator = (
        creator_payments.groupby(["creator_id", "tier", "platform"])
        .agg(total_paid=("payment", "sum"), clients=("CustomerID", "nunique"),
             months_paid=("month", "nunique"))
        .sort_values("total_paid", ascending=False)
        .reset_index()
    )
    by_creator = by_creator.merge(
        creators[["creator_id", "creator_name"]], on="creator_id", how="left"
    )
    by_month = (
        creator_payments.groupby("month")
        .agg(creator_spend=("payment", "sum"), paid_creators=("creator_id", "nunique"))
        .reset_index()
    )
    by_month["avg_price_per_creator"] = (
        by_month["creator_spend"] / by_month["paid_creators"]
    )
    # Price trend: last 3 months vs prior 3 months, on avg price.
    if len(by_month) >= 6:
        last3 = float(by_month["avg_price_per_creator"].tail(3).mean())
        prior3 = float(by_month["avg_price_per_creator"].iloc[-6:-3].mean())
        price_rise_3m = (last3 - prior3) / prior3 if prior3 else 0.0
    else:
        last3 = prior3 = price_rise_3m = 0.0
    multi = int((by_creator["clients"] > 1).sum())
    return {
        "by_creator": by_creator,
        "by_month": by_month,
        "creators_paid_by_multiple_clients": multi,
        "avg_price_last3": round(last3, 2),
        "avg_price_prior3": round(prior3, 2),
        "avg_price_rise_3m_pct": round(price_rise_3m * 100, 1),
    }
