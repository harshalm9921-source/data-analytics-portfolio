-- KPI 3: Stockout rate by store
-- Stockout rate = product-days with zero closing stock / total product-days x 100
SELECT
    st.store_id,
    st.store_name,
    COUNT(*)                                                         AS product_days,
    SUM(CASE WHEN i.closing_stock = 0 THEN 1 ELSE 0 END)             AS stockout_days,
    ROUND(SUM(CASE WHEN i.closing_stock = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS stockout_rate_pct,
    RANK() OVER (ORDER BY SUM(CASE WHEN i.closing_stock = 0 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) DESC) AS worst_rank
FROM inventory_daily i
JOIN stores st ON st.store_id = i.store_id
GROUP BY st.store_id, st.store_name
ORDER BY stockout_rate_pct DESC;
