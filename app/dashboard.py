"""Self-serve dashboard — one page, four tabs.

Labels on the page: client revenue is REAL (Online Retail II),
channel split and creator payments are MODELED, take rates and
channel ROI are ASSUMED. Nothing here is real agency billing data.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED = PROJECT_ROOT / "data" / "processed"
REPORTS = PROJECT_ROOT / "reports"


@st.cache_data
def load():
    return {
        "retention": pd.read_csv(PROCESSED / "retention.csv", parse_dates=["cohort"]),
        "agency": pd.read_csv(PROCESSED / "agency_retention.csv"),
        "channel": pd.read_csv(PROCESSED / "channel_summary.csv"),
        "monthly_channel": pd.read_csv(
            PROCESSED / "monthly_channel_spend.csv", parse_dates=["month"]
        ),
        "creators": pd.read_csv(PROCESSED / "creator_summary_by_creator.csv"),
        "creator_month": pd.read_csv(
            PROCESSED / "creator_summary_by_month.csv", parse_dates=["month"]
        ),
        "alerts": pd.read_csv(PROCESSED / "alerts.csv"),
        "client_dim": pd.read_csv(PROCESSED / "client_dim.csv"),
    }


st.set_page_config(page_title="Retention, Media Mix & Creator Spend", layout="wide")
st.title("Retention, media mix and creator spend")
st.caption(
    "Client revenue is REAL (Online Retail II, top 30 clients). "
    "Channel split and creator payments are MODELED. "
    "Take rates and channel ROI are ASSUMED. See DATA_SOURCES.md."
)
d = load()

with st.sidebar:
    st.header("Filters")
    cohorts = sorted(d["retention"]["cohort"].unique())
    cohort_sel = st.multiselect("Cohort", cohorts, default=cohorts)
    depts = sorted(d["client_dim"]["department"].unique())
    dept_sel = st.multiselect("Department", depts, default=depts)
    clients = sorted(d["client_dim"]["CustomerID"].unique())
    client_sel = st.multiselect("Client", clients, default=clients)
    channels = sorted(d["channel"]["channel"].unique())
    channel_sel = st.multiselect("Channel", channels, default=channels)

ret = d["retention"][d["retention"]["cohort"].isin(cohort_sel)]
chan = d["channel"][d["channel"]["channel"].isin(channel_sel)]
monthly_chan = d["monthly_channel"][d["monthly_channel"]["channel"].isin(channel_sel)]

tab1, tab2, tab3, tab4 = st.tabs(["Retention", "Media mix", "Creator spend", "CEO pack"])

with tab1:
    st.subheader("Cohort heatmap — logo retention")
    heat = ret.pivot_table(index="cohort", columns="cohort_idx", values="logo_retention")
    st.plotly_chart(px.imshow(heat, text_auto=".0%", aspect="auto",
                              title="Logo retention by cohort and month since first billing"), use_container_width=True)
    st.subheader("Retention curves — NRR by cohort")
    st.plotly_chart(px.line(ret, x="cohort_idx", y="nrr", color="cohort",
                            title="NRR by months since first billing"), use_container_width=True)
    st.subheader("NRR and logo retention — agency level")
    st.plotly_chart(px.line(d["agency"], x="cohort_idx", y=["nrr", "logo_retention", "grr"],
                            title="Agency NRR / logo retention / GRR by age"), use_container_width=True)
    st.dataframe(ret[["cohort", "cohort_idx", "logos0", "active_logos", "logo_retention", "nrr", "grr"]])

with tab2:
    st.subheader("Spend by channel (MODELED split of real client spend)")
    st.plotly_chart(px.bar(chan, x="channel", y="spend", title="Spend by channel"), use_container_width=True)
    st.plotly_chart(px.line(monthly_chan, x="month", y="spend", color="channel",
                            title="Monthly spend by channel"), use_container_width=True)
    st.dataframe(chan[["channel", "spend", "share", "take_rate", "agency_revenue", "modelled_roi"]])
    st.caption("Take rate is assumed; ROI is modelled — see METRIC_DEFINITIONS.md.")

with tab3:
    st.subheader("Top creators (MODELED payments, real price basis)")
    top = d["creators"].head(15)
    st.plotly_chart(px.bar(top, x="creator_id", y="payment", color="tier",
                           title="Top 15 creators by total paid"), use_container_width=True)
    st.plotly_chart(px.line(d["creator_month"], x="month", y="avg_price_per_creator",
                            title="Average price per creator over time"), use_container_width=True)
    st.dataframe(d["creators"].head(20))

with tab4:
    st.subheader("CEO pack")
    pack = REPORTS / "weekly_ceo_pack.md"
    if pack.exists():
        st.markdown(pack.read_text(encoding="utf-8"))
    st.subheader("Alerts")
    st.dataframe(d["alerts"])
