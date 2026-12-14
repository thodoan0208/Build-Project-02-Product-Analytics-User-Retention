-- Q1 fixed D14-mature ordered funnel
SELECT channel_name,SUM(installs) installs,SUM(onboard) onboard,SUM(activation) activation,SUM(trial) trial,SUM(paid) paid,
 ROUND(100.0*SUM(onboard)/NULLIF(SUM(installs),0),2) onboard_pct,
 ROUND(100.0*SUM(paid)/NULLIF(SUM(trial),0),2) trial_to_paid_pct
FROM `__DATASET__.v_funnel` GROUP BY channel_name ORDER BY installs DESC;
-- Q2 exact-day retention with eligibility denominator
SELECT channel_name,age_day,SUM(eligible_users) eligible_users,SUM(retained_users) retained_users,
 ROUND(100.0*SUM(retained_users)/NULLIF(SUM(eligible_users),0),2) retention_pct
FROM `__DATASET__.v_retention` GROUP BY channel_name,age_day ORDER BY channel_name,age_day;
-- Q3 cohort heatmap, absent immature cells not zero
SELECT SUBSTR(install_date,1,7) cohort_month,age_day,SUM(eligible_users) eligible_users,SUM(retained_users) retained_users,
 ROUND(100.0*SUM(retained_users)/NULLIF(SUM(eligible_users),0),2) retention_pct
FROM `__DATASET__.v_retention` GROUP BY SUBSTR(install_date,1,7),age_day ORDER BY cohort_month,age_day;
-- Q4 campaign acquisition and mature cohort ROAS
SELECT channel_name,SUM(installs) installs,SUM(spend_cents)/100.0 spend_usd,
 CASE WHEN is_paid=1 THEN ROUND(SUM(spend_cents)/100.0/NULLIF(SUM(installs),0),2) END media_cpi,
 SUM(mature_installs) mature_installs,SUM(matured_payers) matured_payers,
 CASE WHEN is_paid=1 THEN ROUND(SUM(mature_spend_cents)/100.0/NULLIF(SUM(matured_payers),0),2) END media_cac_d14,
 CASE WHEN is_paid=1 THEN ROUND(1.0*SUM(matured_revenue_cents)/NULLIF(SUM(mature_spend_cents),0),2) END roas_d14
FROM `__DATASET__.v_acquisition` GROUP BY channel_name,is_paid ORDER BY installs DESC;
-- Q5 daily DAU and MRR separately aggregated to date
WITH a AS (SELECT date_key,SUM(active_users) dau FROM `__DATASET__.v_daily_activity` GROUP BY date_key),
m AS (SELECT date_key,SUM(active_subscriptions) active_subscriptions,SUM(mrr_cents) mrr_cents FROM `__DATASET__.v_daily_mrr` GROUP BY date_key),
t AS (SELECT date_key,SUM(net_cents) net_cents FROM `__DATASET__.v_daily_commerce` GROUP BY date_key)
SELECT d.date_key,COALESCE(a.dau,0) dau,COALESCE(m.active_subscriptions,0) active_subscriptions,
 COALESCE(m.mrr_cents,0)/100.0 mrr_usd,COALESCE(t.net_cents,0)/100.0 net_revenue_usd
FROM `__DATASET__.dim_date` d LEFT JOIN a ON a.date_key=d.date_key LEFT JOIN m ON m.date_key=d.date_key LEFT JOIN t ON t.date_key=d.date_key ORDER BY d.date_key;
-- Q6 cash revenue mix by month
SELECT SUBSTR(date_key,1,7) month,transaction_type,SUM(transactions) transactions,SUM(net_cents)/100.0 net_revenue_usd
FROM `__DATASET__.v_daily_commerce` GROUP BY SUBSTR(date_key,1,7),transaction_type;
-- Q7 paid subscription renewal success (first renewal opportunity per subscriber, mature only)
SELECT h.channel_name,COUNT(*) eligible_subscriptions,
 SUM(CASE WHEN s.end_date_exclusive>CAST(DATE_ADD(CAST(s.start_date AS DATE),INTERVAL 30 DAY) AS STRING) THEN 1 ELSE 0 END) renewed,
 ROUND(100.0*SUM(CASE WHEN s.end_date_exclusive>CAST(DATE_ADD(CAST(s.start_date AS DATE),INTERVAL 30 DAY) AS STRING) THEN 1 ELSE 0 END)/COUNT(*),2) renewal_pct
FROM `__DATASET__.fact_subscriptions` s JOIN `__DATASET__.dim_user` u ON u.user_id=s.user_id JOIN `__DATASET__.dim_campaign` c ON c.campaign_id=u.campaign_id JOIN `__DATASET__.dim_channel` h ON h.channel_id=c.channel_id
WHERE CAST(DATE_ADD(CAST(s.start_date AS DATE),INTERVAL 30 DAY) AS STRING)<='2026-11-30' GROUP BY h.channel_name;
