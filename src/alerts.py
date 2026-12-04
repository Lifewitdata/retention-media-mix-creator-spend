"""Alert rules. Thresholds live in config/assumptions.yaml.

Every planted finding must trigger an alert — the tests check that.
"""

import pandas as pd


def build_alerts(retention, channel_spend, channel_info, creator_info,
                 creator_payments, client_month, assumptions):
    th = assumptions["alerts"]
    alerts = []

    def add(rule, severity, detail):
        alerts.append({"rule": rule, "severity": severity, "detail": detail})

    # 1. Channel concentration: >50% of a client's spend, or >45% of total.
    total_spend = float(channel_spend["spend"].sum())
    by_client_channel = channel_spend.groupby(["CustomerID", "channel"])["spend"].sum()
    by_client_total = channel_spend.groupby("CustomerID")["spend"].sum()
    worst_client = 0.0
    worst_detail = ""
    for (cid, ch), v in by_client_channel.items():
        share = float(v) / float(by_client_total.loc[cid])
        if share > worst_client:
            worst_client, worst_detail = share, f"Client {cid}: {ch} is {share*100:.1f}% of its spend"
    if channel_info["top_share"] > th["channel_total_pct"]:
        add("channel_concentration_total", "high",
            f"{channel_info['top_channel']} is {channel_info['top_share']*100:.1f}% of total spend "
            f"(threshold {th['channel_total_pct']*100:.0f}%)")
    if worst_client > th["channel_client_pct"]:
        add("channel_concentration_client", "high",
            f"{worst_detail} (threshold {th['channel_client_pct']*100:.0f}%)")

    # 2. Logo retention below the month-6 floor, per cohort.
    m6 = retention[retention["cohort_idx"] == 6]
    for _, r in m6.iterrows():
        if r["logo_retention"] < th["logo_retention_month6_floor"]:
            add("logo_retention_month6_floor", "high",
                f"Cohort {r['cohort'].strftime('%Y-%m')}: logo retention at month 6 is "
                f"{r['logo_retention']*100:.1f}% (floor {th['logo_retention_month6_floor']*100:.0f}%, "
                f"{int(r['active_logos'])} of {int(r['logos0'])} logos)")

    # 3. Expansion masking churn: NRR > 100% while logo retention falls.
    for cohort, g in retention.groupby("cohort"):
        g = g.sort_values("cohort_idx")
        m6row = g[g["cohort_idx"] == 6]
        last = g.iloc[-1]
        if len(m6row) and float(m6row.iloc[0]["nrr"]) > 1.0 and float(m6row.iloc[0]["logo_retention"]) < th["nrr_mask_logo_month6_threshold"]:
            add("expansion_masking_churn", "high",
                f"Cohort {cohort.strftime('%Y-%m')}: NRR at month 6 is "
                f"{float(m6row.iloc[0]['nrr'])*100:.1f}% but logo retention is only "
                f"{float(m6row.iloc[0]['logo_retention'])*100:.1f}% — expansion is hiding logo losses")
        if float(g["nrr"].max()) > 1.0 and float(last["logo_retention"]) < th["nrr_mask_logo_threshold"]:
            add("expansion_masking_churn_final", "medium",
                f"Cohort {cohort.strftime('%Y-%m')}: NRR peaked at "
                f"{float(g['nrr'].max())*100:.1f}% while logo retention at the last month is "
                f"{float(last['logo_retention'])*100:.1f}%")

    # 4. Top-10 creators above 40% of creator spend.
    if creator_info["top10_share"] > th["top10_creator_pct"]:
        add("creator_concentration_top10", "high",
            f"Top 10 creators take {creator_info['top10_share']*100:.1f}% of creator spend "
            f"(threshold {th['top10_creator_pct']*100:.0f}%)")

    # 5. Average price per creator up > threshold over the last 3 months.
    rise = creator_info["avg_price_rise_3m_pct"] / 100.0
    if rise > th["avg_price_rise_3m_pct"]:
        add("creator_price_rising", "medium",
            f"Average price per creator up {creator_info['avg_price_rise_3m_pct']:.1f}% over the "
            f"last 3 months vs the prior 3 (£{creator_info['avg_price_prior3']:,.0f} to "
            f"£{creator_info['avg_price_last3']:,.0f}, threshold {th['avg_price_rise_3m_pct']*100:.0f}%)")

    # 6. Client spend down > threshold vs its trailing 3-month average.
    cm = client_month.sort_values(["CustomerID", "month"]).copy()
    for cid, g in cm.groupby("CustomerID"):
        g = g.reset_index(drop=True)
        if len(g) < 4:
            continue
        last = float(g["spend"].iloc[-1])
        trail = float(g["spend"].iloc[-4:-1].mean())
        if trail and (last - trail) / trail < -th["client_spend_drop_pct"]:
            add("client_spend_drop", "medium",
                f"Client {int(cid)}: spend in the last month (£{last:,.0f}) is down "
                f"{(trail-last)/trail*100:.1f}% vs its trailing 3-month average (£{trail:,.0f})")
    return pd.DataFrame(alerts)
