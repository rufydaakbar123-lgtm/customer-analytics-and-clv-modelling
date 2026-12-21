/*
  File: 02_cohort_retention_analysis.sql
  Platform: SQL Server (T-SQL)
  Purpose: Compute monthly customer acquisition cohorts and retention percentages.
*/

WITH first_purchase AS (
    SELECT
        customer_id,
        DATEFROMPARTS(YEAR(MIN(order_date)), MONTH(MIN(order_date)), 1) AS cohort_month
    FROM dbo.retail_transactions
    WHERE order_status = 'COMPLETED'
    GROUP BY customer_id
),
activity AS (
    SELECT DISTINCT
        t.customer_id,
        f.cohort_month,
        DATEFROMPARTS(YEAR(t.order_date), MONTH(t.order_date), 1) AS order_month,
        DATEDIFF(
            MONTH,
            f.cohort_month,
            DATEFROMPARTS(YEAR(t.order_date), MONTH(t.order_date), 1)
        ) AS cohort_index
    FROM dbo.retail_transactions AS t
    INNER JOIN first_purchase AS f
        ON t.customer_id = f.customer_id
    WHERE t.order_status = 'COMPLETED'
),
cohort_sizes AS (
    SELECT
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_size
    FROM first_purchase
    GROUP BY cohort_month
)
SELECT
    a.cohort_month,
    a.cohort_index,
    c.cohort_size,
    COUNT(DISTINCT a.customer_id) AS retained_customers,
    CAST(100.0 * COUNT(DISTINCT a.customer_id) / NULLIF(c.cohort_size, 0) AS DECIMAL(6, 2)) AS retention_rate_pct
FROM activity AS a
INNER JOIN cohort_sizes AS c
    ON a.cohort_month = c.cohort_month
GROUP BY a.cohort_month, a.cohort_index, c.cohort_size
ORDER BY a.cohort_month, a.cohort_index;
