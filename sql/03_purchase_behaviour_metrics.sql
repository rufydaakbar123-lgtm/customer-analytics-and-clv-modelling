/*
  File: 03_purchase_behaviour_metrics.sql
  Platform: SQL Server (T-SQL)
  Purpose: Analyze repeat purchase intervals, basket metrics, and category mix.
*/

WITH ordered_orders AS (
    SELECT
        customer_id,
        order_id,
        order_date,
        category,
        order_value,
        LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS prev_order_date
    FROM dbo.retail_transactions
    WHERE order_status = 'COMPLETED'
)
SELECT
    category,
    COUNT(DISTINCT customer_id) AS unique_buyers,
    COUNT(DISTINCT order_id) AS total_orders,
    CAST(SUM(order_value) AS DECIMAL(18, 2)) AS total_revenue,
    CAST(AVG(order_value) AS DECIMAL(18, 2)) AS avg_basket_value,
    CAST(AVG(CAST(DATEDIFF(DAY, prev_order_date, order_date) AS FLOAT)) AS DECIMAL(10, 2)) AS avg_days_between_orders,
    CAST(100.0 * SUM(CASE WHEN prev_order_date IS NOT NULL THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS DECIMAL(6, 2)) AS repeat_order_share_pct
FROM ordered_orders
GROUP BY category
ORDER BY total_revenue DESC;
