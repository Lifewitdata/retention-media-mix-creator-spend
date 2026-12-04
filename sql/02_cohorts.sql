-- 02_cohorts.sql — cohort assignment with a window function.
-- Cohort = month of first billing. A returning client stays in its
-- original cohort (MIN over the client's rows).

CREATE OR REPLACE TABLE cohort_assignment AS
SELECT
    customer_id,
    MIN(month) AS cohort
FROM stg_client_month
GROUP BY customer_id;

CREATE OR REPLACE TABLE client_month_cohort AS
SELECT
    m.customer_id,
    m.month,
    m.spend,
    c.cohort,
    -- Months since cohort, computed as a date difference.
    (EXTRACT(YEAR FROM m.month) - EXTRACT(YEAR FROM c.cohort)) * 12
        + (EXTRACT(MONTH FROM m.month) - EXTRACT(MONTH FROM c.cohort)) AS cohort_idx,
    -- Rank of this month within the client's own history (window function).
    ROW_NUMBER() OVER (PARTITION BY m.customer_id ORDER BY m.month) AS month_number
FROM stg_client_month m
JOIN cohort_assignment c USING (customer_id);
