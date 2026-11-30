-- KPI 3b: Top 10 products with the highest stockout rate (all stores together)
WITH product_stockouts AS (
    SELECT
        i.product_id,
        COUNT(*)                                              AS product_days,
        SUM(CASE WHEN i.closing_stock = 0 THEN 1 ELSE 0 END)  AS stockout_days
    FROM inventory_daily i
    GROUP BY i.product_id
)
SELECT
    p.product_id,
    p.product_name,
    p.category,
    ps.stockout_days,
    ROUND(ps.stockout_days * 100.0 / ps.product_days, 2)      AS stockout_rate_pct
FROM product_stockouts ps
JOIN products p ON p.product_id = ps.product_id
ORDER BY stockout_rate_pct DESC
LIMIT 10;
