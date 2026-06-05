-- Create Database and Schema

CREATE DATABASE IF NOT EXISTS ads_analytics;
USE DATABASE ads_analytics;
CREATE SCHEMA IF NOT EXISTS raw;
USE SCHEMA raw;

-- Creating facebook ads table

CREATE OR REPLACE TABLE facebook_ads (
  date              DATE,
  campaign_id       VARCHAR,
  campaign_name     VARCHAR,
  ad_set_id         VARCHAR,
  ad_set_name       VARCHAR,
  impressions       INTEGER,
  clicks            INTEGER,
  spend             FLOAT,
  conversions       INTEGER,
  video_views       INTEGER,
  engagement_rate   FLOAT,
  reach             INTEGER,
  frequency         FLOAT
);

-- Creating google ads table:

CREATE OR REPLACE TABLE google_ads (
  date                    DATE,
  campaign_id             VARCHAR,
  campaign_name           VARCHAR,
  ad_group_id             VARCHAR,
  ad_group_name           VARCHAR,
  impressions             INTEGER,
  clicks                  INTEGER,
  cost                    FLOAT,
  conversions             INTEGER,
  conversion_value        FLOAT,
  ctr                     FLOAT,
  avg_cpc                 FLOAT,
  quality_score           INTEGER,
  search_impression_share FLOAT
);

-- Creating tiktok ads table:

CREATE OR REPLACE TABLE tiktok_ads (
  date            DATE,
  campaign_id     VARCHAR,
  campaign_name   VARCHAR,
  adgroup_id      VARCHAR,
  adgroup_name    VARCHAR,
  impressions     INTEGER,
  clicks          INTEGER,
  cost            FLOAT,
  conversions     INTEGER,
  video_views     INTEGER,
  video_watch_25  INTEGER,
  video_watch_50  INTEGER,
  video_watch_75  INTEGER,
  video_watch_100 INTEGER,
  likes           INTEGER,
  shares          INTEGER,
  comments        INTEGER
);


-- Verifying the loaded tables:


SELECT 'facebook' AS platform, COUNT(*) AS row_count FROM facebook_ads
UNION ALL
SELECT 'google', COUNT(*) FROM google_ads
UNION ALL
SELECT 'tiktok', COUNT(*) FROM tiktok_ads;

-- Creating the unified table:

CREATE OR REPLACE TABLE unified_ads AS

SELECT
  date,
  'Facebook'                                      AS platform,
  campaign_id,
  campaign_name,
  ad_set_id                                       AS ad_group_id,
  ad_set_name                                     AS ad_group_name,
  impressions,
  clicks,
  spend,
  conversions,
  video_views,
  ROUND(clicks / NULLIF(impressions, 0), 4)       AS ctr,
  ROUND(spend / NULLIF(clicks, 0), 2)             AS cpc,
  ROUND(spend / NULLIF(conversions, 0), 2)        AS cpa,
  NULL::FLOAT                                     AS roas,
  engagement_rate,
  reach,
  frequency,
  NULL::INTEGER                                   AS video_watch_25,
  NULL::INTEGER                                   AS video_watch_50,
  NULL::INTEGER                                   AS video_watch_75,
  NULL::INTEGER                                   AS video_watch_100,
  NULL::INTEGER                                   AS likes,
  NULL::INTEGER                                   AS shares,
  NULL::INTEGER                                   AS comments
FROM facebook_ads

UNION ALL

SELECT
  date,
  'Google'                                        AS platform,
  campaign_id,
  campaign_name,
  ad_group_id,
  ad_group_name,
  impressions,
  clicks,
  cost                                            AS spend,
  conversions,
  0                                               AS video_views,
  ctr,
  avg_cpc                                         AS cpc,
  ROUND(cost / NULLIF(conversions, 0), 2)         AS cpa,
  ROUND(conversion_value / NULLIF(cost, 0), 2)    AS roas,
  NULL::FLOAT                                     AS engagement_rate,
  NULL::INTEGER                                   AS reach,
  NULL::FLOAT                                     AS frequency,
  NULL::INTEGER                                   AS video_watch_25,
  NULL::INTEGER                                   AS video_watch_50,
  NULL::INTEGER                                   AS video_watch_75,
  NULL::INTEGER                                   AS video_watch_100,
  NULL::INTEGER                                   AS likes,
  NULL::INTEGER                                   AS shares,
  NULL::INTEGER                                   AS comments
FROM google_ads

UNION ALL

SELECT
  date,
  'TikTok'                                        AS platform,
  campaign_id,
  campaign_name,
  adgroup_id                                      AS ad_group_id,
  adgroup_name                                    AS ad_group_name,
  impressions,
  clicks,
  cost                                            AS spend,
  conversions,
  video_views,
  ROUND(clicks / NULLIF(impressions, 0), 4)       AS ctr,
  ROUND(cost / NULLIF(clicks, 0), 2)              AS cpc,
  ROUND(cost / NULLIF(conversions, 0), 2)         AS cpa,
  NULL::FLOAT                                     AS roas,
  NULL::FLOAT                                     AS engagement_rate,
  NULL::INTEGER                                   AS reach,
  NULL::FLOAT                                     AS frequency,
  video_watch_25,
  video_watch_50,
  video_watch_75,
  video_watch_100,
  likes,
  shares,
  comments
FROM tiktok_ads;


