# Hướng dẫn Thơ thực hành Project 02 | Junior → Senior
Mục tiêu: tận dụng SQL/DWH/MIS để chuyển sang Product & Growth Analytics, phù hợp JD Vulcan Labs. Dự án cá nhân giả lập, không phải dự án đã làm tại công ty.

## Buổi 1 (2h): hiểu mobile subscription business
Đọc business_case.md, data_dictionary.md, kpi_definitions.md. Vẽ user journey First Open → Onboard → Activate → Trial → Paid → Renew. Phân biệt install và người dùng active; CPI, CAC, MRR và cash billings. Ví dụ: 100 installs, 60 onboard, 20 trial, 10 paid: onboarding 60%, trial→paid 50%; nếu 80 users đủ D7 và 20 quay lại đúng D7, retention 25%, không phải 20%. Nếu 10 active subscriptions $9.99 thì current MRR $99.90.

## Buổi 2 (3h): GitHub & SQL
1. Giải nén, tạo repo mới product-analytics-retention trên thodoan0208; upload nội dung folder, không upload zip lồng.
2. Google Colab → File Upload notebook 01; Run all, upload ZIP nếu được hỏi. Nếu máy có Python, chạy các command trong README từ root.
3. Đọc schema: dim_user, fact_events, fact_ads_daily, fact_subscriptions, fact_transactions. Viết query đếm user distinct thay vì đếm event.
4. Đọc CTE milestones và age_day. Tự viết query D7, kiểm tra numerator <= denominator; kiểm tra đủ tuổi cohort. Giải thích tại sao không join raw ads vào events.
5. Chạy 18 tests, xem report log. Tự tạo test cho event trước install và sai subscription ID trên bản sao.

## Buổi 3 (3h): Funnel, Retention, Growth
1. Chạy notebook 02, đọc code merge pandas, age_day, eligible users và assert so sánh SQL.
2. So sánh TikTok với Google; phân biệt CPI thấp với CAC thấp, cohort maturity và selection bias.
3. Vẽ heatmap D1/D7/D30 theo tháng, để blank November D30. Bài Senior: xây thêm D14 và rolling retention theo định nghĩa khác; không so sánh nếu cùng tên KPI mà khác mẫu.
4. Chạy notebook 03, kiểm tra MRR theo ngày, net revenue, renewal. Giải thích MRR không cộng dồn theo ngày.
5. Lập business memo Observation → Hypothesis → Experiment → Success metric; xem business_recommendations.md.

## Buổi 4 (3h): BI
Import sáu marts theo powerbi/dashboard_spec.md, tạo Date và Channel dimensions, single-direction relationships; paste từng DAX measure. Dựng 3 pages. Compare reports/executive_kpis.csv, lọc Organic và November, kiểm tra CAC blank và D30 blank. Xuất ảnh thật sau khi làm; preview hiện tại là Python.
## Buổi 5 (2–3h): BigQuery (tùy chọn) + phỏng vấn
Đọc bigquery_ga4_guide.md; chỉ bật cloud khi có quyền/budget. Chạy plan-only deploy trước, so sánh GoogleSQL DATE_DIFF với SQLite julianday. Chưa chạy BigQuery không được tự nhận cloud production experience.
Luyện trả lời bằng English: "I modeled a synthetic subscription app with event-level activity, acquisition and billing facts. I measured ordered onboarding conversion and exact-day retention using maturity-aware denominators, reconciled monetization metrics and proposed controlled experiments."
Follow-ups: Why are cohort denominators different? Why can cheap CPI hide expensive CAC? How would you handle anonymous-to-known identity, late arrivals, repeat trials, refund timing, missing event_params? How would you randomize a paywall experiment and set guardrails?
