-- Excess inventory: product-store pairs holding more than 60 days of stock
-- Days of supply = average stock / average units sold per day
WITH stock_and_sales AS (
    SELECT
        store_id,
        product_id,
        AVG(closing_stock * 1.0) AS avg_stock_units,
        AVG(sold_qty * 1.0)      AS avg_daily_sales
    FROM inventory_daily
    GROUP BY store_id, product_id
)
SELECT
    ss.store_id,
    p.product_id,
    p.product_name,
    ROUND(ss.avg_stock_units, 0)                                AS avg_stock_units,
    ROUND(ss.avg_daily_sales, 2)                                AS avg_daily_sales,
    ROUND(ss.avg_stock_units / NULLIF(ss.avg_daily_sales, 0), 0) AS days_of_supply,
    ROUND(ss.avg_stock_units * p.unit_cost, 0)                  AS stock_value_locked
FROM stock_and_sales ss
JOIN products p ON p.product_id = ss.product_id
WHERE ss.avg_stock_units / NULLIF(ss.avg_daily_sales, 0) > 60
ORDER BY stock_value_locked DESC;
