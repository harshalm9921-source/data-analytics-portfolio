-- KPI 1c: Profit margin by category, ranked (window function RANK)
WITH category_totals AS (
    SELECT
        p.category,
        SUM(s.quantity * s.unit_price * (1 - s.discount_pct)) AS net_revenue,
        SUM(s.quantity * s.unit_cost)                         AS cogs
    FROM sales s
    JOIN products p ON p.product_id = s.product_id
    GROUP BY p.category
)
SELECT
    category,
    ROUND(net_revenue, 0)                                         AS net_revenue,
    ROUND(net_revenue - cogs, 0)                                  AS gross_profit,
    ROUND((net_revenue - cogs) * 100.0 / net_revenue, 2)          AS profit_margin_pct,
    ROUND(net_revenue * 100.0 / SUM(net_revenue) OVER (), 2)      AS revenue_share_pct,
    RANK() OVER (ORDER BY (net_revenue - cogs) * 1.0 / net_revenue DESC) AS margin_rank
FROM category_totals
ORDER BY margin_rank;
