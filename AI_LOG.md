# AI_LOG

## Part A: Data Cleaning and Weekly Table

- **Task A1 (`clean_data.py`)**
  - **Tool:** ChatGPT 
  - **What I asked:** Help writing and reviewing `clean_data.py` to apply the 5 cleaning rules in order (drop exact duplicates, strip/uppercase `sku_id`, convert `selling_price` text to integer `price_inr` with `regex=True`, blank `units_sold > 1000`, keep remaining blanks blank) and print before/after row counts and distinct SKU counts.
  - **What I checked:** Ran the script in Colab and verified the exact counts against the brief: `30,374` raw rows reduced to `30,324` rows, `96` distinct `sku_id` values normalized to `33`, `12` values blanked by Rule 4, and `254` total blank `units_sold` values.
  - **What I changed:** Updated file paths to `data/raw_daily_sales.csv` and `data/clean_daily_sales.csv`, added `os.makedirs("data", exist_ok=True)`, removed duplicate `to_csv` calls, and removed notebook-only `display()` calls and Colab auto-generated header comments.

- **Task A2 (`sql/01_weekly_demand.sql`)**
  - **Tool:** ChatGPT
  - **What I asked:** SQL query structure to join `clean_daily_sales` and `calendar` on date, group by SKU and week, and compute `weekly_units = 7.0 * AVG(units_sold)` (R1). Also asked how to fix a `FileNotFoundError` when running `run_sql.py`.
  - **What I checked:** Ran `run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv` and checked the output shape and cold-start SKUs: `4,332` rows across `33` SKUs, with `SKU031`–`SKU033` having `4` weeks each.
  - **What I changed:** Created the `sql/` directory before writing `sql/01_weekly_demand.sql`, removed `%%writefile` magic lines from the final `.sql` file, and ensured `price_inr` and festive columns match the required schema.

- **Task A3 (`README.md` data-quality log)**
  - **Tool:** ChatGPT
  - **What I asked:** Formatting help for the A3 table covering all 5 cleaning rules and the three questions on blank `units_sold`.
  - **What I checked:** Matched every row count and check in the table (`50` duplicates dropped, `96` -> `33` SKUs, `12` blanked `> 1000`, `254` total blanks) directly against the Colab run output.
  - **What I changed:** Kept explanations plain and tied directly to verified outputs.

## Part B: Festive-Uplift Forecast

- **Task B1–B2 (`forecast.py` -> `outputs/forecast_next4w.csv`)**
  - **Tool:** Gemini
  - **What I asked:** Documented Python functions for R2 (`baseline`), R4 (`festive_multipliers(origin)`), and R5 (`make_forecast(origin)`) using only weeks `<= origin`, with origin `144` run script.
  - **What I checked:** Ran `!python forecast.py` in Colab and verified `outputs/forecast_next4w.csv` has `120` rows (`30` SKUs × `4` weeks), week `147` (`2025-10-20`) carries the label `Diwali` (`29,851.7` units, `INR 12,222,899`), and `SKU031, SKU032, SKU033` are excluded as cold-start SKUs.
  - **What I changed:** Kept only relative paths (`data/`, `outputs/`), docstrings, and `snake_case` naming; verified no future data leakage after `origin`.

- **Task B3 (`sql/02_rank_forecast.sql`)**
  - **Tool:** Gemini
  - **What I asked:** SQLite query using CTEs, `RANK()` window function, and window `SUM()` to get the top 3 SKUs per category by 4-week INR value and category share.
  - **What I checked:** Ran `!python run_sql.py sql/02_rank_forecast.sql` and confirmed `18` rows (`6` categories × top `3` SKUs) with consistent INR totals and category share percentages.
  - **What I changed:** Pasted the verified result table into `README.md` under label `B3`.

## Part C: Backtest and Accuracy Bounds

