"""Alert tests — every planted finding must trigger an alert."""

from pathlib import Path

import pandas as pd
import pytest

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"
REPORTS = Path(__file__).resolve().parents[1] / "reports"


def _load(name):
    p = PROCESSED / f"{name}.csv"
    if not p.exists():
        pytest.skip(f"{name}.csv not built yet — run python run_weekly.py first")
    return pd.read_csv(p)


def test_planted_finding_channel_concentration_alert():
    alerts = _load("alerts")
    assert "channel_concentration_total" in set(alerts["rule"]), alerts["rule"].tolist()
    ch = _load("channel_summary")
    assert float(ch["share"].max()) > 0.55, "top channel should be 55-60% of spend"
    assert float(ch["share"].max()) < 0.65


def test_planted_finding_worst_cohort_alert():
    alerts = _load("alerts")
    assert "logo_retention_month6_floor" in set(alerts["rule"])
    ret = _load("retention")
    m6 = ret[ret["cohort_idx"] == 6]
    assert float(m6["logo_retention"].min()) < 0.70


def test_planted_finding_expansion_masking_churn_alert():
    alerts = _load("alerts")
    rules = set(alerts["rule"])
    assert "expansion_masking_churn" in rules or "expansion_masking_churn_final" in rules


def test_planted_finding_creator_concentration_and_price_alerts():
    alerts = _load("alerts")
    rules = set(alerts["rule"])
    assert "creator_concentration_top10" in rules
    assert "creator_price_rising" in rules
    by_month = _load("creator_summary_by_month")
    assert float(by_month["avg_price_per_creator"].iloc[-1]) > float(
        by_month["avg_price_per_creator"].iloc[0]
    )


def test_client_spend_drop_alert_exists():
    alerts = _load("alerts")
    assert "client_spend_drop" in set(alerts["rule"])


def test_validation_log_all_pass():
    log = REPORTS / "validation_log.md"
    if not log.exists():
        pytest.skip("validation_log.md not built yet — run python run_weekly.py first")
    text = log.read_text(encoding="utf-8")
    assert "- [FAIL]" not in text
    assert text.count("[PASS]") >= 7
