CREATE OR REPLACE VIEW `__DATASET__.v_user_activity` AS
SELECT DISTINCT e.user_id,e.event_date,DATE_DIFF(CAST(e.event_date AS DATE),CAST(u.install_date AS DATE),DAY) AS age_day
FROM `__DATASET__.fact_events` e JOIN `__DATASET__.dim_user` u ON e.user_id=u.user_id
WHERE e.event_name='session_start';
CREATE OR REPLACE VIEW `__DATASET__.v_user_milestones` AS
WITH m AS (
 SELECT user_id,
 MIN(CASE WHEN event_name='first_open' THEN event_timestamp END) t_open,
 MIN(CASE WHEN event_name='onboarding_complete' THEN event_timestamp END) t_onboard,
 MIN(CASE WHEN event_name='activation' THEN event_timestamp END) t_activation,
 MIN(CASE WHEN event_name='trial_start' THEN event_timestamp END) t_trial,
 MIN(CASE WHEN event_name='subscription_start' THEN event_timestamp END) t_paid
 FROM `__DATASET__.fact_events` GROUP BY user_id
), r AS (
 SELECT user_id,MAX(CASE WHEN age_day=1 THEN 1 ELSE 0 END) d1,
 MAX(CASE WHEN age_day=7 THEN 1 ELSE 0 END) d7,
 MAX(CASE WHEN age_day=30 THEN 1 ELSE 0 END) d30 FROM `__DATASET__.v_user_activity` GROUP BY user_id
)
SELECT u.user_id,u.install_date,u.campaign_id,c.campaign_name,h.channel_name,h.is_paid,u.platform,u.country,
 1 AS installs,
 CASE WHEN t_onboard>=t_open AND t_onboard-t_open<86400000000 THEN 1 ELSE 0 END AS onboard,
 CASE WHEN t_activation>=t_onboard AND t_onboard>=t_open AND t_activation-t_open<86400000000 THEN 1 ELSE 0 END AS activation,
 CASE WHEN t_trial>=t_activation AND t_activation>=t_onboard AND t_onboard>=t_open AND t_trial-t_open<86400000000 THEN 1 ELSE 0 END AS trial,
 CASE WHEN t_paid>=t_trial AND t_trial>=t_activation AND t_activation>=t_onboard AND t_onboard>=t_open AND t_trial-t_open<86400000000 AND t_paid-t_open<1209600000000 THEN 1 ELSE 0 END AS paid,
 DATE_DIFF(DATE '2026-11-30',CAST(u.install_date AS DATE),DAY) AS observed_days,
 COALESCE(r.d1,0) d1,COALESCE(r.d7,0) d7,COALESCE(r.d30,0) d30
FROM `__DATASET__.dim_user` u JOIN `__DATASET__.dim_campaign` c ON u.campaign_id=c.campaign_id JOIN `__DATASET__.dim_channel` h ON c.channel_id=h.channel_id
JOIN m ON m.user_id=u.user_id LEFT JOIN r ON r.user_id=u.user_id;
-- Cohort day denominator: all users eligible for that exact observation day, not just returning users.
CREATE OR REPLACE VIEW `__DATASET__.v_retention` AS
WITH offsets AS (SELECT 1 AS age_day UNION ALL SELECT 7 UNION ALL SELECT 30)
SELECT u.install_date,u.channel_name,u.platform,o.age_day,COUNT(*) eligible_users,
 SUM(CASE WHEN o.age_day=1 THEN d1 WHEN o.age_day=7 THEN d7 ELSE d30 END) retained_users
FROM `__DATASET__.v_user_milestones` u CROSS JOIN offsets o WHERE u.observed_days>=o.age_day
GROUP BY u.install_date,u.channel_name,u.platform,o.age_day;
CREATE OR REPLACE VIEW `__DATASET__.v_funnel` AS
SELECT install_date,channel_name,platform,COUNT(*) installs,SUM(onboard) onboard,SUM(activation) activation,SUM(trial) trial,SUM(paid) paid
FROM `__DATASET__.v_user_milestones` WHERE observed_days>=14 GROUP BY install_date,channel_name,platform;
-- Activity is activity-day grain, not acquisition cohort grain.
CREATE OR REPLACE VIEW `__DATASET__.v_daily_activity` AS
SELECT a.event_date AS date_key,h.channel_name,u.platform,COUNT(DISTINCT a.user_id) active_users
FROM `__DATASET__.v_user_activity` a JOIN `__DATASET__.dim_user` u ON a.user_id=u.user_id JOIN `__DATASET__.dim_campaign` c ON u.campaign_id=c.campaign_id JOIN `__DATASET__.dim_channel` h ON c.channel_id=h.channel_id
GROUP BY a.event_date,h.channel_name,u.platform;
CREATE OR REPLACE VIEW `__DATASET__.v_daily_commerce` AS
SELECT t.transaction_date AS date_key,h.channel_name,u.platform,t.transaction_type,COUNT(*) transactions,
 SUM(t.gross_cents) gross_cents,SUM(t.refund_cents) refund_cents,SUM(t.gross_cents-t.refund_cents) net_cents