- **Task C1–C3 (`backtest.py` -> `outputs/backtest.csv`)**
  - **Tool:** Gemini
  - **What I asked:** Backtest script running `make_forecast` at origins `94`, `113`, and `134`, using the supplied `ape()` helper unchanged, printing C2 MAPE tables, and computing the C3 `mu ± 1.96s` band.
  - **What I checked:** Ran `!python backtest.py` and verified `outputs/backtest.csv` has `360` rows (`3` origins × `30` SKUs × `4` weeks), overall MAPE is `8.81%` vs `16.22%` no-uplift baseline, festive MAPE is `10.39%` vs `28.17%`, non-festive is `7.69%`, `mu = 0.0192`, `s = 0.1115`, empirical coverage is `66.94%` (`±1s`) and `96.94%` (`±2s`), and `96.67%` of backtest actuals lie inside the band (`0.8007` to `1.2377` factors).
  - **What I changed:** Verified `lower_units` and `upper_units` were appended to `outputs/forecast_next4w.csv` (`120` rows).

## Part D: AI-Assisted Check

- **Task D1 & D3 (`ai/prompt_library.md`)**
  - **Tool:** Gemini
  - **What I asked:** Structured Task / Context / Constraints / Format prompt for R2–R4 multiplier logic and a reusable prompt-library entry containing the D2 defect checklist.
  - **What I checked:** Confirmed all required D1 fields (`use only the columns listed`, `list assumptions instead of guessing`, exact table/column types, `is_festive_week = 0`) and all D3 fields (`Name`, `Use When`, `Inputs` in `{curly brackets}`, `Prompt`, `Check Before Sending`, `Last Updated`).
  - **What I changed:** Fixed `SyntaxError` by placing `%%writefile ai/prompt_library.md` on Line 1 of the Colab cell and ensured the D3 checklist covers all 5 defects proven in D2.

- **Task D2 (`ai/draft_audit.md`)**
  - **Tool:** Gemini
  - **What I asked:** SQL audit script to execute the supplied AI draft on raw tables, prove defects with queries/numbers, and build a before-and-after uplift table on cleaned `weekly_demand`.
  - **What I checked:** Executed the queries in Colab and verified all 5 defects: wrong Diwali 2024 week (`week_no = 95` vs `96`), `2,149` dropped raw rows on `INNER JOIN` (`30,374` -> `28,225`), `4` festive weeks inside baseline window (`86`, `88`, `92`, `93`), `50` exact duplicates and `12` entry errors (`units_sold > 1,000`), and raw `SUM` vs R1 `7.0 * AVG(units_sold)`. Verified corrected uplift (`Diyas & Decor`: `1.49` -> `3.22`, `Sweets`: `1.48` -> `2.46`).
  - **What I changed:** Created the `ai/` folder before writing the file and added a clean Markdown before-and-after table with a brief explanation.

## Part E: Decision, Extension and Repository

- **Task E1 (`docs/decision_memo.md`)**
  - **Tool:** Gemini
  - **What I asked:** Draft a plain-tone decision memo (under 300 words) for the category lead with the required opening line and four labelled sections (`Headline`, `Context`, `Insight`, `Recommendation`).
  - **What I checked:** Verified every figure against `outputs/forecast_next4w.csv` (`87,707.2` units, `INR 34,970,763`, band `70,224.8` to `108,558.3` units / `INR 28,000,126` to `INR 43,284,519`, peak week `147`, top 5 SKUs) and `outputs/forecast_cold_start.csv` (`INR 4,043,766`, `8,747.7` units kept separate).
  - **What I changed:** Confirmed no dollar signs, no hype words, no external links, and added `cause unknown` for unrecorded drivers.

- **Task E2 & E5 (`README.md` model card & run order)**
  - **Tool:** Gemini
  - **What I asked:** Draft the `Model card` section (under 350 words) with C2/C3 numbers, three drift risks with thresholds, three limitations, and the reproducible run order.
  - **What I checked:** Cross-checked all metrics against script outputs and confirmed all scripts use relative paths only.
  - **What I changed:** Kept every file on branch `main` following the brief's repository layout table.

