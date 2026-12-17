-- B3: Top 3 SKUs per category by 4-week INR value with category share
WITH sku_totals AS (
    SELECT
        s.category,
        f.sku_id,
        s.sku_name,
        SUM(f.forecast_units) AS total_4w_units,
        SUM(f.value_inr) AS total_4w_value_inr
    FROM forecast_next4w f
    INNER JOIN sku_master s
        ON f.sku_id = s.sku_id
    GROUP BY
        s.category,
        f.sku_id,
        s.sku_name
),
ranked AS (
    SELECT
        category,
        sku_id,
        sku_name,
        total_4w_units,
        total_4w_value_inr,
        SUM(total_4w_value_inr) OVER (PARTITION BY category) AS category_total_inr,
        RANK() OVER (
            PARTITION BY category
            ORDER BY total_4w_value_inr DESC
        ) AS category_rank
    FROM sku_totals
)
SELECT
    category,
    category_rank,
    sku_id,
    sku_name,
    ROUND(total_4w_units, 1) AS total_4w_units,
    ROUND(total_4w_value_inr, 0) AS total_4w_value_inr,
    ROUND(100.0 * total_4w_value_inr / category_total_inr, 2) AS category_share_pct
FROM ranked
WHERE category_rank <= 3
ORDER BY
    category,
    category_rank;
