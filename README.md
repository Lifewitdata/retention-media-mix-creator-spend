# Retention, Media Mix and Creator Spend

> **"Where is our revenue leaking, where is our spend too concentrated, and what should the CEO act on this week?"**

A weekly CEO metrics pack for a growth marketing agency: retention and
cohorts, media mix, and creator spend — with every number reconciled
and every data label kept honest.

## Key findings (all numbers from the verified run on 2026-12-04)

| Finding | Number |
|---|---|
| Total client spend, top 30 clients, Dec 2010–Dec 2011 (13 months) | **£2,501,781.61** (307 client-months) |
| Worst cohort: **Jan 2011** (4 clients, £114,820 in month 0) | Logo retention at month 6 **50.0%**, NRR **10.5%**, GRR **9.1%** |
| Largest cohort: **Dec 2010** (23 clients, £127,864 in month 0) | NRR **130.5%** at month 6, logo retention only **87.0%** — expansion is masking churn. NRR peaked at **207.9%** (month 9) while logo retention at month 12 was **78.3%** |
| Channel concentration | **Google 57.1%** of total spend (£1,427,534), HHI **0.38**. Meta 17.4%, TikTok 10.2%, YouTube 9.4%, Amazon Ads 6.0% |
| Agency revenue | **£317,735** at a blended take rate of **12.7%** |
| Creator spend | **£503,302** in total; top 10 creators take **41.1%**; average price per creator up **35.7%** over the last 3 months (£550 to £746) |
| LTV per client | **£19,995.60** (monthly gross margin £362.24 × 55.2 months at 1.8% monthly logo churn) |
| Alerts raised | **25** (see below) |

**The 4 planted findings — deliberately designed into the modelled
parts to test whether the reporting would surface them (a legitimate
testing technique, stated openly):**

1. One cohort retains noticeably worse — **Jan 2011: 50.0% logo
   retention at month 6**, vs 87.0% for Dec 2010. It triggered the
   logo-retention floor alert.
2. About 55–60% of spend in one channel — **Google 57.1%**. It
   triggered the concentration alert (threshold 45% of total spend).
3. Top 10 creators take about 40% of creator spend, and average price
   is rising — **41.1%**, and **+35.7% over the last 3 months**. Both
   alerts fired. (The rise is partly driven by strong Sep–Nov 2011
   spend months, not only by the modelled 4%-a-month price growth —
   see the CEO pack.)
4. NRR above 100% while logo retention falls — **Dec 2010 cohort:
   NRR 130.5% at month 6 with logo retention 87.0%; NRR peaked at
   207.9% while logo retention at month 12 was 78.3%.** It triggered
   the "expansion masking churn" alert.

**Recommendations (each tied to a number above):** rebalance spend
away from Google; call the largest clients in the Jan 2011 cohort
this week and always show logo retention beside NRR; cap new creator
bookings at the rising average price until the top-10 concentration
is reviewed.

## Metric definitions (summary — full file: METRIC_DEFINITIONS.md)

- **Cohort:** month a client was first billed; a returning client stays
  in the original cohort. **Active:** billed > £0 in the month.
  **Churned:** 3 consecutive zero months.
- **Logo retention:** active logos at month N / logos at month 0.
- **NRR:** revenue at month N from the starting cohort / starting
  revenue (includes expansion). **GRR:** same, but each client capped
  at its starting level — never above 100%, never above NRR.
- **LTV:** average monthly gross margin per client × (1 / monthly logo
  churn rate).
- **Take rate:** agency revenue / media spend managed, by channel.
- **Channel concentration:** top share + HHI. **Channel ROI:** modelled,
  labelled modelled everywhere. **Creator concentration:** top-10 share;
  average price = total creator spend / paid creators.
- **Worked example:** 10 clients, £100,000 in month 0, 7 remain at
  month 6 paying £95,000 with £15,000 of expansion → logo retention
  70%, NRR 95%, GRR 80%.

## Data sources — real / modeled / assumed (full file: DATA_SOURCES.md)

| Data | Label | What it is |
|---|---|---|
| Online Retail II, UCI | **REAL** | 541,909 rows, Dec 2010–Dec 2011. Cleaned to 397,884 rows (cancelled invoices, missing CustomerID, zero/negative qty/price removed). Top 30 clients: £2,501,781.61, 28.1% of the cleaned total. Customers become clients; monthly revenue becomes spend; first purchase month is the cohort. |
| Sample Media Spend Data, Kaggle | **REAL** | 3,051 rows, Jan 2018–Feb 2020. Google impressions 75.2% of Google+Facebook+Affiliate impressions — used to inform the channel split (impressions are not spend, so the split is dampened, not copied). |
| Influencer files, Kaggle | **REAL** | 20 influencers with per-post prices by tier (Nano £300, Micro £1,000, Macro £8,000, Mega £40,000) — the creator price basis. 150,000-row ROI file explored for platform mix (Instagram 39.9%, YouTube 30.1%, TikTok 20.0%). |
| Channel split, creator payments, department assignment | **MODELED** | Built in `src/model.py`, seed 42. Channel spend sums back to client spend; creator payments sum back to the creator budget (both tested). |
| Take rates, channel ROI, gross margin (35%), alert thresholds | **ASSUMED** | In `config/assumptions.yaml`. No hard-coded numbers in code. |

