-- 03_retention.sql — logo retention, NRR and GRR per cohort-month.
-- GRR caps each client at its month-0 level (LEAST), so it can never
-- exceed 100% or NRR. Reconciliation: cohort revenue must sum to the
-- total revenue for every month (tested in tests/test_reconciliation.py).

CREATE OR REPLACE TABLE retention_cohort AS
WITH month0 AS (
    SELECT customer_id, cohort, spend AS revenue0
    FROM client_month_cohort WHERE cohort_idx = 0
),
monthly AS (
    SELECT
        cohort,
        cohort_idx,
        COUNT(DISTINCT customer_id) AS active_logos,
        SUM(spend) AS revenue
    FROM client_month_cohort
    GROUP BY cohort, cohort_idx
),
sizes AS (
    SELECT cohort, COUNT(*) AS logos0, SUM(revenue0) AS revenue0
    FROM month0 GROUP BY cohort
),
grr AS (
    SELECT
        c.cohort,
        c.cohort_idx,
        SUM(LEAST(c.spend, m.revenue0)) AS capped_revenue
    FROM client_month_cohort c
    JOIN month0 m ON m.customer_id = c.customer_id AND m.cohort = c.cohort
    GROUP BY c.cohort, c.cohort_idx
)
SELECT
    mo.cohort,
    mo.cohort_idx,
    s.logos0,
    s.revenue0,
    mo.active_logos,
    mo.revenue,
    mo.active_logos::DOUBLE / s.logos0 AS logo_retention,
    mo.revenue / s.revenue0 AS nrr,
    g.capped_revenue / s.revenue0 AS grr
FROM monthly mo
JOIN sizes s USING (cohort)
JOIN grr g USING (cohort, cohort_idx)
ORDER BY mo.cohort, mo.cohort_idx;
