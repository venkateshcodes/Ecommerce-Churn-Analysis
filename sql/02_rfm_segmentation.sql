-- RFM Segment Revenue Concentration using Window Functions
WITH seg_summary AS (
    SELECT
        rfm_segment,
        COUNT(DISTINCT customer_id) AS customers,
        ROUND(AVG(recency_days), 1) AS avg_recency_days,
        ROUND(AVG(frequency), 2) AS avg_frequency,
        ROUND(SUM(monetary), 2) AS total_revenue
    FROM rfm_segments
    GROUP BY rfm_segment
)
SELECT
    rfm_segment,
    customers,
    avg_recency_days,
    avg_frequency,
    total_revenue,
    ROUND(total_revenue * 100.0 / NULLIF(SUM(total_revenue) OVER (), 0), 2) AS revenue_share_pct,
    RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank
FROM seg_summary
ORDER BY revenue_rank;
