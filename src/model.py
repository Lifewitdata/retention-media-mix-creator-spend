"""Data model: client dimension, channel split, creator roster.

One total flows through everything: client-month spend (REAL, from
Online Retail II) -> channel split (MODELED) -> take rate (ASSUMED)
-> agency revenue, and a creator share of the same spend (MODELED)
-> creator payments. Channel spend sums back to client spend and
creator payments sum back to the creator budget; both are tested.
"""

import numpy as np
import pandas as pd


def build_client_dim(client_month, assumptions):
    """Top-30 clients with a deterministic department/leader assignment.

    The real data has no department field — this assignment is MODELED
    and labelled as such. Rank 1 is the biggest client.
    """
    totals = (
        client_month.groupby("CustomerID")["spend"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    totals["revenue_rank"] = np.arange(1, len(totals) + 1)
    departments = list(assumptions["departments"].keys())
    leaders = assumptions["departments"]
    totals["department"] = [departments[(r - 1) % len(departments)] for r in totals["revenue_rank"]]
    totals["leader"] = totals["department"].map(leaders)
    totals["client_name"] = "Client " + totals["CustomerID"].astype(str)
    return totals[
        ["CustomerID", "client_name", "revenue_rank", "department", "leader", "spend"]
    ].rename(columns={"spend": "total_spend"})


def split_channels(client_month, assumptions, rng):
    """Split each client-month's spend across the 5 channels.

    Base shares from assumptions.yaml with Dirichlet noise per
    client-month. Shares are renormalised so each row sums to exactly
    the client-month spend.
    """
    channels = assumptions["channels"]
    base = np.array([assumptions["channel_base_shares"][c] for c in channels], dtype=float)
    alpha = float(assumptions["channel_noise_alpha"])
    rows = []
    for _, r in client_month.iterrows():
        shares = rng.dirichlet(base * alpha)
        shares = shares / shares.sum()
        for ch, s in zip(channels, shares):
            rows.append(
                {
                    "CustomerID": int(r["CustomerID"]),
                    "month": r["month"],
                    "channel": ch,
                    "share": float(s),
                    "spend": float(r["spend"] * s),
                }
            )
    return pd.DataFrame(rows)


def build_creators(assumptions, rng):
    """80 creators. Tier prices are REAL (Kaggle influencer file);
    the roster itself and the price growth are MODELED."""
    tiers = assumptions["creator_tiers"]
    platforms = assumptions["creator_platforms"]
    # Platform mix from the real influencer ROI file: Instagram 39.9%,
    # YouTube 30.1%, TikTok 20.0% (Twitter 10% split across the three).
    platform_weights = np.array([0.45, 0.25, 0.30])
    rows = []
    i = 0
    for tier, cfg in tiers.items():
        for _ in range(int(cfg["count"])):
            i += 1
            rows.append(
                {
                    "creator_id": f"CR{i:03d}",
                    "creator_name": f"Creator {i:03d}",
                    "tier": tier,
                    "platform": str(rng.choice(platforms, p=platform_weights)),
                    "price_per_post": float(cfg["price_per_post"]),
                    "posts_per_month": int(cfg["posts_per_month"]),
                    # Zipf weight: rank 1 is the biggest earner.
                    "weight": float(1.0 / (i ** float(assumptions["creator_zipf_exponent"]))),
                }
            )
    creators = pd.DataFrame(rows)
    creators["weight"] = creators["weight"] / creators["weight"].sum()
    return creators


def allocate_creators(client_month, creators, assumptions):
    """Allocate each client-month's creator budget to creators.

    Creator budget = creator_share (rising 0.15 -> 0.24 over the
    months) x client spend. Payments are the budget x creator weight,
    so they sum exactly back to the budget. The monthly price factor
    (1.04 ^ month index) is recorded per payment so the rising average
    price is visible in the data, not just in a chart.
    """
    months = sorted(client_month["month"].unique())
    month_idx = {m: k for k, m in enumerate(months)}
    share_start = float(assumptions["creator_share_start"])
    share_end = float(assumptions["creator_share_end"])
    growth = float(assumptions["creator_price_growth_monthly"])
    n_months = max(len(months) - 1, 1)
    rows = []
    for _, r in client_month.iterrows():
        k = month_idx[r["month"]]
        share = share_start + (share_end - share_start) * k / n_months
        budget = float(r["spend"] * share)
        price_factor = (1.0 + growth) ** k
        for _, c in creators.iterrows():
            pay = budget * float(c["weight"])
            if pay <= 0:
                continue
            rows.append(
                {
                    "CustomerID": int(r["CustomerID"]),
                    "month": r["month"],
                    "creator_id": c["creator_id"],
                    "tier": c["tier"],
                    "platform": c["platform"],
                    "creator_budget": budget,
                    "payment": pay,
                    "price_factor": price_factor,
                    "price_per_post_month": float(c["price_per_post"]) * price_factor,
                }
            )
    return pd.DataFrame(rows)
