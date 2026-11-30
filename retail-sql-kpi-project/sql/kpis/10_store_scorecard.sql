-- Store scorecard: all three KPIs side by side, one row per store
WITH store_profit AS (
    SELECT
        store_id,
        SUM(quantity * unit_price * (1 - discount_pct)) AS net_revenue,
        SUM(quantity * unit_cost)                       AS cogs
    FROM sales
    GROUP BY store_id
),
store_stock AS (
    SELECT
        i.store_id,
        SUM(i.closing_stock * p.unit_cost) * 1.0 / COUNT(DISTINCT i.inv_date) AS avg_inv_value,
        SUM(CASE WHEN i.closing_stock = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS stockout_rate_pct
    FROM inventory_daily i
    JOIN products p ON p.product_id = i.product_id
    GROUP BY i.store_id
)
SELECT
    st.store_id,
    st.store_name,
    ROUND(sp.net_revenue, 0)                                    AS net_revenue,
    ROUND((sp.net_revenue - sp.cogs) * 100.0 / sp.net_revenue, 2) AS profit_margin_pct,
    ROUND(sp.cogs / ss.avg_inv_value, 2)                        AS inventory_turnover,
    ROUND(ss.stockout_rate_pct, 2)                              AS stockout_rate_pct,
    RANK() OVER (ORDER BY sp.net_revenue DESC)                  AS revenue_rank
FROM stores st
JOIN store_profit sp ON sp.store_id = st.store_id
JOIN store_stock ss  ON ss.store_id = st.store_id
ORDER BY revenue_rank;
