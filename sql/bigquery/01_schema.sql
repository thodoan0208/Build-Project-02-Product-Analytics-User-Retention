CREATE TABLE IF NOT EXISTS `__DATASET__.dim_channel` (
  channel_id INT64 NOT NULL,
  channel_name STRING NOT NULL,
  is_paid INT64 NOT NULL
);
CREATE TABLE IF NOT EXISTS `__DATASET__.dim_user` (
  user_id INT64 NOT NULL,
  install_date STRING NOT NULL,
  campaign_id INT64 NOT NULL,
  platform STRING NOT NULL,
  country STRING NOT NULL
);
CREATE TABLE IF NOT EXISTS `__DATASET__.fact_ads_daily` (
  date_key STRING NOT NULL,
  campaign_id INT64 NOT NULL,
  impressions INT64 NOT NULL,
  clicks INT64 NOT NULL,
  spend_cents INT64 NOT NULL
);
CREATE TABLE IF NOT EXISTS `__DATASET__.fact_transactions` (
  transaction_id INT64 NOT NULL,
  user_id INT64 NOT NULL,
  transaction_date STRING NOT NULL,
  transaction_type STRING NOT NULL,
  subscription_id INT64 NOT NULL,
  gross_cents INT64 NOT NULL,
  refund_cents INT64 NOT NULL
);
CREATE TABLE IF NOT EXISTS `__DATASET__.fact_subscriptions` (
  subscription_id INT64 NOT NULL,
  user_id INT64 NOT NULL,
  start_date STRING NOT NULL,
  end_date_exclusive STRING NOT NULL,
  monthly_price_cents INT64 NOT NULL
);
CREATE TABLE IF NOT EXISTS `__DATASET__.dim_campaign` (
  campaign_id INT64 NOT NULL,
  channel_id INT64 NOT NULL,
  campaign_name STRING NOT NULL
);
CREATE TABLE IF NOT EXISTS `__DATASET__.fact_events` (
  event_id INT64 NOT NULL,
  user_id INT64 NOT NULL,
  event_date STRING NOT NULL,
  event_timestamp INT64 NOT NULL,
  event_name STRING NOT NULL,
  session_id INT64 NOT NULL
);
CREATE TABLE IF NOT EXISTS `__DATASET__.dim_date` (
  date_key STRING NOT NULL,
  month STRING NOT NULL
);
