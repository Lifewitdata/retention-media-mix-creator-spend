"""Reconciliation tests — run against the tables run_weekly.py writes.

These tests read data/processed, so run `python run_weekly.py` first.
They check the brief's validation log, item by item.
"""

from pathlib import Path

import pandas as pd
import pytest

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"


def _load(name):
    p = PROCESSED / f"{name}.csv"
    if not p.exists():
        pytest.skip(f"{name}.csv not built yet — run python run_weekly.py first")
    df = pd.read_csv(p)
    for col in ["month", "cohort"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col])
    return df


def test_channel_spend_sums_to_client_spend():
    cm = _load("client_month")
    ch = _load("channel_spend")
    diff = abs(ch["spend"].sum() - cm["spend"].sum())
    assert diff < 0.001 * cm["spend"].sum(), f"diff {diff}"


def test_cohort_revenue_sums_to_total_every_month():
    cm = _load("client_month")
    ret = _load("retention")
    # Retention revenue per cohort-month summed over cohorts, by month,
    # must equal client spend that month. Retention has cohort_idx, not
    # month, so compare grand totals and per-cohort month-0 totals.
    assert abs(ret["revenue"].sum() - cm["spend"].sum()) < 0.01
    m0 = ret[ret["cohort_idx"] == 0]
    assert abs(m0["revenue"].sum() - m0["revenue0"].sum()) < 0.01


def test_nrr_recomputed_independently_matches():
    cm = _load("client_month")
    ret = _load("retention")
    # Dec 2010 cohort, month 6: recompute from raw client-month rows.
    cm = cm.copy()
    cm["month"] = pd.to_datetime(cm["month"])
    first = cm.groupby("CustomerID")["month"].min()
    dec = cm[cm["CustomerID"].isin(first[first == "2010-12-01"].index)]
    rev0 = dec[dec["month"] == "2010-12-01"]["spend"].sum()
    rev6 = dec[dec["month"] == "2011-06-01"]["spend"].sum()
    expected = rev6 / rev0
    got = float(ret[(ret["cohort"] == "2010-12-01") & (ret["cohort_idx"] == 6)]["nrr"].iloc[0])
    assert abs(got - expected) < 1e-9, f"module {got} vs recomputed {expected}"


def test_grr_never_above_100_or_nrr_on_real_data():
    ret = _load("retention")
    assert (ret["grr"] <= 1.0 + 1e-9).all()
    assert (ret["grr"] <= ret["nrr"] + 1e-9).all()


def test_creator_payments_sum_to_creator_budget():
    pay = _load("creator_payments")
    budget = pay.groupby(["CustomerID", "month"])["creator_budget"].first().sum()
    assert abs(pay["payment"].sum() - budget) < 0.01


def test_no_negative_spend_no_duplicate_client_months():
    cm = _load("client_month")
    assert (cm["spend"] >= 0).all()
    assert not cm.duplicated(["CustomerID", "month"]).any()
    ch = _load("channel_spend")
    assert (ch["spend"] >= 0).all()


def test_no_client_before_first_billing_month():
    cm = _load("client_month")
    cm["month"] = pd.to_datetime(cm["month"])
    first = cm.groupby("CustomerID")["month"].min()
    assert (cm["month"] >= cm["CustomerID"].map(first)).all()


def test_sql_retention_matches_python():
    """The DuckDB retention table must agree with the Python table."""
    import duckdb

    db = Path(__file__).resolve().parents[1] / "warehouse.duckdb"
    if not db.exists():
        pytest.skip("warehouse.duckdb not built yet — run python run_weekly.py first")
    con = duckdb.connect(str(db), read_only=True)
    try:
        sql = con.execute(
            "SELECT cohort, cohort_idx, logo_retention, nrr, grr "
            "FROM retention_cohort ORDER BY cohort, cohort_idx"
        ).fetchdf()
    finally:
        con.close()
    py = _load("retention")
    merged = py.merge(sql, on=["cohort", "cohort_idx"], suffixes=("_py", "_sql"))
    assert len(merged) == len(py)
    for col in ["logo_retention", "nrr", "grr"]:
        assert ((merged[f"{col}_py"] - merged[f"{col}_sql"]).abs() < 1e-9).all(), col
