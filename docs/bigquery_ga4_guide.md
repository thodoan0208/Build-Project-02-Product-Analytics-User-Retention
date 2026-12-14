# Optional BigQuery / GA4 deployment
Local workflow runs without a cloud account. The BigQuery variant uses GoogleSQL, explicit schema.json and CSV upload. No GCP project, credentials or native GA4 data are included; cloud queries and DAX are not executed. Avoid uploading sensitive company data.

1. Use a GCP project you control, enable BigQuery and verify billing/permissions/region policy. Install requirements-cloud.txt. Authenticate with Application Default Credentials through your own authorized Google Cloud tooling; never commit credentials.
2. Run python -m src.bigquery_deploy --project YOUR_PROJECT_ID --dataset product_analytics_demo (plan only). Add --execute only after checking costs and access. It creates a NEW dataset, refuses existing datasets and loads eight synthetic tables using explicit required fields, then creates eight views. Cloud resources may incur charges; remove the demo dataset afterward via console after verifying it is yours.
3. Alternative: create new dataset in console; replace __DATASET__ with project.dataset in sql/bigquery/01_schema.sql, execute DDL, load each raw CSV into its corresponding empty table (skip header, schema.json), then run 02_views.sql.
4. Replace __DATASET__ in 03_analysis.sql, execute seven reports separately. Compare totals to reports/ CSV. Run native query validation/dry run before executing; no cloud test was performed. Dates stored as ISO strings in this training schema with explicit DATE casts for arithmetic; in production use typed DATE/TIMESTAMP, partition event and transaction facts by date and cluster by user/campaign where justified. BigQuery doesn't rely on the local SQLite enforced constraints; port QA checks.
5. Real GA4 export differs from synthetic data. GA4 uses nested event_params, items, pseudo identity, property-timezone event_date and event_timestamp microseconds. The optional 04_ga4_adapter_example.sql illustrates native extraction only. It does not create a real warehouse or substitute for user identity/consent rules. Add custom event tracking for onboarding/activation, billing provider reconciliation, attribution and UTC vs local business-day conventions.

References (official):
- https://support.google.com/analytics/answer/7029846 (GA4 export schema)
- https://docs.cloud.google.com/bigquery/docs/schemas (explicit schemas)
- https://docs.cloud.google.com/bigquery/docs/loading-data-cloud-storage-csv (CSV load concepts)
