# Data Sources — real, modeled, assumed. Never blur the labels.

Downloaded / checked on **2026-12-04**. Kaggle downloads were made with
the public Kaggle API endpoint (no login was used or needed); the files
below are what actually arrived, with the row counts measured here.

## Real

| Source | Link | Licence | Downloaded | Columns used | Notes |
|---|---|---|---|---|---|
| Online Retail II, UCI Machine Learning Repository | https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx | UCI — free for research use, cite the repository | 2026-12-04 | InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID | File as hosted: 541,909 rows, 1 sheet "Online Retail", Dec 2010–Dec 2011. After cleaning (see below): 397,884 rows, 4,338 clients, 13 client-months. Top 30 clients by revenue: £2,501,781.61, 28.1% of cleaned total £8,911,407.90, 307 client-months. Customers become clients; monthly revenue becomes media spend; first purchase month is the cohort. |
| Sample Media Spend Data, Kaggle (yugagrawal95) | https://www.kaggle.com/datasets/yugagrawal95/sample-media-spends-data | "Data files © Original Authors" as listed on Kaggle | 2026-12-04 | Division, Calendar_Week, Google_Impressions, Facebook_Impressions, Affiliate_Impressions, Sales | 3,051 rows, Jan 2018–Feb 2020, 26 divisions. Used to set realistic channel splits: Google impressions 75.2% of Google+Facebook+Affiliate impressions, Facebook 22.8%, Affiliate 1.9%. Impressions are NOT spend — the split is dampened, not copied. Columns are exposure, so no ROAS is computed from this file. |
| Influencer Marketing Campaign Analysis, Kaggle (divyamehulmak) | https://www.kaggle.com/datasets/divyamehulmak/influencer-marketing-campaign-analysis-power-bi | As listed on Kaggle (synthetic dataset, stated on the page) | 2026-12-04 | influencers.xlsx: Tier, Follower_Count, Avg_Cost_Per_Post | 20 influencers. Real per-post prices by tier used as the creator price basis: Nano £300, Micro £1,000, Macro £8,000, Mega £40,000 (flat per tier in the file). Performance file (60 rows): median ROI 164.9 — a campaign ROI, not a channel ROI, so it is NOT used as channel ROI. |
| Influencer Marketing ROI dataset, Kaggle (tfisthis) | https://www.kaggle.com/datasets/tfisthis/influencer-marketing-roi-dataset | As listed on Kaggle | 2026-12-04 | platform, influencer_category, engagements, estimated_reach | 150,000 rows. Explored, not copied into data/raw (not needed for the build). Used only for creator platform mix: Instagram 39.9%, YouTube 30.1%, TikTok 20.0%, Twitter 10.0%. No price column exists in this file — prices come from the file above. |

GA4 e-commerce sample (BigQuery public datasets): **skipped**, as the brief
allows — it is optional and not needed for any metric here. No GA4 data
is used anywhere in this project.

## Cleaning log — Online Retail II (the only cleaning in the project)

| Step | Rows | Removed |
|---|---|---|
| Raw file as downloaded | 541,909 | — |
| Drop cancelled invoices (InvoiceNo starting with C) | 532,621 | 9,288 |
| Remove missing CustomerID | 397,924 | 134,697 |
| Remove zero or negative Quantity or UnitPrice | 397,884 | 40 |
| Aggregate to client-month (revenue = Quantity × UnitPrice) | 13,054 client-months, 4,338 clients | — |
| Select top 30 clients by revenue | 307 client-months, £2,501,781.61 | — |

## Modeled

| Item | How it is built | Seed |
|---|---|---|
| Client-to-channel spend split | Each client-month's spend split across Google / Meta / TikTok / YouTube / Amazon Ads from the base shares in `assumptions.yaml`, with Dirichlet noise (alpha 60) per client-month. Channel spend sums back to client spend (tested to 0.1%). | 42 |
| Creator payments per client | Creator share of spend rises 0.15 → 0.24 over the 13 months; the budget is allocated to 80 creators by Zipf weights (exponent 1.05) with per-tier prices from the real influencer file, rising 4% a month. Payments sum back to the creator budget (tested). | 42 |
| Department / leader assignment | Top-30 clients assigned deterministically by revenue rank to Marketplace / Creative / Media / Data with a named leader each. The real data has no department field. | 42 |

## Assumed

| Item | Value | Where |
|---|---|---|
| Take rate by channel | Google 12%, Meta 15%, TikTok 14%, YouTube 13%, Amazon Ads 10% | `config/assumptions.yaml` |
| Channel ROI (modelled return per £ spend) | Google 3.2, Meta 2.6, TikTok 2.1, YouTube 2.4, Amazon Ads 3.8 | `config/assumptions.yaml` |
| Gross margin for LTV | 35% of agency revenue | `config/assumptions.yaml` |
| Alert thresholds | See `config/assumptions.yaml` | `config/assumptions.yaml` |

## Scope note — history is 13 months, not 18–24

The brief asks for 18–24 months. The Online Retail II file as hosted
by UCI contains Dec 2010–Dec 2011 only — 13 calendar months, 541,909
rows. This project uses the file as downloaded and says so, rather than
inventing extra months. Retention curves therefore run to month 12, and
the Dec 2010 cohort is the only cohort with a full 12 months of
follow-up. That limitation is stated in the README too.
