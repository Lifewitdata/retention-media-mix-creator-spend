-- 01_staging.sql — load the cleaned client-month table into DuckDB.
-- Source: data/processed/client_month.csv (built by src/load.py from
-- Online Retail II). Revenue here is the ONE total: client spend.
-- Everything downstream (channels, creators) splits this total.

CREATE OR REPLACE TABLE stg_client_month AS
SELECT
    CAST(CustomerID AS INTEGER) AS customer_id,
    CAST(month AS DATE) AS month,
    CAST(spend AS DOUBLE) AS spend
FROM read_csv_auto('data/processed/client_month.csv');

CREATE OR REPLACE TABLE stg_channel_spend AS
SELECT
    CAST(CustomerID AS INTEGER) AS customer_id,
    CAST(month AS DATE) AS month,
    channel,
    CAST(share AS DOUBLE) AS share,
    CAST(spend AS DOUBLE) AS spend
FROM read_csv_auto('data/processed/channel_spend.csv');

CREATE OR REPLACE TABLE stg_creator_payments AS
SELECT
    CAST(CustomerID AS INTEGER) AS customer_id,
    CAST(month AS DATE) AS month,
    creator_id,
    tier,
    CAST(payment AS DOUBLE) AS payment
FROM read_csv_auto('data/processed/creator_payments.csv');
