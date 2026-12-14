# Business case: fictional mobile utility subscription app
The Growth and Product teams need to diagnose whether low-cost acquisition produces engaged subscribers and decide which onboarding and paywall steps deserve an experiment. The Finance team needs to distinguish billed cash flow from contracted monthly recurring revenue. The simulated app offers a free experience, a seven-day trial, a 30-day simplified monthly subscription, and optional one-time digital purchases (e-commerce).

## Scope
September 1–November 30, 2026, UTC; USD cents. 5 acquisition channels (Google Ads, Meta Ads, TikTok Ads, Organic, Referral), two platforms (Android/iOS). Single acquisition campaign per synthetic user. Each install records first_open and session_start. Day-0 onboarding, activation and trial occur in deterministic sequence; first payment after 7 days if conversion. Subscription renewal opportunities every 30 days; expiry is exclusive. Currency and identity are fictional. Marketing spend is independently aggregated at campaign/day; no ad-platform click ID.
## Decision questions
- Does lower CPI correlate with lower onboarding, retention or paid conversion?
- Which cohorts have matured for D1/D7/D30? Which are censored?
- Where is the biggest ordered funnel drop?
- Are short-horizon subscriber CAC and ROAS sufficient to justify investment? What incremental evidence would we need?
- How do cash revenue, subscriptions, renewal and MRR differ?
## Acceptance criteria
Validate fact grains, chronological order, user/activity identity, eligible cohort denominators, subscription linkage and spend/revenue reconciliation. No claims of actual user performance or causal marketing effects.
