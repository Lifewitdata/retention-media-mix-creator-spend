"""Media mix: spend by channel, growth, concentration, platform share."""

import pandas as pd


def monthly_channel_spend(channel_spend):
    return (
        channel_spend.groupby(["month", "channel"], as_index=False)["spend"]
        .sum()
        .sort_values(["month", "channel"])
    )


def client_spend_growth(client_month):
    """Spend growth by client: last 3 months vs prior 3 months."""
    cm = client_month.sort_values(["CustomerID", "month"]).copy()
    rows = []
    for cid, g in cm.groupby("CustomerID"):
        g = g.reset_index(drop=True)
        if len(g) < 6:
            continue
        last3 = float(g["spend"].tail(3).sum())
        prior3 = float(g["spend"].iloc[-6:-3].sum())
        rows.append(
            {
                "CustomerID": int(cid),
                "last3_spend": last3,
                "prior3_spend": prior3,
                "growth_pct": (last3 - prior3) / prior3 if prior3 else 0.0,
            }
        )
    return pd.DataFrame(rows)


def platform_revenue_share(channel_summary_df):
    """Agency revenue share by channel (the 'platform revenue share')."""
    tot = float(channel_summary_df["agency_revenue"].sum())
    out = channel_summary_df[["channel", "agency_revenue"]].copy()
    out["revenue_share"] = out["agency_revenue"] / tot if tot else 0.0
    return out.sort_values("agency_revenue", ascending=False)