- **Task E3 (`sql/03_cold_start.sql`, `outputs/forecast_cold_start.csv`)**
  - **Tool:** Gemini
  - **What I asked:** SQL query for SKUs with fewer than 4 non-festive weeks in weeks `133`–`144`, Python script for `outputs/forecast_cold_start.csv`, Navratri weeks `143`–`144` reality check, and `±1.96 × (SD / √n)` intervals.
  - **What I checked:** Confirmed `12` rows in `outputs/forecast_cold_start.csv` (`SKU031`–`SKU033` × `4` weeks), Navratri APEs (`6.51%` to `21.56%`), and sample-size intervals (`530.68–695.32`, `388.88–622.12`, `244.72–364.28` units).
  - **What I changed:** Noted that Navratri weeks `143`–`144` are already included in the core multipliers and that with `n = 2`, a t-multiplier (`12.71` vs `1.96`) would widen intervals by ~6.5×.

## Analysis Limits
- All sales data is synthetic (generated by `generate_data.py`), not actual Zepto dark-store data.
- Each festival appears only two or three times in the 144-week history, so festive multipliers have small sample sizes.
- The three cold-start SKUs (`SKU031`–`SKU033`) launched on `2025-09-08` have only `n = 2` non-festive weeks, making normal `1.96` intervals optimistic compared with a `t = 12.71` interval.
- External factors (weather, stockouts, competitor discounts, delivery delays, or marketing campaigns) are not in the data, so demand swings beyond calendar labels have cause unknown.






# AI_LOG

## Part A: Data Cleaning and Weekly Table

- **Task A1 (`clean_data.py`)**
  - **Tool:** ChatGPT
  - **What I asked:** Help writing and reviewing `clean_data.py` to apply the 5 cleaning rules in order (drop exact duplicates, strip/uppercase `sku_id`, convert `selling_price` text to integer `price_inr` with `regex=True`, blank `units_sold > 1000`, keep remaining blanks blank) and print before/after row counts and distinct SKU counts.
  - **What I checked:** Ran the script in Colab and verified the exact counts against the brief: `30,374` raw rows reduced to `30,324` rows, `96` distinct `sku_id` values normalized to `33`, `12` values blanked by Rule 4, and `254` total blank `units_sold` values.
  - **What I changed:** Updated file paths to `data/raw_daily_sales.csv` and `data/clean_daily_sales.csv`, added `os.makedirs("data", exist_ok=True)`, removed duplicate `to_csv` calls and notebook-only leftovers (unused `numpy` import, stray `raw.head(10)`, markdown-style comment strings).

- **Task A2 (`sql/01_weekly_demand.sql`)**
  - **Tool:** ChatGPT
  - **What I asked:** SQL query structure to join `clean_daily_sales` and `calendar` on date, group by SKU and week, and compute `weekly_units = 7.0 * AVG(units_sold)` (R1). Also asked how to fix a `FileNotFoundError` when running `run_sql.py`.
  - **What I checked:** Ran `run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv` and checked the output shape and cold-start SKUs: `4,332` rows across `33` SKUs, with `SKU031`-`SKU033` having `4` weeks each.
  - **What I changed:** Created the `sql/` directory before writing `sql/01_weekly_demand.sql`, removed `%%writefile` magic lines from the final `.sql` file, and ensured `price_inr` and festive columns match the required schema.

- **Task A3 (`README.md` data-quality log)**
  - **Tool:** ChatGPT
  - **What I asked:** Formatting help for the A3 table covering all 5 cleaning rules and the three questions on blank `units_sold`.
  - **What I checked:** Matched every row count and check in the table (`50` duplicates dropped, `96` -> `33` SKUs, `12` blanked `> 1000`, `254` total blanks) directly against the Colab run output.
  - **What I changed:** Kept explanations plain and tied directly to verified outputs.

## Part B: Festive-Uplift Forecast

