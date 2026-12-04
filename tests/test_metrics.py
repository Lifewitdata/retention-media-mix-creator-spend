"""Metric tests, including the brief's worked example."""

import pandas as pd

from src.cohorts import assign_cohorts
from src.metrics import retention_table


def _worked_example_frame():
    """Brief worked example: 10 clients, 100,000 in month 0; month 6:
    7 remain paying 95,000, of which 15,000 is expansion.
    Bases: clients 1-5 pay 12,000 each (60,000), 6-7 pay 10,000 each
    (20,000), 8-10 pay 10,000 / 5,000 / 5,000 (20,000) = 100,000.
    Month 6: 1-5 pay 12,000 (60,000), 6 pays 20,000 (expansion 10,000),
    7 pays 15,000 (expansion 5,000) = 95,000. Capped total = 80,000."""
    base = {1: 12000, 2: 12000, 3: 12000, 4: 12000, 5: 12000,
            6: 10000, 7: 10000, 8: 10000, 9: 5000, 10: 5000}
    m6 = {1: 12000, 2: 12000, 3: 12000, 4: 12000, 5: 12000,
          6: 20000, 7: 15000}
    cohort = pd.Timestamp("2020-01-01")
    rows = [{"CustomerID": cid, "month": cohort, "spend": float(v)}
            for cid, v in base.items()]
    rows += [{"CustomerID": cid, "month": cohort + pd.DateOffset(months=6),
              "spend": float(v)} for cid, v in m6.items()]
    return pd.DataFrame(rows)


def test_worked_example_logo_nrr_grr():
    cm = assign_cohorts(_worked_example_frame())
    ret = retention_table(cm)
    m6 = ret[ret["cohort_idx"] == 6].iloc[0]
    assert abs(m6["logo_retention"] - 0.70) < 1e-9
    assert abs(m6["nrr"] - 0.95) < 1e-9
    assert abs(m6["grr"] - 0.80) < 1e-9


def test_grr_never_above_nrr_or_100():
    cm = assign_cohorts(_worked_example_frame())
    ret = retention_table(cm)
    assert (ret["grr"] <= 1.0 + 1e-9).all()
    assert (ret["grr"] <= ret["nrr"] + 1e-9).all()


def test_returning_client_stays_in_original_cohort():
    df = pd.DataFrame([
        {"CustomerID": 1, "month": pd.Timestamp("2020-01-01"), "spend": 100.0},
        {"CustomerID": 1, "month": pd.Timestamp("2020-04-01"), "spend": 50.0},
    ])
    cm = assign_cohorts(df)
    assert (cm["cohort"] == pd.Timestamp("2020-01-01")).all()
    assert cm.loc[cm["month"] == pd.Timestamp("2020-04-01"), "cohort_idx"].iloc[0] == 3
