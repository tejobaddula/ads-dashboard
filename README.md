# ads-dashboard
Summary: Cross-channel advertising analytics dashboard unifying Facebook, Google, and TikTok ad performance data using Snowflake and Streamlit.


## Cross-Channel Ads Analytics Dashboard

### Overview
This project unifies advertising data from three major platforms — **Facebook**, **Google**, and **TikTok** — into a single analytics dashboard that enables cross-channel performance comparison and actionable insights.

### Data Pipeline
Raw campaign data was ingested from three separate CSV files, each with platform-specific schemas:
- **Facebook Ads** — campaign and ad set level metrics including impressions, clicks, spend, conversions, video views, reach, frequency, and engagement rate
- **Google Ads** — campaign and ad group level metrics including impressions, clicks, cost, conversions, conversion value, CTR, CPC, quality score, and search impression share
- **TikTok Ads** — campaign and ad group level metrics including impressions, clicks, cost, conversions, video views, video completion rates (25/50/75/100%), likes, shares, and comments

All three datasets were uploaded to **Snowflake** (cloud data warehouse) and unified into a single table (`ads_marketing_analytics`) using a `UNION ALL` query. The unified table standardizes column names across platforms, computes derived metrics (CTR, CPC, CPA, ROAS), and preserves platform-specific columns as nulls where not applicable.

### Dashboard
The unified dataset powers an interactive one-page dashboard built with **Streamlit** and **Altair**, featuring:
- KPI cards (Total Spend, Impressions, Clicks, Conversions, Video Views, CPC)
- Daily spend trend and budget allocation by platform
- Efficiency metrics comparison (CTR, CPC, CPA)
- Conversion trends and top campaign breakdown
- TikTok video completion funnel
- Google ROAS by campaign
- Impressions vs Clicks scatter plot
- Facebook Spend vs CPA analysis
- Automated key insights

### Tech Stack
`Snowflake` · `SQL` · `Python` · `Streamlit` · `Altair` · `Pandas` · `GitHub`

### Streamlit dasboard link : https://ads-marketing-dashboard.streamlit.app/