- **Task B1-B2 (`forecast.py` -> `outputs/forecast_next4w.csv`)**
  - **Tool:** Gemini
  - **What I asked:** Documented Python functions for R2 (`baseline`), R4 (`festive_multipliers(origin)`), and R5 (`make_forecast(origin)`) using only weeks `<= origin`, with an origin `144` run script.
  - **What I checked:** Ran `forecast.py` in Colab and verified `outputs/forecast_next4w.csv` has `120` rows (`30` SKUs x `4` weeks), week `147` (`2025-10-20`) carries the label `Diwali` (`29,851.7` units, `INR 12,222,899`), and `SKU031`, `SKU032`, `SKU033` are excluded as cold-start SKUs.
  - **What I changed:** Kept only relative paths (`data/`, `outputs/`), docstrings, and `snake_case` naming; checked that no data after `origin` is used.

- **Task B3 (`sql/02_rank_forecast.sql`)**
  - **Tool:** Gemini
  - **What I asked:** SQLite query using CTEs, `RANK()` window function, and window `SUM()` to get the top 3 SKUs per category by 4-week INR value and category share.
  - **What I checked:** Ran `run_sql.py sql/02_rank_forecast.sql` and confirmed `18` rows (`6` categories x top `3` SKUs) with consistent INR totals and category share percentages.
  - **What I changed:** Pasted the verified result table into `README.md` under label `B3`.

## Part C: Backtest and Accuracy Bounds

- **Task C1-C3 (`backtest.py` -> `outputs/backtest.csv`)**
  - **Tool:** Gemini
  - **What I asked:** Backtest script running `make_forecast` at origins `94`, `113`, and `134`, using the supplied `ape()` helper unchanged, printing C2 MAPE tables, and computing the C3 `mu +- 1.96s` band.
  - **What I checked:** Ran `backtest.py` and verified `outputs/backtest.csv` has `360` rows (`3` origins x `30` SKUs x `4` weeks), overall MAPE is `8.81%` vs `16.22%` for the no-uplift baseline, festive MAPE is `10.39%` vs `28.17%`, non-festive is `7.69%`, `mu = 0.0192`, `s = 0.1115`, coverage is `66.94%` (within 1 s) and `96.94%` (within 2 s), and `96.67%` of backtest actuals lie inside the band (factors `0.8007` to `1.2377`).
  - **What I changed:** Confirmed `lower_units` and `upper_units` were appended to `outputs/forecast_next4w.csv` (`120` rows).

## Part D: AI-Assisted Check

- **Task D1 and D3 (`ai/prompt_library.md`)**
  - **Tool:** Gemini
  - **What I asked:** A structured Task / Context / Constraints / Format prompt for the R2-R4 multiplier step, and a reusable prompt-library entry containing the D2 defect checklist.
  - **What I checked:** Confirmed all required D1 items (`use only the columns listed`, `list assumptions instead of guessing`, exact table and column types, `is_festive_week = 0`) and all D3 fields (`Name`, `Use When`, `Inputs` in `{curly brackets}`, `Prompt`, `Check Before Sending`, `Last Updated`).
  - **What I changed:** Removed the Colab `%%writefile` line and extra pasted text from the file, so it contains only D1 and D3, and made sure the D3 checklist has one check for each of the 5 defects proven in D2.

- **Task D2 (`ai/draft_audit.md`)**
  - **Tool:** Gemini
  - **What I asked:** SQL audit script to run the supplied AI draft on the raw tables, prove defects with queries and numbers, and build a before-and-after uplift table on the cleaned `weekly_demand`.
  - **What I checked:** Ran the queries and verified all 5 defects: wrong Diwali 2024 week (`week_no = 95` vs `96`), `2,149` raw rows dropped by the `INNER JOIN` (`30,374` -> `28,225`), `4` festive weeks inside the baseline window (`86`, `88`, `92`, `93`), `50` exact duplicates and `12` entry errors (`units_sold > 1,000`), and raw `SUM` vs R1 `7.0 * AVG(units_sold)`. Re-ran the corrected query and checked the uplifts (for example `Diyas & Decor` `1.49` -> `3.22`, `Sweets` `1.48` -> `2.46`).
  - **What I changed:** Added the corrected query, the before-and-after table and the "why they differ" explanation to the file. [CONFIRM: write here if you rewrote the explanation in your own words.]

