"""Load and clean Online Retail II. Real data only — see DATA_SOURCES.md.

Cleaning (brief, Week 1 Day 2): drop cancelled invoices (InvoiceNo
starting with 'C'), remove missing CustomerID, remove zero/negative
Quantity or UnitPrice. Revenue = Quantity x UnitPrice. Aggregate to
client-month. Select the top N clients by revenue (assumptions.yaml).
Row counts before/after cleaning are logged and returned.
"""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW = PROJECT_ROOT / "data" / "raw"


def cleaning_log(df_raw, df_clean, client_month, top_n):
    return {
        "raw_rows": int(len(df_raw)),
        "after_cancelled": None,  # filled by caller
        "clean_rows": int(len(df_clean)),
        "clients_clean": int(df_clean["CustomerID"].nunique()),
        "client_months_all": int(len(client_month)),
        "top_n_clients": int(top_n),
    }


def load_online_retail(top_n=30):
    """Returns (client_month_top30, client_month_all, log_dict)."""
    path = RAW / "Online_Retail_II.xlsx"
    df = pd.read_excel(path, sheet_name="Online Retail")
    log = {"raw_rows": int(len(df))}
    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")].copy()
    log["after_cancelled"] = int(len(df))
    df = df[df["CustomerID"].notna()].copy()
    log["after_missing_customer"] = int(len(df))
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
    log["clean_rows"] = int(len(df))
    df["revenue"] = df["Quantity"] * df["UnitPrice"]
    df["month"] = df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    df["CustomerID"] = df["CustomerID"].astype(int)
    client_month = (
        df.groupby(["CustomerID", "month"], as_index=False)["revenue"]
        .sum()
        .rename(columns={"revenue": "spend"})
    )
    log["clients_clean"] = int(client_month["CustomerID"].nunique())
    log["client_months_all"] = int(len(client_month))
    log["total_spend_all"] = round(float(client_month["spend"].sum()), 2)
    top = (
        client_month.groupby("CustomerID")["spend"]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
    )
    log["top_n_clients"] = int(top_n)
    log["top30_spend"] = round(float(top.sum()), 2)
    log["top30_share_pct"] = round(float(top.sum() / client_month["spend"].sum() * 100), 1)
    top30 = client_month[client_month["CustomerID"].isin(top.index)].copy()
    log["top30_client_months"] = int(len(top30))
    return top30, client_month, log


def load_reference_tables():
    """Small reference tables from the downloaded Kaggle files.

    Only used to document and check the modelled ranges — the pipeline
    totals come from Online Retail II, never from these files.
    """
    mmm = pd.read_csv(RAW / "Sample_Media_Spend_Data.csv")
    imp = mmm[["Google_Impressions", "Facebook_Impressions", "Affiliate_Impressions"]].sum()
    imp_share = (imp / imp.sum() * 100).round(1).to_dict()
    inf = pd.read_excel(RAW / "influencers.xlsx", sheet_name="Influencers")
    tier_price = (
        inf.groupby("Tier")["Avg_Cost_Per_Post"].median().astype(float).to_dict()
    )
    return {
        "mmm_rows": int(len(mmm)),
        "mmm_impression_share_pct": {k: float(v) for k, v in imp_share.items()},
        "influencer_rows": int(len(inf)),
        "tier_price_median": {k: float(v) for k, v in tier_price.items()},
    }
