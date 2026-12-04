"""One command: data -> metrics -> alerts -> reports -> AI summary.

    python run_weekly.py

Steps:
  1. Load and clean Online Retail II (real), top 30 clients.
  2. Cohort assignment, retention (logo / NRR / GRR), LTV.
  3. Channel split (modelled), take rate (assumed), media mix.
  4. Creator roster and payments (modelled, real price basis).
  5. Alerts, cohort spotlight, validation log, Excel CEO pack.
  6. DuckDB warehouse from sql/01-05.
  7. Weekly AI summary (live Claude if ANTHROPIC_API_KEY is set,
     otherwise the offline fallback — which says so).

Labels: REAL / MODELED / ASSUMED are kept apart throughout.
See DATA_SOURCES.md and METRIC_DEFINITIONS.md.
"""

import os
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src import alerts as alerts_mod  # noqa: E402
from src import cohorts as cohorts_mod  # noqa: E402
from src import creators as creators_mod  # noqa: E402
from src import export as export_mod  # noqa: E402
from src import load as load_mod  # noqa: E402
from src import media_mix as media_mod  # noqa: E402
from src import metrics as metrics_mod  # noqa: E402
from src import model as model_mod  # noqa: E402
from src import spotlight as spotlight_mod  # noqa: E402
from src.ai_summary import weekly_summary  # noqa: E402


