# D2. AI Draft SQL Audit

## 1. Supplied Draft Output (Run on Raw Tables)

| category | diwali_week_units | base_units | draft_uplift |
| :--- | ---: | ---: | ---: |
| Beverages | 3415 | 3036 | 1.12 |
| Diyas & Decor | 1905 | 1280 | 1.49 |
| Dry Fruits | 1953 | 1192 | 1.64 |
| Snacks | 4829 | 3545 | 1.36 |
| Staples | 4112 | 4034 | 1.02 |
| Sweets | 2362 | 1600 | 1.48 |

---

## 2. Defects Found, Proof, and Fixes

### Defect 1: Wrong Diwali 2024 week (`week_no = 95` instead of `96`)
- **Proof query/result:** Querying `calendar` for `festival_label = 'Diwali' AND week_start LIKE '2024%'` returns:
  - `week_no = 96`, `week_start = 2024-10-28`, `festival_label = Diwali`
  - Week `95` is the Diwali run-up week, not Diwali week.
- **Fix:** Filter the target week to `week_no = 96` (and shift the 12-week baseline window to `84..95`).

### Defect 2: Uncleaned `sku_id` drops rows on `INNER JOIN`
- **Proof query/result:** Checking `raw_daily_sales` `LEFT JOIN sku_master` on `d.sku_id = s.sku_id`:
  - `raw_rows = 30,374`, `matched_rows = 28,225`, `dropped_rows = 2,149`
  - Rows with lowercase or trailing-space `sku_id` fail to match and are silently dropped.
- **Fix:** Run the query on the cleaned `weekly_demand` table produced in Part A (where `sku_id` is stripped and uppercased to `33` distinct SKUs).

### Defect 3: Festive weeks were not excluded from the baseline window
- **Proof query/result:** Querying `calendar` for `week_no BETWEEN 83 AND 94 AND is_festive_week = 1` returns **`4` festive weeks** included in the draft's baseline:
  - `86` (`2024-08-19`, Raksha Bandhan)
  - `88` (`2024-09-02`, Ganesh Chaturthi)
  - `92` (`2024-09-30`, Navratri)
  - `93` (`2024-10-07`, Navratri)
- **Fix:** Add `AND is_festive_week = 0` inside the `base` CTE (never filter with `festival_label = ''` because blank labels become `NULL` in SQLite).

### Defect 4: Raw duplicates and entry errors (`units_sold > 1,000`) inflate totals
- **Proof query/result:** Checking `raw_daily_sales.csv`:
  - Exact duplicate rows: **`50`**
  - Entry errors (`units_sold > 1,000`): **`12`**
- **Fix:** Query the cleaned `weekly_demand` table from Part A (`30,324` clean daily rows, duplicates removed, entry errors blanked).

### Defect 5: `SUM(d.units_sold)` undercounts weeks with blank daily rows
- **Proof:** Part A leaves **`254`** daily `units_sold` values blank (unrecorded or blanked entry errors). Raw `SUM` omits those days instead of scaling to a 7-day weekly rate.
- **Fix:** Use `weekly_units` (`7.0 * AVG(units_sold)`) from `weekly_demand` per rule **R1**.

---

## 3. Corrected Query (Run on Cleaned `weekly_demand`)

```sql
WITH wk AS (
    SELECT s.category, w.week_no, w.is_festive_week, SUM(w.weekly_units) AS units
    FROM weekly_demand w
    INNER JOIN sku_master s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week
),
base AS (
    SELECT category, AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 84 AND 95
      AND is_festive_week = 0
    GROUP BY category
)
SELECT w.category,
       ROUND(w.units, 0) AS clean_diwali_units,
       ROUND(b.base_units, 0) AS clean_base_units,
       ROUND(w.units / b.base_units, 2) AS corrected_uplift
FROM wk w
INNER JOIN base b ON w.category = b.category
WHERE w.week_no = 96
ORDER BY w.category;

```

## 4. Before and After (uplift by category)

| category | draft uplift | corrected uplift | corrected base_units | corrected diwali_week_units |
| :--- | :---: | :---: | :---: | :---: |
| Beverages | 1.12 | 1.17 | 3383 | 3970 |
| Diyas & Decor | 1.49 | 3.22 | 942 | 3033 |
| Dry Fruits | 1.64 | 2.27 | 1184 | 2689 |
| Snacks | 1.36 | 1.85 | 3683 | 6813 |
| Staples | 1.02 | 1.27 | 4060 | 5162 |
| Sweets | 1.48 | 2.46 | 1493 | 3670 |

**Why they differ:** The draft divided the Diwali run-up week (week 95), which is a smaller peak than Diwali week, by a baseline that still contained four festive weeks (86, 88, 92, 93), so the numerator was too low and the baseline too high. It also used raw data with duplicates, entry errors and `sku_id` values that did not join. The corrected query uses the cleaned `weekly_demand` table and compares the true Diwali week (week 96) with a baseline of non-festive weeks only (week 84 to 95), so the uplifts are larger, most of all for **Diyas & Decor** (3.22 against 1.49).
