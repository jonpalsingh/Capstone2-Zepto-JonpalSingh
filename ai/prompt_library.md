# Prompt Library

## D1. Prompt for Part B Multiplier Step (R2, R3, R4)
...

---

### File 2: `ai/prompt_library.md` (`D1` + `D3`)

```python
%%writefile ai/prompt_library.md
# Prompt Library

## D1. Prompt for Part B Multiplier Step (R2, R3, R4)

### Task
Write a SQLite query (or documented Python/pandas function) that calculates festive-week multipliers per `(category, festival_label)` for a given forecast origin `O`, implementing rules **R2** (baseline), **R3** (festive ratio), and **R4** (multiplier) without using any data after `origin`.

### Context
Available tables and exact column names/types:
- `weekly_demand` (`sku_id` TEXT, `week_no` INTEGER, `week_start` TEXT `YYYY-MM-DD`, `is_festive_week` INTEGER `0`/`1`, `festival_label` TEXT or NULL, `weekly_units` REAL, `price_inr` INTEGER) — already cleaned per Part A and aggregated per **R1** (`7.0 * AVG(units_sold)`).
- `sku_master` (`sku_id` TEXT, `sku_name` TEXT, `category` TEXT, `launch_date` TEXT `YYYY-MM-DD`).
- `calendar` (`date` TEXT, `week_start` TEXT, `week_no` INTEGER, `festival_label` TEXT or NULL, `is_festive_week` INTEGER `0`/`1`).

### Constraints
1. **R2 Baseline:** For any SKU and target week `W`, baseline = mean of `weekly_units` over non-festive weeks (`is_festive_week = 0`) where `week_no BETWEEN W - 12 AND W - 1`. Only SKUs with at least `4` non-festive weeks in that window qualify; exclude cold-start SKUs.
2. **R3 Festive ratio:** For each festive week `W` (`is_festive_week = 1`) of a qualifying SKU, `ratio = weekly_units / baseline(W)`.
3. **R4 Multiplier:** For origin `O`, `multiplier` for each `(category, festival_label)` is the mean of R3 ratios across all qualifying SKUs in that category and all festive weeks with that label where `week_no <= O`.
4. **No leakage:** Do not use any row with `week_no > O`.
5. **Non-festive filter:** Filter non-festive weeks using `is_festive_week = 0` (never `festival_label = ''`).
6. Use only the columns listed above.
7. List assumptions instead of guessing.

### Format
Return:
1. The executable SQLite query (or Python function).
2. Output table columns: `category`, `festival_label`, `multiplier`, ordered by `category, festival_label`.
3. A short list of assumptions used and any rows/SKUs excluded by the 4-week rule.

---

## D3. Reusable Prompt Library Entry

- **Name:** `festive_multiplier_sql_audit`
- **Use When:** Building or auditing SQL/pandas uplift, baseline, or festive-multiplier calculations against a cleaned weekly table.
- **Inputs:** `{weekly_table}`, `{sku_table}`, `{calendar_table}`, `{origin_week}`, `{target_festival}`, `{baseline_window_weeks}`, `{min_non_festive_weeks}`
- **Prompt:**
  > Using only `{weekly_table}`, `{sku_table}`, and `{calendar_table}` (do not invent columns; list assumptions instead of guessing), compute the uplift multiplier for `{target_festival}` up to `{origin_week}`. Define baseline as the mean weekly demand over the preceding `{baseline_window_weeks}` weeks using only non-festive weeks (`is_festive_week = 0`), requiring at least `{min_non_festive_weeks}` qualifying weeks per SKU. Compute each SKU's festive ratio (`weekly_units / baseline`) and average by `(category, festival_label)` using only rows where `week_no <= {origin_week}`. Return columns `category, festival_label, multiplier` ordered by category and label.
- **Check Before Sending (D2 Defect Checklist):**
  - [ ] Confirm the exact `week_no` of `{target_festival}` directly in `calendar` (do not assume the week number—avoids Defect 1: week `95` vs `96`).
  - [ ] Confirm the query reads the **cleaned** table (`weekly_demand`), not raw data with unnormalized `sku_id` casing/spaces (avoids Defect 2: `2,149` dropped `INNER JOIN` rows).
  - [ ] Confirm `is_festive_week = 0` is included in the baseline CTE filter (avoids Defect 3: `4` festive weeks polluting the baseline).
  - [ ] Confirm exact duplicates (`50`) and entry errors (`units_sold > 1,000`, `12` rows) are already handled before aggregation (avoids Defect 4).
  - [ ] Confirm weekly demand uses the R1 rate (`7.0 * AVG(units_sold)`) rather than raw `SUM(units_sold)` over missing days (avoids Defect 5).
- **Last Updated:** 2026-12-17
