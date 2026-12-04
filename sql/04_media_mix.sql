-- 04_media_mix.sql — spend by channel, concentration (HHI), take rate.
-- Channel spend sums back to client spend (the ONE total).

CREATE OR REPLACE TABLE media_mix_channel AS
SELECT
    channel,
    SUM(spend) AS spend,
    SUM(spend) / (SELECT SUM(spend) FROM stg_channel_spend) AS share
FROM stg_channel_spend
GROUP BY channel
ORDER BY spend DESC;

CREATE OR REPLACE TABLE media_mix_concentration AS
SELECT
    SUM(share * share) AS hhi,
    MAX(share) AS top_share,
    (SELECT channel FROM media_mix_channel ORDER BY spend DESC LIMIT 1) AS top_channel
FROM media_mix_channel;

CREATE OR REPLACE TABLE media_mix_monthly AS
SELECT
    month,
    channel,
    SUM(spend) AS spend
FROM stg_channel_spend
GROUP BY month, channel
ORDER BY month, channel;
