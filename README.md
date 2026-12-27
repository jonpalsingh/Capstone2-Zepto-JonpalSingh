# SKU-Level Demand-Forecasting Model

Zepto Mumbai dark-store cluster: SKU-level weekly demand forecast for weeks 145 to 148 (6 Oct to 2 Nov 2025), built with Python (pandas, NumPy) and SQLite. All monetary values are in **INR**. All sales data is synthetic (`generate_data.py`).

Capstone 2 | Applied AI & Data Intelligence, Vishlesan i-hub, IIT Patna | Batch: WE-DA-EN-II-2608

## Repository Layout

- `README.md` — run order, A3 log, B2/B3 results, C2/C3 results, E2 model card, E3 summary, and pasted script output
- `generate_data.py`, `run_sql.py` — supplied scripts (unchanged)
- `clean_data.py`, `forecast.py`, `backtest.py` — cleaning (A1), forecasting (B1–B2), and backtesting (C1–C3)
- `sql/01_weekly_demand.sql`, `sql/02_rank_forecast.sql`, `sql/03_cold_start.sql` — SQL scripts
- `data/`, `outputs/` — generated and output CSV files
- `ai/prompt_library.md` (D1, D3), `ai/draft_audit.md` (D2) — AI prompting and SQL audit documentation
- `docs/decision_memo.md` (E1), `AI_LOG.md` (E4) — category lead decision memo and AI usage log
- `cold_start.py` — cold-start forecast, Navratri check and intervals (E3)


## A1: Cleaning Output

| Step / Rule | Rows | Distinct `sku_id` | Notes |
| :--- | :---: | :---: | :--- |
| Before any rule | 30374 | 96 | — |
| **Rule 1:** drop exact duplicates | 30324 | 96 | — |
| **Rule 2:** strip + uppercase `sku_id` | 30324 | 33 | — |
| **Rule 3:** `selling_price` -> `price_inr` | 30324 | 33 | — |
| **Rule 4:** `units_sold > 1000` -> blank | 30324 | 33 | Values blanked by rule 4: **12** |
| **Rule 5:** other blanks left as blank | 30324 | 33 | Total blank `units_sold`: **254** |

> Saved `data/clean_daily_sales.csv`

## A2. Weekly Demand Table (SQL)

Command: `python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv`

Result: `data/weekly_demand.csv` has 4,332 rows across 33 SKUs; SKU031 to SKU033 have 4 weeks each.

Pasted output (`generate_data.py` and `weekly_demand.csv` shape):

```
30374 raw rows written
weekly_demand.csv shape: (4332 rows, 33 SKUs)
```

## A3. Data-Quality Log

| Rule | Description | Rows Affected | Verification Check |
| :--- | :--- | :--- | :--- |
| Rule 1 | Drop exact duplicate rows | 50 duplicate rows removed (`30,374` to `30,324`) | `cleaned.duplicated().sum()` equals `0` |
| Rule 2 | Strip whitespace and convert `sku_id` to uppercase | SKU formatting normalized (`96` distinct to `33` distinct) | `cleaned['sku_id'].nunique()` equals `33`; no leading/trailing spaces or lowercase IDs |
| Rule 3 | Convert `selling_price` text (`₹560`, `Rs. 560`) into whole-number `price_inr` | All `30,324` rows processed | `cleaned['price_inr'].dtype` is `Int64`, with `0` missing values |
| Rule 4 | Set `units_sold > 1,000` entry errors to blank | 12 invalid entries blanked | `(cleaned['units_sold'] > 1000).sum()` equals `0` |
| Rule 5 | Preserve existing blank `units_sold` values instead of replacing them with `0` | 242 existing blanks preserved; 12 invalid entries added; 254 total blanks | `cleaned['units_sold'].isna().sum()` equals `254` |

### Blank `units_sold` (254 total)

- **Do I need this column?** Yes. `units_sold` is the main demand measure required to calculate weekly product demand (R1).
- **What does a blank mean?** A blank (`NaN`/NULL) means the daily sales quantity is missing or the recorded value was invalid (above 1,000) and was blanked during cleaning. It does not mean zero sales.
- **Would filling it invent information?** Yes. Filling missing values with `0` or an estimated quantity would create sales information that was not present in the original dataset and could distort weekly demand calculations.

**Final decision:** All 254 missing `units_sold` values were kept blank. No missing values were replaced with zero.


## B2. Origin-144 Forecast Summary

Pasted output from `python forecast.py`:

    B2 saved outputs/forecast_next4w.csv: 120 rows, 30 SKUs

    Cluster forecast per week (INR):
     week_no week_start festival_label  forecast_units  value_inr
         145 2025-10-06                        17603.7    6908891
         146 2025-10-13  Diwali run-up         23751.0    9592995
         147 2025-10-20         Diwali         29851.7   12222899
         148 2025-10-27    Post-Diwali         16500.8    6245979

    Cold-start SKUs left out: SKU031, SKU032, SKU033

