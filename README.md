# Capstone2-Zepto-JonpalSingh

SKU-level weekly demand forecasting pipeline for a Zepto Mumbai dark-store cluster across weeks 145–148 (6 Oct to 2 Nov 2025), built using Python (pandas, NumPy) and SQLite. All monetary values are in **INR**. All sales data is synthetic (`generate_data.py`).

## Repository Layout

- `README.md` — run order, A3 log, B2/B3 results, C2/C3 results, E2 model card, E3 summary, and pasted script output
- `generate_data.py`, `run_sql.py` — supplied scripts (unchanged)
- `clean_data.py`, `forecast.py`, `backtest.py` — cleaning (A1), forecasting (B1–B2), and backtesting (C1–C3)
- `sql/01_weekly_demand.sql`, `sql/02_rank_forecast.sql`, `sql/03_cold_start.sql` — SQL scripts
- `data/`, `outputs/` — generated and output CSV files
- `ai/prompt_library.md` (D1, D3), `ai/draft_audit.md` (D2) — AI prompting and SQL audit documentation
- `docs/decision_memo.md` (E1), `AI_LOG.md` (E4) — category lead decision memo and AI usage log

---

## E5. Run Order

Run from the repository root using relative paths only:

```bash
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python run_sql.py sql/02_rank_forecast.sql
python backtest.py
python run_sql.py sql/03_cold_start.sql
