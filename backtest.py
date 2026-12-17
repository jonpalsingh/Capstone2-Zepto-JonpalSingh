import os
import numpy as np
import pandas as pd
from forecast import _load_inputs, make_forecast

BACKTEST_ORIGINS = [94, 113, 134]
BACKTEST_OUT = "outputs/backtest.csv"
FORECAST_PATH = "outputs/forecast_next4w.csv"


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest(origins=BACKTEST_ORIGINS):
    """Run make_forecast at each historical origin and attach actuals and APE (C1)."""
    weekly_df, sku_df, cal_df = _load_inputs()
    frames = []

    for origin in origins:
        fc = make_forecast(origin, weekly_df, sku_df, cal_df)
        fc["origin"] = origin

        actuals = weekly_df[
            weekly_df["week_no"].between(origin + 1, origin + 4)
        ][["sku_id", "week_no", "is_festive_week", "weekly_units"]].rename(
            columns={"weekly_units": "actual_units"}
        )
        merged = fc.merge(actuals, on=["sku_id", "week_no"], how="inner")
        merged = merged.merge(sku_df[["sku_id", "category"]], on="sku_id", how="left")

        merged["no_uplift_units"] = merged["baseline_units"]
        merged["ape_model"] = ape(merged["actual_units"], merged["forecast_units"])
        merged["ape_no_uplift"] = ape(merged["actual_units"], merged["no_uplift_units"])
        frames.append(merged)

    backtest_df = pd.concat(frames, ignore_index=True)
    return backtest_df


def print_mape_tables(backtest_df):
    """Print C2 MAPE tables: overall, festive vs non-festive, and by category."""
    print("\n--- C2: Overall MAPE (%) ---")
    print(
        f"Model: {backtest_df['ape_model'].mean():.2f}% | "
        f"No-uplift baseline: {backtest_df['ape_no_uplift'].mean():.2f}%"
    )

    print("\n--- C2: Festive vs Non-Festive MAPE (%) ---")
    fest_tbl = (
        backtest_df.groupby("is_festive_week", as_index=False)[
            ["ape_model", "ape_no_uplift"]
        ]
        .mean()
        .round(2)
    )
    fest_tbl["week_type"] = fest_tbl["is_festive_week"].map(
        {0: "Non-festive", 1: "Festive"}
    )
    print(
        fest_tbl[["week_type", "ape_model", "ape_no_uplift"]].to_string(index=False)
    )

    print("\n--- C2: MAPE by Category (%) ---")
    cat_tbl = (
        backtest_df.groupby("category", as_index=False)[["ape_model", "ape_no_uplift"]]
        .mean()
        .round(2)
        .sort_values("category")
    )
    print(cat_tbl.to_string(index=False))


def compute_and_apply_band(backtest_df):
    """Compute C3 relative-error band and add lower_units/upper_units to forecast."""
    e = (backtest_df["actual_units"] - backtest_df["forecast_units"]) / backtest_df[
        "forecast_units"
    ]
    mu = float(e.mean())
    s = float(e.std(ddof=1))

    within_1s = float(((e >= mu - s) & (e <= mu + s)).mean() * 100)
    within_2s = float(((e >= mu - 2 * s) & (e <= mu + 2 * s)).mean() * 100)

    low_factor = 1.0 + mu - 1.96 * s
    high_factor = 1.0 + mu + 1.96 * s

    bt_lower = backtest_df["forecast_units"] * low_factor
    bt_upper = backtest_df["forecast_units"] * high_factor
    inside_band = float(
        (
            (backtest_df["actual_units"] >= bt_lower)
            & (backtest_df["actual_units"] <= bt_upper)
        ).mean()
        * 100
    )

    print("\n--- C3: Relative Error & Accuracy Band ---")
    print(f"mu = {mu:.4f}, s = {s:.4f}")
    print(f"Low factor (1 + mu - 1.96s) = {low_factor:.4f}")
    print(f"High factor (1 + mu + 1.96s) = {high_factor:.4f}")
    print(f"Within mu +/- 1s: {within_1s:.2f}% (empirical rule: 68%)")
    print(f"Within mu +/- 2s: {within_2s:.2f}% (empirical rule: 95%)")
    print(f"Backtest actuals inside band: {inside_band:.2f}%")

    fc = pd.read_csv(FORECAST_PATH)
    fc["lower_units"] = (fc["forecast_units"] * low_factor).clip(lower=0)
    fc["upper_units"] = fc["forecast_units"] * high_factor
    fc.to_csv(FORECAST_PATH, index=False)
    print(f"\nUpdated {FORECAST_PATH} with lower_units and upper_units ({len(fc)} rows).")


def main():
    """Run C1 backtest, print C2 tables, and apply C3 accuracy band."""
    os.makedirs("outputs", exist_ok=True)
    backtest_df = run_backtest()
    backtest_df.to_csv(BACKTEST_OUT, index=False)
    print(
        f"C1 saved {BACKTEST_OUT}: {len(backtest_df)} rows, "
        f"{backtest_df['sku_id'].nunique()} SKUs, "
        f"origins={sorted(backtest_df['origin'].unique().tolist())}"
    )
    print_mape_tables(backtest_df)
    compute_and_apply_band(backtest_df)


if __name__ == "__main__":
    main()