## B3. Top 3 SKUs per Category by 4-Week INR Value

Pasted output from `python run_sql.py sql/02_rank_forecast.sql`:

| category | category_rank | sku_id | sku_name | total_4w_units | total_4w_value_inr | category_share_pct |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: |
| Beverages | 1 | SKU025 | Rose Sharbat 750ml | 3881.6 | 1009205.0 | 30.52 |
| Beverages | 2 | SKU024 | Coconut Water 200ml | 2607.2 | 860389.0 | 26.02 |
| Beverages | 3 | SKU022 | Filter Coffee 250g | 4907.6 | 760681.0 | 23.00 |
| Diyas & Decor | 1 | SKU012 | Rangoli Colour Set | 2230.6 | 1070670.0 | 37.12 |
| Diyas & Decor | 2 | SKU011 | Clay Diya Pack of 12 | 1641.5 | 878183.0 | 30.45 |
| Diyas & Decor | 3 | SKU015 | Torana Door Hanging | 1617.2 | 363876.0 | 12.62 |
| Dry Fruits | 1 | SKU006 | Almonds 500g | 1811.9 | 1938768.0 | 24.49 |
| Dry Fruits | 2 | SKU007 | Cashews 500g | 1830.2 | 1894293.0 | 23.93 |
| Dry Fruits | 3 | SKU008 | Raisins 500g | 1749.1 | 1609152.0 | 20.33 |
| Snacks | 1 | SKU016 | Namkeen Mix 400g | 6054.0 | 1119986.0 | 36.65 |
| Snacks | 2 | SKU020 | Masala Peanuts 200g | 3286.6 | 591581.0 | 19.36 |
| Snacks | 3 | SKU018 | Chakli 250g | 4530.7 | 475725.0 | 15.57 |
| Staples | 1 | SKU029 | Sugar 1kg | 5475.4 | 3449487.0 | 28.42 |
| Staples | 2 | SKU026 | Sunflower Oil 1L | 3447.4 | 2982038.0 | 24.57 |
| Staples | 3 | SKU030 | Ghee 500ml | 4818.3 | 2794611.0 | 23.03 |
| Sweets | 1 | SKU005 | Rasgulla Tin 1kg | 2344.6 | 1582579.0 | 27.90 |
| Sweets | 2 | SKU004 | Motichoor Ladoo 500g | 2830.3 | 1273620.0 | 22.46 |
| Sweets | 3 | SKU002 | Soan Papdi 500g | 1520.1 | 1254076.0 | 22.11 |

## C1, C2 & C3. Backtest Results and Accuracy Band

Pasted output from `python backtest.py`:

    C1 saved outputs/backtest.csv: 360 rows, 30 SKUs, origins=[94, 113, 134]

    --- C2: Overall MAPE (%) ---
    Model: 8.81% | No-uplift baseline: 16.22%

    --- C2: Festive vs Non-Festive MAPE (%) ---
      week_type  ape_model  ape_no_uplift
    Non-festive       7.69           7.69
        Festive      10.39          28.17

    --- C2: MAPE by Category (%) ---
         category  ape_model  ape_no_uplift
        Beverages       7.93          11.05
    Diyas & Decor      10.07          20.11
       Dry Fruits      10.10          18.59
           Snacks       8.70          16.27
          Staples       8.17           9.21
           Sweets       7.92          22.10

    --- C3: Relative Error & Accuracy Band ---
    mu = 0.0192, s = 0.1115
    Low factor (1 + mu - 1.96s) = 0.8007
    High factor (1 + mu + 1.96s) = 1.2377
    Within mu +/- 1s: 66.94% (empirical rule: 68%)
    Within mu +/- 2s: 96.94% (empirical rule: 95%)
    Backtest actuals inside band: 96.67%

    Updated outputs/forecast_next4w.csv with lower_units and upper_units (120 rows).

### One-Sentence Verdicts (C2 & C3)

- **Overall MAPE (C2):** The festive-uplift model nearly halves overall error compared with the no-uplift baseline (`8.81%` vs `16.22%`).
- **Festive vs Non-Festive MAPE (C2):** Both models match on non-festive weeks (`7.69%`), while the uplift model cuts festive-week error from `28.17%` to `10.39%`.
- **Category MAPE (C2):** Every category improves with festive multipliers, with the largest error reductions in Sweets (`22.10%` to `7.92%`) and Diyas & Decor (`20.11%` to `10.07%`).
- **Accuracy Band (C3):** The relative-error distribution tracks the empirical rule closely (`66.94%` vs `68%`, `96.94%` vs `95%`), and `96.67%` of backtest actuals fall inside the `0.8007`–`1.2377` band, though this coverage is in-sample, so it may be optimistic for weeks 145 to 148.

