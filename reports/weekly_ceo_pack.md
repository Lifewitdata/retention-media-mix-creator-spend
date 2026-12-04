# Weekly CEO pack — retention, media mix and creator spend

Period: 2010-12 to 2011-12 (13 months, Dec 2010–Dec 2011). Client revenue is REAL (Online Retail II, top 30 clients). Channel split and creator payments are MODELED. Take rates and channel ROI are ASSUMED. See DATA_SOURCES.md.

## Business question

> Where is our revenue leaking, where is our spend too concentrated, and what should the CEO act on this week?

## 1. Retention — revenue is leaking through logos

- Worst cohort: 2011-01, logo retention at month 6 50.0%, NRR 10.5%, GRR 9.1%.
- Largest cohort (Dec 2010, 23 clients): NRR 130.5% at month 6 but logo retention only 87.0% — expansion is masking churn.
- LTV per client: £19,995.60 (monthly gross margin £362.24 × 55.2 months at 1.8% monthly logo churn).

**Recommendation:** call the largest clients in the weakest cohort this week, and always show logo retention beside NRR.

## 2. Media mix — spend is too concentrated

- Google is 57.1% of total spend (£2,501,782), HHI 0.38.
- Agency revenue £317,735 at a blended take rate of 12.7%.

**Recommendation:** rebalance spend away from the top channel — no single channel should carry over half the spend.

## 3. Creator spend — concentrated and getting dearer

- Top 10 creators take 41.1% of creator spend (£503,302 in total).
- Average price per creator is up 35.7% over the last 3 months.

**Recommendation:** cap new creator bookings at the rising average price until the top-10 concentration is reviewed.

## Sensitivity — what if the take rate is 20% lower?

- Agency revenue would be £254,188 instead of £317,735 (down £63,547).
- The concentration finding does not change: channel shares are shares of client spend, which the take rate does not touch. Google would still be 57.1% of spend, and the rebalance recommendation stands.

## Alerts

- [high] **channel_concentration_total** — Google is 57.1% of total spend (threshold 45%)
- [high] **channel_concentration_client** — Client 14088: Google is 61.5% of its spend (threshold 50%)
- [high] **logo_retention_month6_floor** — Cohort 2011-01: logo retention at month 6 is 50.0% (floor 70%, 2 of 4 logos)
- [high] **expansion_masking_churn** — Cohort 2010-12: NRR at month 6 is 130.5% but logo retention is only 87.0% — expansion is hiding logo losses
- [medium] **expansion_masking_churn_final** — Cohort 2010-12: NRR peaked at 207.9% while logo retention at the last month is 78.3%
- [high] **creator_concentration_top10** — Top 10 creators take 41.1% of creator spend (threshold 40%)
- [medium] **creator_price_rising** — Average price per creator up 35.7% over the last 3 months vs the prior 3 (£550 to £746, threshold 10%)
- [medium] **client_spend_drop** — Client 12415: spend in the last month (£6,355) is down 53.8% vs its trailing 3-month average (£13,765)
- [medium] **client_spend_drop** — Client 12748: spend in the last month (£1,070) is down 83.2% vs its trailing 3-month average (£6,360)
- [medium] **client_spend_drop** — Client 12931: spend in the last month (£7,616) is down 26.3% vs its trailing 3-month average (£10,339)
- [medium] **client_spend_drop** — Client 13694: spend in the last month (£3,131) is down 41.3% vs its trailing 3-month average (£5,332)
- [medium] **client_spend_drop** — Client 13798: spend in the last month (£1,837) is down 24.0% vs its trailing 3-month average (£2,417)
- [medium] **client_spend_drop** — Client 14096: spend in the last month (£8,936) is down 52.3% vs its trailing 3-month average (£18,736)
- [medium] **client_spend_drop** — Client 14156: spend in the last month (£6,753) is down 33.6% vs its trailing 3-month average (£10,166)
- [medium] **client_spend_drop** — Client 14298: spend in the last month (£638) is down 87.5% vs its trailing 3-month average (£5,099)
- [medium] **client_spend_drop** — Client 14646: spend in the last month (£11,728) is down 61.8% vs its trailing 3-month average (£30,707)
- [medium] **client_spend_drop** — Client 14911: spend in the last month (£6,979) is down 66.5% vs its trailing 3-month average (£20,803)
- [medium] **client_spend_drop** — Client 15311: spend in the last month (£1,176) is down 75.6% vs its trailing 3-month average (£4,820)
- [medium] **client_spend_drop** — Client 16013: spend in the last month (£2,644) is down 38.5% vs its trailing 3-month average (£4,300)
- [medium] **client_spend_drop** — Client 16029: spend in the last month (£632) is down 95.1% vs its trailing 3-month average (£12,826)
- [medium] **client_spend_drop** — Client 16684: spend in the last month (£5,402) is down 55.2% vs its trailing 3-month average (£12,059)
- [medium] **client_spend_drop** — Client 17404: spend in the last month (£238) is down 93.3% vs its trailing 3-month average (£3,555)
- [medium] **client_spend_drop** — Client 17450: spend in the last month (£1,562) is down 95.6% vs its trailing 3-month average (£35,739)
- [medium] **client_spend_drop** — Client 17841: spend in the last month (£2,556) is down 52.3% vs its trailing 3-month average (£5,357)
- [medium] **client_spend_drop** — Client 18102: spend in the last month (£11,486) is down 70.7% vs its trailing 3-month average (£39,212)

## AI summary

OFFLINE FALLBACK — live Claude call failed (Connection to api.anthropic.com failed: LocalProtocolError).
OFFLINE FALLBACK — no live Claude call was made (no API key set).
This summary was written from the numbers by a template, not by Claude.

Weekly CEO summary — 2010-12 to 2011-12

1. Retention: the 2011-01 cohort retains 50.0% of its logos at month 6 (NRR 10.5%, GRR 9.1%). The Dec 2010 cohort, the largest, has NRR 130.5% at month 6 with logo retention 87.0% — expansion is hiding logo losses.
2. Concentration: Google is 57.1% of total spend (HHI 0.38). Agency revenue is £317,735 at a blended take rate of 12.7%.
3. Creators: the top 10 creators take 41.1% of creator spend, and the average price per creator is up 35.7% over the last 3 months.

Recommendations:
1. Rebalance spend away from the top channel this week — no single channel should carry over half the spend.
2. Call the largest clients in the weakest cohort before the next billing month; do not report NRR without logo retention.
3. Cap new creator bookings at the rising average price until the top-10 concentration is reviewed.

Set ANTHROPIC_API_KEY in .env to get a live Claude summary instead.
