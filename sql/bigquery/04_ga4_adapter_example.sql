-- Optional native GA4 export example, NOT used or executed for synthetic data.
-- Replace placeholder project/dataset and date range; canonical identity policy must be defined.
-- Illustrates extraction, not a drop-in replacement for the warehouse's synthetic user IDs.
SELECT
 user_pseudo_id,
 PARSE_DATE('%Y%m%d',event_date) AS event_day,
 event_timestamp,
 event_name,
 (SELECT ANY_VALUE(p.value.int_value) FROM UNNEST(event_params) AS p WHERE p.key='ga_session_id') AS ga_session_id,
 platform,
 geo.country AS country
FROM `YOUR_PROJECT.analytics_PROPERTY_ID.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20260901' AND '20261130'
 AND user_pseudo_id IS NOT NULL;
