-- Funnel Conversion & Cart Abandonment Summary
SELECT
    COUNT(*) AS total_months,
    SUM(sessions) AS total_sessions,
    SUM(cart_adds) AS total_cart_adds,
    SUM(purchases) AS total_purchases,
    ROUND(SUM(purchases) * 100.0 / NULLIF(SUM(sessions), 0), 2) AS overall_conversion_pct,
    ROUND((1.0 - SUM(purchases) * 1.0 / NULLIF(SUM(cart_adds), 0)) * 100.0, 2) AS cart_abandonment_pct
FROM funnel;
