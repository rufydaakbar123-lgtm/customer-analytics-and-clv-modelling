/*
  File: 01_rfm_scoring_and_segmentation.sql
  Platform: ANSI SQL / SQL Server compatible pattern
  Purpose: Compute Recency, Frequency, Monetary (RFM) metrics, quintile scores,
           and customer segments for targeted retail retention actions.
*/

WITH analysis_anchor AS (
    SELECT DATEADD(DAY, 1, MAX(order_date)) AS snapshot_date
    FROM dbo.retail_transactions
    WHERE order_status = 'COMPLETED'
),
customer_metrics AS (
    SELECT
        t.customer_id,
        DATEDIFF(DAY, MAX(t.order_date), a.snapshot_date) AS recency_days,
        COUNT(DISTINCT t.order_id) AS frequency,
        CAST(SUM(t.order_value) AS DECIMAL(18, 2)) AS monetary_value,
        CAST(AVG(t.order_value) AS DECIMAL(18, 2)) AS avg_order_value
    FROM dbo.retail_transactions AS t
    CROSS JOIN analysis_anchor AS a
    WHERE t.order_status = 'COMPLETED'
    GROUP BY t.customer_id, a.snapshot_date
),
rfm_scores AS (
    SELECT
        customer_id,
        recency_days,
        frequency,
        monetary_value,
        avg_order_value,
        -- Lower recency_days = higher score (5 = most recent)
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary_value ASC) AS m_score
    FROM customer_metrics
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary_value,
    avg_order_value,
    r_score,
    f_score,
    m_score,
    CONCAT(r_score, f_score, m_score) AS rfm_code,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 4 THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score BETWEEN 2 AND 3 THEN 'Potential Loyalists'
        WHEN r_score >= 4 AND f_score = 1 THEN 'New Customers'
        WHEN r_score = 3 AND f_score <= 2 THEN 'Promising / Need Attention'
        WHEN r_score = 2 AND f_score >= 3 THEN 'At Risk'
        WHEN r_score = 1 AND f_score >= 4 THEN 'Cannot Lose Them'
        ELSE 'Hibernating'
    END AS customer_segment
FROM rfm_scores
ORDER BY monetary_value DESC;
