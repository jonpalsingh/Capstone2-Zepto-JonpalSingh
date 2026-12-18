"""E3: cold-start forecast (b), Navratri check (c) and intervals (d).

Run: python cold_start.py   (after forecast.py and backtest.py)
"""

import numpy as np
import pandas as pd
from forecast import _load_inputs, festive_multipliers
from backtest import ape

weekly_df, sku_df, cal_df = _load_inputs()
mult_df = festive_multipliers(144, weekly_df, sku_df)
mult_map = {
    (r.category, r.festival_label): float(r.multiplier)
    for r in mult_df.itertuples(index=False)
}

# Cold-start SKUs: fewer than 4 non-festive weeks in 133..144
recent = weekly_df[weekly_df["week_no"].between(133, 144)]
non_fest_counts = (
    recent[recent["is_festive_week"] == 0]
    .groupby("sku_id")["week_no"]
    .count()
)
all_skus = sku_df["sku_id"].tolist()
cold_ids = sorted([s for s in all_skus if non_fest_counts.get(s, 0) < 4])
print("Cold-start SKUs:", cold_ids)

# Horizon weeks 145..148
horizon = (
    cal_df[cal_df["week_no"].between(145, 148)][
        ["week_no", "week_start", "festival_label", "is_festive_week"]
    ]
    .drop_duplicates()
    .sort_values("week_no")
)

# E3(b): Build outputs/forecast_cold_start.csv
rows = []
stats_rows = []
check_rows = []

for sid in cold_ids:
    srow = sku_df[sku_df["sku_id"] == sid].iloc[0]
    cat = srow["category"]
    sub = weekly_df[(weekly_df["sku_id"] == sid) & (weekly_df["week_no"] <= 144)]
    nf = sub[sub["is_festive_week"] == 0]["weekly_units"].dropna()
    n_weeks = len(nf)
    base = float(nf.mean())
    sd = float(nf.std(ddof=1)) if n_weeks > 1 else 0.0
    half_width_z = 1.96 * (sd / np.sqrt(n_weeks)) if n_weeks > 0 else 0.0
    price = float(sub.sort_values("week_no")["price_inr"].iloc[-1])

    stats_rows.append({
        "sku_id": sid,
        "sku_name": srow["sku_name"],
        "category": cat,
        "n_weeks": n_weeks,
        "baseline": round(base, 2),
        "sd": round(sd, 2),
        "lower_1_96": round(base - half_width_z, 2),
        "upper_1_96": round(base + half_width_z, 2),
    })

    # E3(b) weeks 145..148
    for wk in horizon.itertuples(index=False):
        mult = (
            mult_map.get((cat, wk.festival_label), 1.0)
            if wk.is_festive_week == 1
            else 1.0
        )
        fc_units = base * mult
        rows.append({
            "sku_id": sid,
            "week_no": int(wk.week_no),
            "festival_label": wk.festival_label,
            "n_weeks": int(n_weeks),
            "baseline_units": base,
            "multiplier": mult,
            "forecast_units": fc_units,
            "price_inr": int(round(price)),
            "value_inr": fc_units * price,
        })

    # E3(c) Reality check on Navratri weeks 143 and 144
    nav = sub[sub["week_no"].isin([143, 144])].sort_values("week_no")
    nav_mult = mult_map.get((cat, "Navratri"), 1.0)
    for nr in nav.itertuples(index=False):
        pred = base * nav_mult
        err = ape(nr.weekly_units, pred)
        check_rows.append({
            "sku_id": sid,
            "week_no": int(nr.week_no),
            "actual_units": round(nr.weekly_units, 2),
            "pred_units": round(pred, 2),
            "navratri_mult": round(nav_mult, 3),
            "ape_pct": round(err, 2),
        })

cold_df = pd.DataFrame(rows)
cold_df.to_csv("outputs/forecast_cold_start.csv", index=False)
print(f"\nE3(b) saved outputs/forecast_cold_start.csv: {len(cold_df)} rows")
print("Cold-start 4-week INR total:", round(cold_df["value_inr"].sum(), 0))
print("Cold-start 4-week units total:", round(cold_df["forecast_units"].sum(), 1))

print("\n--- E3(c): Navratri Reality Check (Weeks 143 & 144) ---")
print(pd.DataFrame(check_rows).to_string(index=False))

print("\n--- E3(d): Baseline +/- 1.96 * (SD / sqrt(n)) ---")
print(pd.DataFrame(stats_rows).to_string(index=False))

# Exact figures for E1 decision memo
fc = pd.read_csv("outputs/forecast_next4w.csv")
print("\n--- E1 Helper: Cluster 4-Week Totals (30 Main SKUs) ---")
print("Total units:", round(fc["forecast_units"].sum(), 1))
print("Total INR:", round(fc["value_inr"].sum(), 0))
print("Lower band units:", round(fc["lower_units"].sum(), 1), "| INR:", round((fc["lower_units"] * fc["price_inr"]).sum(), 0))
print("Upper band units:", round(fc["upper_units"].sum(), 1), "| INR:", round((fc["upper_units"] * fc["price_inr"]).sum(), 0))

print("\n--- E1 Helper: Top 5 SKUs by 4-Week INR Value ---")
top5 = (
    fc.groupby("sku_id", as_index=False)[["forecast_units", "value_inr"]]
    .sum()
    .merge(sku_df[["sku_id", "sku_name", "category"]], on="sku_id")
    .sort_values("value_inr", ascending=False)
    .head(5)
)
top5["forecast_units"] = top5["forecast_units"].round(1)
top5["value_inr"] = top5["value_inr"].round(0).astype(int)
print(top5[["sku_id", "sku_name", "category", "forecast_units", "value_inr"]].to_string(index=False))
