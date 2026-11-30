-- Profit leakage: products whose margin is below 5% (or negative)
-- Shows how much profit was lost because of discounts.
WITH product_totals AS (
    SELECT
        p.product_id,
        p.product_name,
        p.category,
        SUM(s.quantity * s.unit_price * (1 - s.discount_pct)) AS net_revenue,
        SUM(s.quantity * s.unit_cost)                         AS cogs,
        SUM(s.quantity * s.unit_price * s.discount_pct)       AS discount_amount,
        AVG(s.discount_pct) * 100                             AS avg_discount_pct
    FROM sales s
    JOIN products p ON p.product_id = s.product_id
    GROUP BY p.product_id, p.product_name, p.category
)
SELECT
    product_id,
    product_name,
    category,
    ROUND(avg_discount_pct, 1)                              AS avg_discount_pct,
    ROUND(net_revenue, 0)                                   AS net_revenue,
    ROUND(net_revenue - cogs, 0)                            AS gross_profit,
    ROUND((net_revenue - cogs) * 100.0 / net_revenue, 2)    AS profit_margin_pct,
    ROUND(discount_amount, 0)                               AS profit_lost_to_discount
FROM product_totals
WHERE (net_revenue - cogs) * 100.0 / net_revenue < 5
ORDER BY profit_margin_pct;
