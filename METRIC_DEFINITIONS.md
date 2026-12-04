# Metric Definitions — written first, before any code

Business question: **"Where is our revenue leaking, where is our spend too
concentrated, and what should the CEO act on this week?"**

Every metric below has a formula and an edge case decided in advance.
If a number in a report cannot be traced to one of these definitions,
it does not go in the report.

## Cohort

- **Definition:** the month a client was first billed (first month with
  revenue > 0 in the cleaned client-month table).
- **Formula:** `cohort(client) = MIN(month)` over that client's rows.
- **Edge case:** a client returning after a gap **stays in the original
  cohort**. It is counted as active again in the month it returns, and
  the reactivation is noted, not treated as a new cohort.

## Active client

- **Definition:** a client with billed revenue greater than zero in a month.
- **Edge case:** a client is called **churned** after **3 consecutive
  zero months**. One or two zero months is a gap, not churn.

## Logo retention

- **Definition:** clients still active at month N / clients in the cohort
  at month 0.
- **Formula:** `logo_retention(cohort, N) = active_logos(cohort, N) / logos(cohort, 0)`
- **Edge case:** reactivated clients count as active again in month N.

## Net revenue retention (NRR)

- **Definition:** revenue in month N from the starting cohort / that
  cohort's starting revenue. Includes expansion and churn.
- **Formula:** `NRR(cohort, N) = revenue(cohort, N) / revenue(cohort, 0)`
- **Period:** always state the month N. In this project NRR is reported
  per cohort-month (month 3, 6, 9, 12), not as a trailing-12-month figure,
  because the history is 13 months.
- **Edge case:** NRR can exceed 100% when a few large clients expand
  faster than others churn. That is the point of finding 4 — never
  report NRR without logo retention beside it.

## Gross revenue retention (GRR)

- **Definition:** like NRR, but each client's revenue in month N is
  capped at its starting level, so expansion is excluded.
- **Formula:** `GRR(cohort, N) = SUM(MIN(revenue_i(N), revenue_i(0))) / revenue(cohort, 0)`
- **Edge cases:** GRR can **never exceed 100%** and is **never above NRR**.
  Both are tested in `tests/`.

## Churn

- **Definition:** revenue or logos lost / starting revenue or logos.
- **Formulas:** `logo_churn = 1 - logo_retention`;
  `revenue_churn(cohort, N) = 1 - GRR(cohort, N)` (revenue lost before
  expansion is counted back in).
- **Edge case:** report revenue churn and logo churn **separately**.
  They tell different stories.

## Lifetime value (LTV)

- **Definition:** average monthly gross margin per client × expected
  lifetime in months.
- **Formula:** `LTV = avg_monthly_gross_margin_per_client × (1 / monthly_logo_churn_rate)`
- **Assumptions used here:** gross margin is 35% of agency revenue
  (`gross_margin_pct: 0.35` in `config/assumptions.yaml`); the monthly
  logo churn rate is the average month-to-month logo churn across
  cohorts. Both are stated next to every LTV figure.

## Take rate

- **Definition:** agency revenue / media spend managed.
- **Formula:** `take_rate = agency_revenue / client_spend`, reported by
  channel and by client.
- **Edge case:** take rates are **assumed** (see `assumptions.yaml`).
  A take rate is not measured from the data; the sensitivity note in
  the CEO pack shows what happens if it is 20% lower.

## Channel concentration

- **Definition:** top channel share of spend, plus HHI (sum of squared
  channel shares).
- **Formulas:** `top_share = MAX(channel_spend) / total_spend`;
  `HHI = SUM(channel_share^2)` (0 to 1; above 0.25 is highly concentrated).
- **Alert threshold:** in `assumptions.yaml` — one channel above 50% of
  a client's spend, or above 45% of total spend.

## Channel ROI (MODELED)

- **Definition:** attributed return / spend, by channel.
- **Formula:** `ROI(channel) = modelled_return(channel) / spend(channel)`,
  where the return rate per channel is a modelled assumption in
  `assumptions.yaml`.
- **Edge case:** this is **modelled, not measured**. It is labelled
  "modelled ROI" everywhere it appears, including the dashboard.

## Creator concentration

- **Definition:** share of creator spend going to the top 10 creators.
- **Formula:** `top10_share = SUM(payments to top 10 creators) / total_creator_spend`
- **Average price per creator:** `total_creator_spend / number of paid creators`
  in that month.
- **Edge case:** a creator paid by several clients is counted once in
  the paid-creator count, but their payments are summed across clients.

## Worked example (from the brief — keep this honest)

A cohort starts with 10 clients paying a total of 100,000 in month 0.
By month 6, 7 clients remain. Five pay the same as before, two have
grown. The cohort now pays 95,000 in total.

- Logo retention at month 6 = 7 / 10 = **70%**.
- NRR at month 6 = 95,000 / 100,000 = **95%**.
- GRR is lower than NRR because expansion is excluded. If expansion
  contributed 15,000, GRR = (95,000 − 15,000) / 100,000 = **80%**.

Lesson: NRR can look healthy while logos are leaving, because a few
big clients are growing. That is exactly the story to look for in the data.
This worked example is also a test: see `tests/test_metrics.py`.