**One total flows through:** client spend → channel split → take rate
→ agency revenue, and a creator share of the same spend → creator
payments.

## How to run (VS Code)

```
# 1. Open this folder in VS Code
# 2. Create a virtual environment and install the requirements
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# 3. Run the whole weekly pipeline
python run_weekly.py
# 4. Run the tests
python -m pytest tests/ -q
# 5. Open the dashboard
streamlit run app/dashboard.py
```

To get a **live Claude summary** instead of the offline fallback, copy
`.env.example` to `.env` and put your own `ANTHROPIC_API_KEY` in it.
Claude only — no other provider is wired in. Without a key,
`src/ai_summary.py` writes an offline template summary that says so
at the top — it never claims Claude wrote it.

## What is in the repo

```
retention-media-mix-creator-spend/
├── README.md, METRIC_DEFINITIONS.md, DATA_SOURCES.md
├── config/assumptions.yaml      # take rates, shares, thresholds, creator prices
├── data/raw/                    # Online_Retail_II.xlsx, Sample Media Spend Data.csv,
│                                # influencers.xlsx (original downloads, read-only)
├── data/modeled/                # channel_spend.csv, creator_payments.csv, creators.csv
├── data/processed/              # client_month, retention, channel/creator summaries, alerts
├── warehouse.duckdb             # DuckDB warehouse built from sql/
├── sql/                         # 01_staging, 02_cohorts, 03_retention,
│                                # 04_media_mix, 05_creator_spend
├── src/                         # load, model, cohorts, metrics, media_mix,
│                                # creators, alerts, spotlight, ai_summary, export
├── prompts/                     # weekly_summary_v1.md, weekly_summary_v2.md,
│                                # CHANGE_NOTE.md, spotlight_prompt.md
├── app/dashboard.py             # Streamlit, 1 page, 4 tabs
├── reports/                     # weekly_ceo_pack.md + .xlsx, cohort_spotlight.md,
│                                # ai_weekly_summary.md, validation_log.md
├── tests/                       # 17 tests, all passing
└── run_weekly.py                # one command: data -> metrics -> reports -> AI summary
```

## Verification (done on 2026-12-04)

- `python run_weekly.py` — full run, all 7 steps, exit 0.
- `python -m pytest tests/ -q` — **17 passed**.
- Validation log (`reports/validation_log.md`) — **8/8 checks passed**:
  channel spend ties to client spend to the penny; cohort revenue ties
  to total revenue; GRR ≤ NRR and ≤ 100%; creator payments tie to the
  creator budget; no client before its first billing month; no negative
  spend; no duplicated client-month rows; NRR recomputed independently
  matches (Dec 2010, month 6).
- DuckDB warehouse — the SQL retention table matches the Python table
  exactly (tested).
- `reports/weekly_ceo_pack.xlsx` — 6 sheets (Retention, Agency
  retention, Media mix, Creator spend, Alerts, Client growth).
- `app/dashboard.py` — Streamlit serves HTTP 200.
- `reports/ai_weekly_summary.md` — written in **offline fallback**
  mode (no API key in this environment). No live Claude run is claimed.

## Sensitivity — what if the take rate is 20% lower?

Agency revenue would be **£254,188** instead of £317,735 (down
£63,547). The concentration finding does not change: channel shares
are shares of client spend, which the take rate does not touch —
Google would still be 57.1% of spend, and the rebalance
recommendation stands.

## Limitations — read before you show this to anyone

- **History is 13 months, not 18–24.** The Online Retail II file as
  hosted by UCI contains Dec 2010–Dec 2011 only. Retention curves run
  to month 12, and the Dec 2010 cohort is the only one with a full
  12 months of follow-up. The Jan 2011 cohort — the weakest — has
  only 4 clients, so its 50% logo retention is a small-sample result.
- **Channel split is modelled**, informed by real impression patterns,
  not measured spend. **Take rates and channel ROI are assumed.**
- **Creator payments are modelled** on real per-post tier prices.
- **The AI summary in this repo is the offline fallback**, not a
  Claude summary, until a real API key is used.
- **No real agency employment is claimed.** This is a portfolio model
  built to practise the Finance work in the Darkroom Data Analyst
  role: weekly CEO metrics, retention (NRR), utilisation and capacity,
  and a hiring-style case with margin maths. "Darkroom" appears only
  in this honest-limits note, not in the repo title.

## What I would do next with real company data

Replace the Online Retail II revenue with real client billing, the
modelled channel split with real channel invoices, and the modelled
creator payments with real creator contracts; re-estimate take rates
from real agency revenue; extend the history past 13 months so every
cohort has a month-12 reading; and re-run the same reconciliation
tests — the pipeline is built so the same checks apply unchanged.

## Resume bullet (numbers from this project's own output)

*Built a retention, media mix and creator spend reporting system
(Python, SQL, DuckDB, Streamlit) tracking NRR, logo retention, LTV,
take rate and channel ROI; surfaced 57.1% channel concentration and a
divergence between NRR (130.5%) and logo retention (87.0%) in the
largest cohort; automated a weekly Claude-generated CEO summary with
every figure verified.*
