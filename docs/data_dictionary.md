# Data dictionary
| Source | Primary grain | Fields |
|---|---|---|
| dim_date | date_key | ISO date, month YYYY-MM |
| dim_channel | channel_id | channel_name, is_paid 0/1 |
| dim_campaign | campaign_id | channel_id, campaign_name |
| dim_user | user_id | install_date, campaign_id, platform, country (all fictional) |
| fact_ads_daily | date_key + campaign_id | impressions, clicks, spend_cents; paid only |
| fact_events | event_id | user_id, event_date ISO UTC, event_timestamp microseconds UTC, event_name, session_id (0 if non-session billing event) |
| fact_subscriptions | subscription_id (one per user) | user_id, start_date, end_date_exclusive (may exceed cut-off), monthly_price_cents |
| fact_transactions | transaction_id | user_id, transaction_date, transaction_type, subscription_id (0 for one-time purchase), gross_cents, refund_cents |
| user_milestones | user_id | immutable acquisition dimensions, binary milestones, observed_days, d1/d7/d30 flags |
| retention | install_date + channel + platform + age_day | eligible_users, retained_users |
| funnel | install_date + channel + platform | installs, onboard, activation, trial, paid; D14 mature only |
| daily_activity | activity date + channel + platform | active_users (distinct users that day) |
| daily_commerce | billing date + channel + platform + transaction_type | transactions, gross/refund/net cents |
| daily_mrr | snapshot date + channel + platform | active_subscriptions, mrr_cents |
| acquisition | install date + campaign | spend/clicks/impressions, installs, mature_installs, matured_payers, matured_revenue_cents, mature_spend_cents |

GA4-style events: first_open, session_start, onboarding_complete, activation, trial_start, subscription_start, subscription_renew, subscription_end, feature_use, purchase. Some are custom; these are not the actual GA4 export schema. No PII, advertising device IDs, native event_params or items arrays. Real GA4 export uses nested records and user_pseudo_id; see optional BigQuery adapter example and official reference https://support.google.com/analytics/answer/7029846 .