## Part E: Decision, Extension and Repository

- **Task E1 (`docs/decision_memo.md`)**
  - **Tool:** Gemini
  - **What I asked:** A plain-tone decision memo (at most 300 words) for the category lead with the required opening line and four labelled sections (`Headline`, `Context`, `Insight`, `Recommendation`).
  - **What I checked:** Verified every figure against `outputs/forecast_next4w.csv` (`87,707.2` units, `INR 34,970,763`, band `70,224.8` to `108,558.3` units and `INR 28,000,126` to `INR 43,284,519`, peak week `147`, top 5 SKUs) and `outputs/forecast_cold_start.csv` (`INR 4,043,766`, `8,747.7` units, kept separate).
  - **What I changed:** Removed anything that was not backed by a figure, confirmed no dollar signs, no hype words and no links, and added `cause unknown` for unrecorded drivers. Memo length is 279 words.

- **Task E2 and E5 (`README.md` model card and run order)**
  - **Tool:** Gemini
  - **What I asked:** The `Model card` section (at most 350 words) with C2/C3 numbers, three drift risks with thresholds, three limitations, and the reproducible run order.
  - **What I checked:** Cross-checked all metrics against script outputs and confirmed all scripts use relative paths only.
  - **What I changed:** Added `cold_start.py` to the run order and the layout list, and kept every file on branch `main`.

- **Task E3 (`sql/03_cold_start.sql`, `cold_start.py`, `outputs/forecast_cold_start.csv`)**
  - **Tool:** Gemini
  - **What I asked:** SQL query for SKUs with fewer than 4 non-festive weeks in weeks `133`-`144`, a Python script (`cold_start.py`) for `outputs/forecast_cold_start.csv`, the Navratri weeks `143`-`144` reality check, and `+-1.96 x (SD / sqrt(n))` intervals.
  - **What I checked:** Confirmed `12` rows in `outputs/forecast_cold_start.csv` (`SKU031`-`SKU033` x `4` weeks, `INR 4,043,766`, `8,747.7` units), Navratri APEs (`6.51%` to `21.56%`), and the intervals (`530.68-695.32`, `388.88-622.12`, `244.72-364.28` units).
  - **What I changed:** Saved the Colab code as `cold_start.py` with a docstring, added it to the README run order, and noted that Navratri weeks `143`-`144` are already included in the core multipliers and that with `n = 2` a t-multiplier (`12.71` vs `1.96`) would widen intervals by about 6.5 times.

## Review and explanation (Claude)

- **Task: understanding the project and checking the repository**
  - **Tool:** Claude
  - **What I asked:** A step-by-step explanation of the brief (terms such as baseline, multiplier, MAPE, CTE, window function), and a review of my GitHub repository for mistakes.
  - **What I checked:** Re-ran the full run order from `generate_data.py` to `cold_start.py` and confirmed that `clean_daily_sales.csv`, `weekly_demand.csv`, `forecast_next4w.csv`, `backtest.csv` and `forecast_cold_start.csv` are reproduced exactly, and that `cold_start.py` prints the numbers used in the README and memo.
  - **What I changed:** Fixed the issues the review found: cleaned `prompt_library.md`, completed `draft_audit.md`, added the A1 output to the README, added `cold_start.py` with a docstring, and removed notebook leftovers from `clean_data.py`. [CONFIRM: delete or edit any line here that is not what you actually did.]

## Analysis Limits
- All sales data is synthetic (generated by `generate_data.py`), not actual Zepto dark-store data.
- Each festival appears only two or three times in the 144-week history, so festive multipliers have small sample sizes.
- The three cold-start SKUs (`SKU031`-`SKU033`) launched on `2025-09-08` have only `n = 2` non-festive weeks, so the normal `1.96` intervals are optimistic compared with a `t = 12.71` interval.
- External factors (weather, stockouts, competitor discounts, delivery delays, marketing campaigns) are not in the data, so demand swings beyond the calendar labels have cause unknown.
