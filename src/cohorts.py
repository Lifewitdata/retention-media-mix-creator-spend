"""Cohort assignment and cohort matrices.

Cohort = month a client was first billed. A client returning after a
gap stays in the original cohort. Active = billed revenue > 0 in the
month. Churned = 3 consecutive zero months (assumptions.yaml).
"""

import pandas as pd


def assign_cohorts(client_month):
    """Adds cohort (first billed month) and cohort_idx (months since cohort)."""
    cm = client_month.copy()
    first = cm.groupby("CustomerID")["month"].min().rename("cohort")
    cm = cm.join(first, on="CustomerID")
    cm["cohort_idx"] = (
        (cm["month"].dt.year - cm["cohort"].dt.year) * 12
        + (cm["month"].dt.month - cm["cohort"].dt.month)
    )
    return cm


def cohort_revenue_matrix(cm):
    """Revenue per cohort per cohort_idx, with 0 filled for missing months."""
    piv = cm.pivot_table(
        index="cohort", columns="cohort_idx", values="spend", aggfunc="sum", fill_value=0.0
    )
    return piv


def cohort_logo_matrix(cm):
    """Active logos per cohort per cohort_idx."""
    piv = cm.pivot_table(
        index="cohort", columns="cohort_idx", values="CustomerID",
        aggfunc="nunique", fill_value=0,
    )
    return piv


def cohort_sizes(cm):
    """Logos and month-0 revenue per cohort."""
    m0 = cm[cm["cohort_idx"] == 0].groupby("cohort").agg(
        logos0=("CustomerID", "nunique"), revenue0=("spend", "sum")
    )
    return m0
