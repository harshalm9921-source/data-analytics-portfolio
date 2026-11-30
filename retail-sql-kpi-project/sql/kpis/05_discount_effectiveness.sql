-- Discount effectiveness: do bigger discounts sell more units, and what do they cost?
-- CASE groups each sale line into a discount band.
WITH banded AS (
    SELECT
        CASE
            WHEN discount_pct = 0     THEN '1. No discount'
            WHEN discount_pct <= 0.10 THEN '2. 1-10%'
            WHEN discount_pct <= 0.20 THEN '3. 11-20%'
            ELSE                           '4. Above 20%'
        END                                            AS discount_band,
        quantity,
        quantity * unit_price * (1 - discount_pct)     AS net_revenue,
        quantity * unit_cost                           AS cogs
    FROM sales
)
SELECT
    discount_band,
    COUNT(*)                                                  AS sale_lines,
    ROUND(AVG(quantity), 2)                                   AS avg_units_per_line,
    ROUND(SUM(net_revenue), 0)                                AS net_revenue,
    ROUND(SUM(net_revenue) - SUM(cogs), 0)                    AS gross_profit,
    ROUND((SUM(net_revenue) - SUM(cogs)) * 100.0 / SUM(net_revenue), 2) AS profit_margin_pct
FROM banded
GROUP BY discount_band
ORDER BY discount_band;