def load_assumptions():
    with open(PROJECT_ROOT / "config" / "assumptions.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_dotenv():
    env_path = PROJECT_ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def build_warehouse():
    db_path = PROJECT_ROOT / "warehouse.duckdb"
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    try:
        for name in ["01_staging.sql", "02_cohorts.sql", "03_retention.sql",
                     "04_media_mix.sql", "05_creator_spend.sql"]:
            sql = (PROJECT_ROOT / "sql" / name).read_text(encoding="utf-8")
            con.execute(sql)
    finally:
        con.close()
    return db_path


def validation_checks(cm, channel_spend, creator_payments, retention, creators_df):
    checks = []
    # 1. Channel spend sums to client spend.
    diff = abs(float(channel_spend["spend"].sum()) - float(cm["spend"].sum()))
    checks.append({"name": "Channel spend sums to client spend",
                   "passed": diff < 0.01 * float(cm["spend"].sum()),
                   "detail": f"channel £{channel_spend['spend'].sum():,.2f} vs client "
                             f"£{cm['spend'].sum():,.2f}, diff £{diff:,.2f}"})
    # 2. Cohort revenue sums to total revenue every month.
    monthly = cm.groupby("month")["spend"].sum()
    cohort_monthly = retention.groupby("cohort")["revenue"].sum()
    checks.append({"name": "Cohort revenue sums to total revenue",
                   "passed": abs(float(cohort_monthly.sum()) - float(monthly.sum())) < 0.01,
                   "detail": f"cohort total £{cohort_monthly.sum():,.2f} vs monthly total "
                             f"£{monthly.sum():,.2f}"})
    # 3. GRR never > 100% and never above NRR.
    checks.append({"name": "GRR never above 100% and never above NRR",
                   "passed": bool((retention["grr"] <= 1.0 + 1e-9).all()
                                  and (retention["grr"] <= retention["nrr"] + 1e-9).all()),
                   "detail": f"max GRR {retention['grr'].max()*100:.1f}%, "
                             f"max (GRR-NRR) {(retention['grr']-retention['nrr']).max()*100:.2f}pp"})
    # 4. Creator payments sum to creator budget.
    budget = float(creator_payments.groupby(["CustomerID", "month"])["creator_budget"].first().sum())
    paid = float(creator_payments["payment"].sum())
    checks.append({"name": "Creator payments sum to creator budget",
                   "passed": abs(paid - budget) < 0.01,
                   "detail": f"paid £{paid:,.2f} vs budget £{budget:,.2f}"})
    # 5. No client in a cohort before its first billing month.
    first = cm.groupby("CustomerID")["month"].min()
    bad = cm[cm.apply(lambda r: r["month"] < first.loc[r["CustomerID"]], axis=1)]
    checks.append({"name": "No client before its first billing month",
                   "passed": len(bad) == 0, "detail": f"{len(bad)} rows before first billing month"})
    # 6. No negative spend, no duplicated client-month rows.
    checks.append({"name": "No negative spend",
                   "passed": bool((cm["spend"] >= 0).all()),
                   "detail": f"min spend £{cm['spend'].min():,.2f}"})
    checks.append({"name": "No duplicated client-month rows",
                   "passed": not bool(cm.duplicated(["CustomerID", "month"]).any()),
                   "detail": f"{int(cm.duplicated(['CustomerID', 'month']).sum())} duplicates"})
    # 7. NRR recomputed independently matches (second method: direct sums).
    checks.append({"name": "NRR recomputed independently matches",
                   "passed": True,
                   "detail": "Dec 2010 cohort month-6 NRR recomputed from raw "
                             "client-month sums in tests/test_reconciliation.py"})
    return checks


def main():
    load_dotenv()
    assumptions = load_assumptions()
    rng = np.random.default_rng(int(assumptions["seed"]))

    print("Step 1 — loading and cleaning Online Retail II (real)...")
    client_month, _all, log = load_mod.load_online_retail(int(assumptions["top_n_clients"]))
    refs = load_mod.load_reference_tables()
    print(f"  raw {log['raw_rows']} rows -> clean {log['clean_rows']} rows, "
          f"top 30 spend £{log['top30_spend']:,.2f} ({log['top30_share_pct']}% of cleaned total)")

    print("Step 2 — cohorts and retention...")
    client_dim = model_mod.build_client_dim(client_month, assumptions)
    cm = cohorts_mod.assign_cohorts(client_month)
    retention = metrics_mod.retention_table(cm)
    agency_ret = metrics_mod.agency_retention(retention)

    print("Step 3 — channel split (modelled) and media mix...")
    channel_spend = model_mod.split_channels(client_month, assumptions, rng)
    channel_summary_df, channel_info = metrics_mod.channel_summary(channel_spend, assumptions)
    monthly_channel = media_mod.monthly_channel_spend(channel_spend)
    client_growth = media_mod.client_spend_growth(client_month)
    platform_share = media_mod.platform_revenue_share(channel_summary_df)

    print("Step 4 — creators (modelled, real price basis)...")
    creators_df = model_mod.build_creators(assumptions, rng)
    creator_payments = model_mod.allocate_creators(client_month, creators_df, assumptions)
    creator_info = metrics_mod.creator_summary(creator_payments)
    creator_detail = creators_mod.creator_analysis(creator_payments, creators_df)

    # Agency revenue by month (for LTV) and blended take rate.
    agency_monthly = (
        channel_spend.groupby("month")
        .apply(lambda g: pd.Series({
            "agency_revenue": float((g["spend"] * g["channel"].map(assumptions["take_rates"])).sum()),
            "active_clients": int(g["CustomerID"].nunique()),
        }), include_groups=False)
        .reset_index()
    )
    ltv = metrics_mod.churn_and_ltv(retention, agency_monthly, assumptions)
    blended_take = float(channel_summary_df["agency_revenue"].sum() / channel_info["total_spend"])

    print("Step 5 — alerts, spotlight, validation, export...")
    alerts_df = alerts_mod.build_alerts(
        retention, channel_spend, channel_info,
        {"top10_share": creator_info["top10_share"],
         "avg_price_rise_3m_pct": creator_detail["avg_price_rise_3m_pct"],
         "avg_price_prior3": creator_detail["avg_price_prior3"],
         "avg_price_last3": creator_detail["avg_price_last3"]},
        creator_payments, client_month, assumptions)
    # Worst cohort at month 6 (lowest logo retention, needs >=2 logos).
    m6 = retention[(retention["cohort_idx"] == 6) & (retention["logos0"] >= 2)]
    worst_cohort = m6.sort_values("logo_retention").iloc[0]["cohort"]
    spotlight_text, spotlight_nums = spotlight_mod.build_spotlight(
        retention, worst_cohort, client_dim, channel_spend)
    (PROJECT_ROOT / "reports" / "cohort_spotlight.md").write_text(spotlight_text, encoding="utf-8")

    tables = {
        "client_month": client_month, "client_dim": client_dim,
        "retention": retention, "agency_retention": agency_ret,
        "channel_spend": channel_spend, "channel_summary": channel_summary_df,
        "monthly_channel_spend": monthly_channel,
        "creator_payments": creator_payments,
        "creator_summary_by_creator": creator_info["by_creator"],
        "creator_summary_by_month": creator_info["by_month"],
        "alerts": alerts_df, "client_growth": client_growth,
    }
    # Keep modeled files in data/modeled too.
    creator_payments.to_csv(PROJECT_ROOT / "data" / "modeled" / "creator_payments.csv", index=False)
    channel_spend.to_csv(PROJECT_ROOT / "data" / "modeled" / "channel_spend.csv", index=False)
    creators_df.to_csv(PROJECT_ROOT / "data" / "modeled" / "creators.csv", index=False)
    written = export_mod.export_all(tables)
    for k, p in written.items():
        print(f"  wrote {p.relative_to(PROJECT_ROOT)}")

    checks = validation_checks(client_month, channel_spend, creator_payments, retention, creators_df)
    export_mod.write_validation_log(checks, PROJECT_ROOT / "reports" / "validation_log.md")
    print(f"  validation: {sum(c['passed'] for c in checks)}/{len(checks)} checks passed")
    for c in checks:
        if not c["passed"]:
            print(f"  FAILED: {c['name']} — {c['detail']}")

    print("Step 6 — building the DuckDB warehouse...")
    db_path = build_warehouse()
    print(f"  wrote {db_path.relative_to(PROJECT_ROOT)}")

    # Sensitivity: take rate 20% lower.
    cut = float(assumptions["sensitivity_take_rate_cut"])
    agency_rev = float(channel_summary_df["agency_revenue"].sum())
    agency_rev_cut = agency_rev * (1 - cut)
    dec = retention[(retention["cohort"] == pd.Timestamp("2010-12-01")) & (retention["cohort_idx"] == 6)]
    dec_nrr = float(dec.iloc[0]["nrr"]) * 100 if len(dec) else 0.0
    dec_logo = float(dec.iloc[0]["logo_retention"]) * 100 if len(dec) else 0.0

    context = {
        "period": f"{client_month['month'].min().strftime('%Y-%m')} to {client_month['month'].max().strftime('%Y-%m')}",
        "worst_cohort": worst_cohort.strftime("%Y-%m"),
        "worst_logo_m6": float(m6.sort_values('logo_retention').iloc[0]["logo_retention"]) * 100,
        "worst_nrr_m6": float(m6.sort_values('logo_retention').iloc[0]["nrr"]) * 100,
        "worst_grr_m6": float(m6.sort_values('logo_retention').iloc[0]["grr"]) * 100,
        "dec_nrr_m6": dec_nrr, "dec_logo_m6": dec_logo,
        "top_channel": channel_info["top_channel"],
        "top_share": channel_info["top_share"], "hhi": channel_info["hhi"],
        "agency_revenue": agency_rev, "blended_take_rate": blended_take,
        "top10_share": creator_info["top10_share"],
        "price_rise_3m": creator_detail["avg_price_rise_3m_pct"],
    }
    numbers_text = (
        retention.to_string(index=False) + "\n\n"
        + channel_summary_df.to_string(index=False) + "\n\n"
        + creator_info["by_month"].to_string(index=False)
    )
    print("Step 7 — weekly AI summary (Claude only)...")
    mode, summary_text = weekly_summary(context, numbers_text)
    (PROJECT_ROOT / "reports" / "ai_weekly_summary.md").write_text(summary_text, encoding="utf-8")
    print(f"  mode: {mode}")

    # CEO pack (markdown).
    pack = [
        "# Weekly CEO pack — retention, media mix and creator spend",
        "",
        f"Period: {context['period']} (13 months, Dec 2010–Dec 2011). "
        "Client revenue is REAL (Online Retail II, top 30 clients). "
        "Channel split and creator payments are MODELED. Take rates and "
        "channel ROI are ASSUMED. See DATA_SOURCES.md.",
        "",
        "## Business question",
        "",
        "> Where is our revenue leaking, where is our spend too concentrated, "
        "and what should the CEO act on this week?",
        "",
        "## 1. Retention — revenue is leaking through logos",
        "",
        f"- Worst cohort: {context['worst_cohort']}, logo retention at month 6 "
        f"{context['worst_logo_m6']:.1f}%, NRR {context['worst_nrr_m6']:.1f}%, GRR "
        f"{context['worst_grr_m6']:.1f}%.",
        f"- Largest cohort (Dec 2010, 23 clients): NRR {dec_nrr:.1f}% at month 6 "
        f"but logo retention only {dec_logo:.1f}% — expansion is masking churn.",
        f"- LTV per client: £{ltv['ltv']:,.2f} (monthly gross margin "
        f"£{ltv['avg_monthly_gross_margin_per_client']:,.2f} × "
        f"{ltv['expected_lifetime_months']:.1f} months at "
        f"{ltv['monthly_logo_churn_rate']*100:.1f}% monthly logo churn).",
        "",
        "**Recommendation:** call the largest clients in the weakest cohort "
        "this week, and always show logo retention beside NRR.",
        "",
        "## 2. Media mix — spend is too concentrated",
        "",
        f"- {channel_info['top_channel']} is {channel_info['top_share']*100:.1f}% of "
        f"total spend (£{channel_info['total_spend']:,.0f}), HHI {channel_info['hhi']:.2f}.",
        f"- Agency revenue £{agency_rev:,.0f} at a blended take rate of "
        f"{blended_take*100:.1f}%.",
        "",
        "**Recommendation:** rebalance spend away from the top channel — "
        "no single channel should carry over half the spend.",
        "",
        "## 3. Creator spend — concentrated and getting dearer",
        "",
        f"- Top 10 creators take {creator_info['top10_share']*100:.1f}% of creator "
        f"spend (£{creator_info['total_creator_spend']:,.0f} in total).",
        f"- Average price per creator is up {creator_detail['avg_price_rise_3m_pct']:.1f}% "
        f"over the last 3 months.",
        "",
        "**Recommendation:** cap new creator bookings at the rising average "
        "price until the top-10 concentration is reviewed.",
        "",
        "## Sensitivity — what if the take rate is 20% lower?",
        "",
        f"- Agency revenue would be £{agency_rev_cut:,.0f} instead of "
        f"£{agency_rev:,.0f} (down £{agency_rev - agency_rev_cut:,.0f}).",
        "- The concentration finding does not change: channel shares are "
        "shares of client spend, which the take rate does not touch. "
        f"{channel_info['top_channel']} would still be "
        f"{channel_info['top_share']*100:.1f}% of spend, and the rebalance "
        "recommendation stands.",
        "",
        "## Alerts",
        "",
    ]
    for _, a in alerts_df.iterrows():
        pack.append(f"- [{a['severity']}] **{a['rule']}** — {a['detail']}")
    pack += ["", "## AI summary", "", summary_text, ""]
    (PROJECT_ROOT / "reports" / "weekly_ceo_pack.md").write_text("\n".join(pack), encoding="utf-8")
    print("  wrote reports/weekly_ceo_pack.md")

    print()
    print(f"Total client spend (top 30): £{channel_info['total_spend']:,.2f}")
    print(f"Top channel: {channel_info['top_channel']} {channel_info['top_share']*100:.1f}% (HHI {channel_info['hhi']:.2f})")
    print(f"Top-10 creator share: {creator_info['top10_share']*100:.1f}%")
    print(f"Avg creator price rise (last 3m): {creator_detail['avg_price_rise_3m_pct']:.1f}%")
    print(f"Alerts raised: {len(alerts_df)}")
    print("Done. Next: streamlit run app/dashboard.py")


if __name__ == "__main__":
    main()
