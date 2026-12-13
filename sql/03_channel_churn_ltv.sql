-- Acquisition Channel Churn & Revenue Exposure using CTEs + Window Functions
WITH channel_stats AS (
    SELECT
        acquisition_channel,
        COUNT(DISTINCT customer_id) AS total_customers,
        SUM(churned) AS churned_customers,
        ROUND(AVG(churned) * 100.0, 2) AS churn_rate_pct,
        ROUND(AVG(monetary), 2) AS avg_customer_value,
        ROUND(SUM(CASE WHEN churned = 1 THEN monetary ELSE 0 END), 2) AS churned_revenue_exposure
    FROM churn_features
    GROUP BY acquisition_channel
)
SELECT
    acquisition_channel,
    total_customers,
    churned_customers,
    churn_rate_pct,
    avg_customer_value,
    churned_revenue_exposure,
    RANK() OVER (ORDER BY churn_rate_pct DESC) AS churn_rank
FROM channel_stats
ORDER BY churn_rank;
