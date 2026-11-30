-- KPI 2: Inventory turnover by product
-- Inventory turnover = COGS / average inventory value
-- Average inventory value = average daily closing stock x unit cost
-- Days of inventory = 366 / turnover  (2024 has 366 days)
WITH cogs_by_product AS (
    SELECT product_id, SUM(quantity * unit_cost) AS cogs
    FROM sales
    GROUP BY product_id
),
avg_stock AS (
    SELECT product_id, store_id, AVG(closing_stock * 1.0) AS avg_units
    FROM inventory_daily
    GROUP BY product_id, store_id
),
avg_inventory_value AS (
    SELECT a.product_id, SUM(a.avg_units * p.unit_cost) AS avg_inv_value
    FROM avg_stock a
    JOIN products p ON p.product_id = a.product_id
    GROUP BY a.product_id
)
SELECT
    p.product_id,
    p.product_name,
    p.category,
    ROUND(c.cogs, 0)                                   AS cogs,
    ROUND(v.avg_inv_value, 0)                          AS avg_inventory_value,
    ROUND(c.cogs / v.avg_inv_value, 2)                 AS inventory_turnover,
    ROUND(366 / (c.cogs / v.avg_inv_value), 1)         AS days_of_inventory,
    CASE
        WHEN c.cogs / v.avg_inv_value < 6  THEN 'Slow moving'
        WHEN c.cogs / v.avg_inv_value > 20 THEN 'Fast moving'
        ELSE 'Normal'
    END                                                AS movement_flag,
    RANK() OVER (ORDER BY c.cogs / v.avg_inv_value DESC) AS turnover_rank
FROM products p
JOIN cogs_by_product c     ON c.product_id = p.product_id
JOIN avg_inventory_value v ON v.product_id = p.product_id
ORDER BY inventory_turnover;
