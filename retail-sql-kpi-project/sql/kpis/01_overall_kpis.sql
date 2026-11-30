-- KPI 1: Overall business health for 2024
-- Net revenue = quantity x price x (1 - discount)
-- COGS        = quantity x unit cost
-- Profit margin % = gross profit / net revenue x 100
WITH line_level AS (
    SELECT
        quantity,
        quantity * unit_price * (1 - discount_pct) AS net_revenue,
        quantity * unit_price * discount_pct       AS discount_amount,
        quantity * unit_cost                       AS cogs
    FROM sales
)
SELECT
    SUM(quantity)                                              AS units_sold,
    ROUND(SUM(net_revenue), 0)                                 AS net_revenue,
    ROUND(SUM(discount_amount), 0)                             AS discount_given,
    ROUND(SUM(cogs), 0)                                        AS cogs,
    ROUND(SUM(net_revenue) - SUM(cogs), 0)                     AS gross_profit,
    ROUND((SUM(net_revenue) - SUM(cogs)) * 100.0 / SUM(net_revenue), 2) AS profit_margin_pct
FROM line_level;
