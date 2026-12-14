# Metric contract
All ratios are ratios of sums over the selected filters. Undefined denominator returns blank. Date selection differs by report. Retention = exact day, NOT rolling or unbounded. Cut-off 2026-11-30 inclusive.
| KPI | Definition | Scope |
|---|---|---|
| Installs | distinct first-open users | synthetic user, not downloads |
| CPI | paid spend / paid installs | media-only, no platform breakdown |
| Onboarding rate | day-0 onboard / D14-mature installs | all funnel stages share maturity |
| Activation rate | ordered day-0 activation / D14-mature installs | custom event |
| Trial rate | ordered day-0 trial / activated | same cohort |
| Trial-to-paid | ordered paid within elapsed 14 days / trial | trial always starts day 0, billed day 7 in simulation |
| Install-to-paid | paid / mature installs | D14-mature cohorts only |
| Dn retention | unique users with session_start exactly n UTC calendar days after first open / installs with at least n days observed | n=1,7,30; includes nonreturners denominator |
| DAU | distinct users with session_start per UTC day | not additive across dates |
| Average DAU | mean of daily DAU including zero-activity dates | date filter |
| Paid CAC D14 | media spend for eligible install cohorts / paid subscriber conversions within 14 days | media-only |
| Paid ROAS D14 | net transaction revenue at install ages 0–14 inclusive / matched cohort media spend | includes one-time purchase; non-causal |
| Net cash billings | gross − refund | refund assigned transaction date; not accounting recognition |
| MRR | sum monthly price of active subscriptions on one snapshot date | start <= date < expiry; gross contracted MRR, not net of refund; simplified 30-day plans |
| First renewal rate | subscriptions whose expiry exceeds first 30-day term / subscriptions with first renewal date observed | not monthly churn or all renewal opportunities |
| Refund rate | refund/gross | value-weighted |

D1, D7 and D30 may use different populations. November D30 unavailable, not zero; partial D7 November only eligible installs. Trial funnel is an ordered timestamp check specific to synthetic data with a single milestone per user; actual repeated events require next qualifying event logic. D14 revenue uses inclusive calendar ages; paid window uses elapsed time <14 days (same outcomes here since payment always day 7). Simulated active event generation stops at day 60, so no meaningful long-term LTV. No causal lift, ad cost allocation by platform, or true store attribution.