FROM `__DATASET__.fact_transactions` t JOIN `__DATASET__.dim_user` u ON t.user_id=u.user_id JOIN `__DATASET__.dim_campaign` c ON u.campaign_id=c.campaign_id JOIN `__DATASET__.dim_channel` h ON c.channel_id=h.channel_id
GROUP BY t.transaction_date,h.channel_name,u.platform,t.transaction_type;
-- MRR at end of each day, active iff start <= day < exclusive expiry. No annual plans; normalized to monthly price.
CREATE OR REPLACE VIEW `__DATASET__.v_daily_mrr` AS
SELECT d.date_key,h.channel_name,u.platform,COUNT(*) active_subscriptions,SUM(s.monthly_price_cents) mrr_cents
FROM `__DATASET__.dim_date` d JOIN `__DATASET__.fact_subscriptions` s ON s.start_date<=d.date_key AND s.end_date_exclusive>d.date_key
JOIN `__DATASET__.dim_user` u ON u.user_id=s.user_id JOIN `__DATASET__.dim_campaign` c ON c.campaign_id=u.campaign_id JOIN `__DATASET__.dim_channel` h ON h.channel_id=c.channel_id
GROUP BY d.date_key,h.channel_name,u.platform;
-- Acquisition-day spend and installs; paid cohort D14 revenue measured on a fixed install-age window.
CREATE OR REPLACE VIEW `__DATASET__.v_acquisition` AS
WITH revenue AS (
 SELECT t.user_id,SUM(t.gross_cents-t.refund_cents) net_cents
 FROM `__DATASET__.fact_transactions` t JOIN `__DATASET__.dim_user` u ON u.user_id=t.user_id
 WHERE DATE_DIFF(CAST(t.transaction_date AS DATE),CAST(u.install_date AS DATE),DAY) BETWEEN 0 AND 14 GROUP BY t.user_id
), installs AS (
 SELECT m.install_date,m.campaign_id,COUNT(*) installs,
 SUM(CASE WHEN m.observed_days>=14 THEN 1 ELSE 0 END) mature_installs,
 SUM(CASE WHEN m.observed_days>=14 THEN m.paid ELSE 0 END) matured_payers,
 SUM(CASE WHEN m.observed_days>=14 THEN COALESCE(r.net_cents,0) ELSE 0 END) matured_revenue_cents
 FROM `__DATASET__.v_user_milestones` m LEFT JOIN revenue r ON m.user_id=r.user_id GROUP BY m.install_date,m.campaign_id
)
SELECT d.date_key,c.campaign_id,c.campaign_name,h.channel_name,h.is_paid,
 COALESCE(a.impressions,0) impressions,COALESCE(a.clicks,0) clicks,COALESCE(a.spend_cents,0) spend_cents,
 COALESCE(i.installs,0) installs,COALESCE(i.mature_installs,0) mature_installs,COALESCE(i.matured_payers,0) matured_payers,
 COALESCE(i.matured_revenue_cents,0) matured_revenue_cents,
 CASE WHEN d.date_key<='2026-11-16' THEN COALESCE(a.spend_cents,0) ELSE 0 END mature_spend_cents
FROM `__DATASET__.dim_date` d CROSS JOIN `__DATASET__.dim_campaign` c JOIN `__DATASET__.dim_channel` h ON h.channel_id=c.channel_id
LEFT JOIN `__DATASET__.fact_ads_daily` a ON a.date_key=d.date_key AND a.campaign_id=c.campaign_id
LEFT JOIN installs i ON i.install_date=d.date_key AND i.campaign_id=c.campaign_id;
