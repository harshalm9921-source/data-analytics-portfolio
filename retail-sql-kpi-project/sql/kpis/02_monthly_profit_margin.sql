-- KPI 1b: Monthly profit margin with month-on-month change (window function LAG)
WITH monthly AS (
    SELECT
        d.yr_month,
        SUM(s.quantity * s.unit_price * (1 - s.discount_pct)) AS net_revenue,
        SUM(s.quantity * s.unit_cost)                         AS cogs
    FROM sales s
    JOIN dim_date d ON d.cal_date = s.sale_date
    GROUP BY d.yr_month
),
with_margin AS (
    SELECT
        yr_month,
        net_revenue,
        net_revenue - cogs                            AS gross_profit,
        (net_revenue - cogs) * 100.0 / net_revenue    AS margin_pct
    FROM monthly
)
SELECT
    yr_month,
    ROUND(net_revenue, 0)                                        AS net_revenue,
    ROUND(gross_profit, 0)                                       AS gross_profit,
    ROUND(margin_pct, 2)                                         AS profit_margin_pct,
    ROUND(margin_pct - LAG(margin_pct) OVER (ORDER BY yr_month), 2) AS margin_change_vs_prev_month,
    ROUND((net_revenue - LAG(net_revenue) OVER (ORDER BY yr_month)) * 100.0
          / LAG(net_revenue) OVER (ORDER BY yr_month), 2)        AS revenue_growth_pct
FROM with_margin
ORDER BY yr_month;