## E2. Model Card

- **Forecast target & horizon:** Weekly unit demand (`weekly_units`) and INR value for 30 qualifying SKUs across weeks 145–148 (6 Oct to 2 Nov 2025), covering Diwali run-up (146), Diwali (147), and Post-Diwali (148).
- **Data & period:** Synthetic daily sales (`generate_data.py`), 144 whole weeks from 2 Jan 2023 to 5 Oct 2025 (30,374 raw rows; 30,324 clean rows; 4,332 SKU-week rows across 33 SKUs).
- **Method (5 lines):**
  1. Clean raw daily sales: drop exact duplicates, normalize `sku_id`, parse `price_inr`, blank `units_sold > 1,000`, keep blanks blank.
  2. Aggregate weekly demand in SQL as `7.0 * AVG(units_sold)` (R1).
  3. Compute baseline per SKU as mean `weekly_units` over non-festive weeks in `[W-12, W-1]`, requiring at least 4 weeks (R2).
  4. Compute `(category, festival_label)` multipliers as mean festive ratio using only `week_no <= origin` (R3, R4).
  5. Forecast `origin + 1..4` as `baseline(origin + 1) * multiplier`, then scale by relative-error band (R5, C3).
- **Accuracy bounds (C2 & C3):** Overall MAPE **8.81%** (vs **16.22%** no-uplift baseline); festive MAPE **10.39%** (vs **28.17%**); non-festive **7.69%**. Relative error `mu = 0.0192`, `s = 0.1115`; band factors `0.8007` to `1.2377`. Empirical coverage: **66.94%** within `mu ± 1s` (68% rule), **96.94%** within `mu ± 2s` (95% rule), **96.67%** backtest actuals inside band.
- **Drift risks (metric & re-fit threshold):**
  1. *Post-Diwali demand shift:* latest 4 weeks' mean `ape` > **1.5× backtest MAPE** (> 13.22%).
  2. *Festival timing or intensity shift:* any category's festive-week `ape` > **20%**.
  3. *Bias drift:* rolling 4-week mean relative error `|mu|` > **0.08** (4× backtest `|mu|`).
- **Limitations:** (1) All sales data is synthetic, not real Zepto data; (2) each festival appears only 2–3 times in history, giving small multiplier sample sizes; (3) external drivers (weather, stockouts, competitor promos) are absent, so unexplained swings have cause unknown.

## E3. Cold-Start Extension (`SKU031`–`SKU033`)

- **E3(b) Cold-start output (`outputs/forecast_cold_start.csv`):** `12` rows (`SKU031`–`SKU033` × weeks `145`–`148`), totaling **8,747.7 units (INR 4,043,766)** kept separate from the 30 core SKUs.
- **E3(c) Navratri Reality Check (weeks 143 & 144):**

| sku_id | week_no | actual_units | pred_units | navratri_mult | ape_pct |
| :--- | ---: | ---: | ---: | ---: | ---: |
| SKU031 | 143 | 886.0 | 764.78 | 1.248 | 13.68 |
| SKU031 | 144 | 718.0 | 764.78 | 1.248 | 6.51 |
| SKU032 | 143 | 804.0 | 630.66 | 1.248 | 21.56 |
| SKU032 | 144 | 791.0 | 630.66 | 1.248 | 20.27 |
| SKU033 | 143 | 409.0 | 337.40 | 1.108 | 17.51 |
| SKU033 | 144 | 370.0 | 337.40 | 1.108 | 8.81 |

  *Caveat:* The category Navratri multipliers already include weeks 143 and 144 for the 30 main SKUs, so this check is slightly optimistic and not strictly out-of-sample.

- **E3(d) Trust & Interval Note (under 80 words):**
  The category lead should treat the `SKU031`–`SKU033` forecasts cautiously because each rests on only `n = 2` non-festive weeks, versus up to 12 weeks for the 30 core SKUs. Their ±1.96 normal intervals (`530.68–695.32`, `388.88–622.12`, and `244.72–364.28` units) understate true uncertainty: with `n = 2`, a t-multiplier (`12.71` rather than `1.96`) would make each interval about **6.5 times wider**, so these intervals are optimistic. Order conservatively and adjust after week 145–146 actuals arrive.

## E5. Run Order

Run from the repository root using relative paths only:

    python generate_data.py
    python clean_data.py
    python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
    python forecast.py
    python run_sql.py sql/02_rank_forecast.sql
    python backtest.py
    python run_sql.py sql/03_cold_start.sql
    python cold_start.py
