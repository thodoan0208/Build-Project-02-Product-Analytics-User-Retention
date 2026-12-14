# Project 02 — Product Analytics & User Retention
**Synthetic subscription-app case study | Middle–Senior Marketing / Product Data Analyst**
Portfolio by Doan Ngoc Anh Tho. This is a fictional training project, not employer data or evidence of real commercial impact. It explores the path from acquisition through onboarding, activation, trial, subscription and renewal, with maturity-aware user retention.

![Executive dashboard preview generated from SQL results](assets/dashboard_preview.png)

## Selected results (synthetic, Sep–Nov 2026)
| Metric | Result |
|---|---:|
| Installs | 10,357 |
| Event rows | 147,927 |
| D14-mature installs | 8,608 |
| Onboarding rate (mature cohort) | 71.38% |
| Trial-to-paid (mature cohort) | 53.00% |
| Exact D1 / D7 / D30 retention | 43.10% / 23.34% / 12.39% |
| Nov 30 DAU / active subscriptions | 1,138 / 920 |
| Nov 30 contracted MRR | $7,444.80 |
| Net cash billings / media spend | $22,512.72 / $15,737.68 |

TikTok shows lower CPI but weaker downstream retention and CAC than Google in this deliberately simulated case. Short-horizon ROAS and attribution are not incremental impact. Read [recommendations](docs/business_recommendations.md) for hypotheses, experiments and caveats.

## Architecture
![Data pipeline](assets/architecture.png)
![Star schema](assets/star_schema.png)

Eight source CSVs: conformed date, channel, campaign and user dimensions; daily paid media spend; flattened GA4-style events; subscriptions; transactions (initial and renewal billing plus one-time digital e-commerce purchases). Separate grains prohibit joins that multiply spend or revenue. Install-cohort, activity-date, billing-date and MRR-snapshot marts are independent. UTC, USD integer cents, deterministic seed 42. Five channels, two platforms, no real personal data.

## Run locally (no account required)
From the repository root with Python 3.10+:
    
    python -m pip install -r requirements.txt
    python -m src.generate
    python -m src.pipeline
    python -m unittest discover -v
    python -m src.analyze

Synthetic input and output CSVs are included; regeneration is optional. SQLite executes all local SQL with enforced constraints and no credentials. Exact tested package versions in requirements-tested.txt.

## Google Colab
Open notebook 01_event_warehouse_quality.ipynb from Upload, Run all and upload the delivered ZIP when prompted. It extracts to /content/product-analytics-retention. Open 02_funnel_retention.ipynb and 03_subscription_growth.ipynb in the same runtime or repeat ZIP upload. All code cells executed locally and outputs captured; Colab UI was not tested. Notebook 02 independently recalculates retention from events with pandas and compares to SQL; notebook 03 verifies MRR and net revenue.

## BigQuery + GA4
Two SQL variants: local SQLite (tested); GoogleSQL (cloud-ready template, not cloud executed). See [BigQuery/GA4 guide](docs/bigquery_ga4_guide.md) for explicit schema, upload script, dataset setup, seven analysis queries and a native GA4 nested event example. The optional cloud deploy script defaults to plan-only and refuses an existing dataset. The native GA4 export differs from our flattened data; official schema: https://support.google.com/analytics/answer/7029846 . No cloud credentials, APIs or real GA4 measurements included.

## Power BI
Three pages: Acquisition & Onboarding, Retention, Monetization & Activity. Import six preaggregated marts, create shared Date/Channel dimension relationships and use provided DAX. The screenshot is Python-generated, not a PBIX. DAX and layout are specifications not tested in Power BI Desktop.

## Repository contents
| Path | Purpose |
|---|---|
| data/raw | 8 synthetic source CSV tables |
| data/processed | 7 BI-ready analysis marts/exports |
| sql/local | schema, views, 7 tested analytics queries |
| sql/bigquery | GoogleSQL schema/views/reports, schema JSON, optional GA4 adapter |
| src | generator, pipeline, dashboard renderer, optional BigQuery deploy |
| notebooks | 3 locally executed Colab-ready notebooks |
| tests | 18 automated quality tests |
| reports | verified KPI CSVs, test results, versions |
| powerbi | DAX, 3-page layout and acceptance checks |
| docs | business case, metric contract, dictionary, architecture source, recommendations, cloud and Vietnamese guides |

## Methodology and limitations
- Ordered milestone timestamps, day-0 onboarding/trial, subscription paid by day 14, only D14-mature cohorts in funnel. First payment always day 7 by design.
- Dn retention is exact calendar day session activity divided by eligible installs. Recent cohorts are excluded; November D30 blank, November D7 partial. Different horizons have different eligible samples.
- One subscription per user, 30-day billing cycles, exclusive expiry, fixed monthly price. MRR is gross contracted snapshot, not cash or recognized revenue. Refunds credited to purchase date; no taxes, costs, profit, proration, late billing or free/annual plans.
- Media spend is by acquisition date/channel, not platform. Cohort D14 revenue includes one-time purchases and subscription billings. Attribution assumes assigned first acquisition channel and is non-causal.
- Simulated event returns stop at age 60, no long-term LTV forecast. Users are fictional IDs; real consent, identity resolution, late events and deduplication need separate implementation.
- 18 local tests pass; GoogleSQL variant and cloud setup, Colab UI and Power BI native runtime not tested. See reports/environment.txt.
- User must publish the repository themselves; no GitHub upload performed.

## Learn and present
[Vietnamese step-by-step learning guide](docs/learning_guide_vi.md). Demonstrate grain, clear KPI contracts, right-censoring, ordered funnels, nonadditive MRR, experiments and actionable insights; disclose simulated data.
