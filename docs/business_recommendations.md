# Decision memo (synthetic case only)
- 10,357 installs; 8,608 D14-mature installs; onboarding 71.38%; trial-to-paid 53.00%; D1/D7/D30 retention 43.10%, 23.34%, 12.39%. Nov 30 contracted MRR $7,444.80 across 920 active subscriptions; DAU 1,138. Net cash billings $22,512.72 and paid media spend $15,737.68 over the period; neither proves profit.
- TikTok CPI $1.63 vs Google $2.40; TikTok onboarding 55.98% vs Google 78.42%; TikTok D7 16.70% vs Google 24.61%; D14 CAC $30.57 vs $14.70. Lower CPI does not imply lower downstream acquisition cost.
- TikTok D14 ROAS 0.42x vs Google 0.70x. A short observation window misses later renewals and costs; do not conclude lifetime losses or recommend immediate cuts.
- First renewal among eligible subscriptions: TikTok 70/92 (76.09%), Google 166/212 (78.30%). Small cohorts and channel selection prevent causal statements.
- Mature funnel counts: 8,608 installs, 6,144 onboarded, 5,391 activated, 1,985 trials, 1,052 paid. Largest absolute loss is activation to trial (3,406 users); install to onboarding loses 2,464. Prioritize based on both business value and experiment feasibility.

## Experiments and action
| Priority | Hypothesis | Design & success criteria | Owner |
|---|---|---|---|
| 1 | Simplified onboarding improves early engagement in TikTok acquisition | Randomize user-level eligible installs to fewer steps vs control; primary day-0 activation, secondary mature D7 and D14 paid, guardrails crash/refund rates; size sample and preregister stopping rule | Product + Growth |
| 2 | Paywall timing reduces trial friction without harming retention | Randomize at activation, primary paid conversion per eligible activated user (intent-to-treat), guardrail D7, refunds, revenue per eligible user | Product |
| 3 | Acquisition creative promises mismatched experience | Randomized creative experiment; compare D14 CAC and downstream quality, check overlap and spend imbalance | Growth |
| 4 | Reminder improves renewal | Randomize eligible subscribers ahead of renewal, evaluate first renewal proportion and unsubscribe/refund guardrails | CRM |
| 5 | Budget shift based on lifetime economics | Collect longer history, costs, holdouts and LTV uncertainty; do not extrapolate average D14 ROAS as marginal effect | Finance / Growth |

Observed differences are intentionally encoded by the generator, not real differences between ad platforms. No experiment was actually conducted. Use a user-level randomized design where possible; sample ratio mismatch, repeated looks and multiple metrics must be handled.
