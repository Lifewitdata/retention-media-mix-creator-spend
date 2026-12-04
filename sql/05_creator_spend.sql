-- 05_creator_spend.sql — creator concentration and average price.
-- Creator payments sum back to the creator budget (the creator share
-- of the same client spend total).

CREATE OR REPLACE TABLE creator_by_creator AS
SELECT
    creator_id,
    tier,
    SUM(payment) AS total_paid,
    COUNT(DISTINCT customer_id) AS clients,
    COUNT(DISTINCT month) AS months_paid
FROM stg_creator_payments
GROUP BY creator_id, tier
ORDER BY total_paid DESC;

CREATE OR REPLACE TABLE creator_concentration AS
SELECT
    (SELECT SUM(total_paid) FROM (SELECT total_paid FROM creator_by_creator ORDER BY total_paid DESC LIMIT 10)) AS top10_spend,
    (SELECT SUM(total_paid) FROM creator_by_creator) AS total_spend,
    (SELECT SUM(total_paid) FROM (SELECT total_paid FROM creator_by_creator ORDER BY total_paid DESC LIMIT 10))
        / (SELECT SUM(total_paid) FROM creator_by_creator) AS top10_share;

CREATE OR REPLACE TABLE creator_monthly AS
SELECT
    month,
    SUM(payment) AS creator_spend,
    COUNT(DISTINCT creator_id) AS paid_creators,
    SUM(payment) / COUNT(DISTINCT creator_id) AS avg_price_per_creator
FROM stg_creator_payments
GROUP BY month
ORDER BY month;
