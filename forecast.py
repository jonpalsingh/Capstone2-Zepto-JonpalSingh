import os
import pandas as pd

WEEKLY_PATH = "data/weekly_demand.csv"
SKU_PATH = "data/sku_master.csv"
CAL_PATH = "data/calendar.csv"
OUTPUT_PATH = "outputs/forecast_next4w.csv"


def _load_inputs():
    """Load weekly demand, SKU master, and calendar tables from data/."""
    weekly_df = pd.read_csv(WEEKLY_PATH)
    sku_df = pd.read_csv(SKU_PATH)
    cal_df = pd.read_csv(CAL_PATH)
    weekly_df["festival_label"] = weekly_df["festival_label"].fillna("")
    cal_df["festival_label"] = cal_df["festival_label"].fillna("")
    return weekly_df, sku_df, cal_df


def baseline(sku_id, week_no, weekly_df=None):
    """Compute the R2 baseline for a SKU at target week_no.

    Returns the mean weekly_units of non-festive weeks (is_festive_week == 0)
    among weeks [week_no - 12, week_no - 1], or None if fewer than 4 exist.
    """
    if weekly_df is None:
        weekly_df, _, _ = _load_inputs()
    window = weekly_df[
        (weekly_df["sku_id"] == sku_id)
        & (weekly_df["week_no"].between(week_no - 12, week_no - 1))
        & (weekly_df["is_festive_week"] == 0)
    ]["weekly_units"].dropna()
    if len(window) < 4:
        return None
    return float(window.mean())


def festive_multipliers(origin, weekly_df=None, sku_df=None):
    """Compute R4 festive multipliers per (category, festival_label) up to origin.

    Uses only weeks with week_no <= origin. For each festive week W of a
    qualifying SKU (R2), computes R3 ratio = weekly_units / baseline(W), then
    averages ratios by category and festival_label.
    """
    if weekly_df is None or sku_df is None:
        loaded_weekly, loaded_sku, _ = _load_inputs()
        weekly_df = loaded_weekly if weekly_df is None else weekly_df
        sku_df = loaded_sku if sku_df is None else sku_df

    hist = weekly_df[weekly_df["week_no"] <= origin].merge(
        sku_df[["sku_id", "category"]], on="sku_id", how="inner"
    )
    festive_rows = hist[hist["is_festive_week"] == 1]

    ratios = []
    for row in festive_rows.itertuples(index=False):
        base = baseline(row.sku_id, row.week_no, hist)
        if base is not None and base > 0 and pd.notna(row.weekly_units):
            ratios.append(
                {
                    "category": row.category,
                    "festival_label": row.festival_label,
                    "ratio": row.weekly_units / base,
                }
            )

    if not ratios:
        return pd.DataFrame(columns=["category", "festival_label", "multiplier"])

    return (
        pd.DataFrame(ratios)
        .groupby(["category", "festival_label"], as_index=False)["ratio"]
        .mean()
        .rename(columns={"ratio": "multiplier"})
    )


def make_forecast(origin, weekly_df=None, sku_df=None, cal_df=None):
    """Generate the R5 4-week forecast (origin + 1 to origin + 4) for qualifying SKUs.

    Uses only history with week_no <= origin for baseline and multipliers.
    """
    if weekly_df is None or sku_df is None or cal_df is None:
        loaded_weekly, loaded_sku, loaded_cal = _load_inputs()
        weekly_df = loaded_weekly if weekly_df is None else weekly_df
        sku_df = loaded_sku if sku_df is None else sku_df
        cal_df = loaded_cal if cal_df is None else cal_df

    hist = weekly_df[weekly_df["week_no"] <= origin].copy()
    mult_df = festive_multipliers(origin, hist, sku_df)
    mult_map = {
        (r.category, r.festival_label): float(r.multiplier)
        for r in mult_df.itertuples(index=False)
    }

    horizon = (
        cal_df[cal_df["week_no"].between(origin + 1, origin + 4)][
            ["week_no", "week_start", "festival_label", "is_festive_week"]
        ]
        .drop_duplicates()
        .sort_values("week_no")
    )
    latest_price = (
        hist.sort_values("week_no").groupby("sku_id")["price_inr"].last().to_dict()
    )
    seen_skus = set(hist["sku_id"].unique())

    rows = []
    for sku in sku_df.sort_values("sku_id").itertuples(index=False):
        if sku.sku_id not in seen_skus:
            continue
        base = baseline(sku.sku_id, origin + 1, hist)
        if base is None:
            continue
        price = float(latest_price[sku.sku_id])
        for wk in horizon.itertuples(index=False):
            mult = (
                mult_map.get((sku.category, wk.festival_label), 1.0)
                if wk.is_festive_week == 1
                else 1.0
            )
            forecast_units = base * mult
            rows.append(
                {
                    "sku_id": sku.sku_id,
                    "week_no": int(wk.week_no),
                    "week_start": wk.week_start,
                    "festival_label": wk.festival_label,
                    "baseline_units": base,
                    "multiplier": mult,
                    "forecast_units": forecast_units,
                    "price_inr": int(round(price)),
                    "value_inr": forecast_units * price,
                }
            )

    return pd.DataFrame(rows)


def main():
    """Run origin-144 forecast, save CSV, and print weekly summary and exclusions."""
    origin = 144
    weekly_df, sku_df, cal_df = _load_inputs()
    os.makedirs("outputs", exist_ok=True)

    forecast_df = make_forecast(origin, weekly_df, sku_df, cal_df)
    forecast_df.to_csv(OUTPUT_PATH, index=False)

    print(
        f"B2 saved {OUTPUT_PATH}: {len(forecast_df)} rows, "
        f"{forecast_df['sku_id'].nunique()} SKUs"
    )
    weekly_summary = (
        forecast_df.groupby(
            ["week_no", "week_start", "festival_label"], as_index=False
        )[["forecast_units", "value_inr"]]
        .sum()
        .sort_values("week_no")
    )
    weekly_summary["forecast_units"] = weekly_summary["forecast_units"].round(1)
    weekly_summary["value_inr"] = weekly_summary["value_inr"].round(0).astype(int)
    print("\nCluster forecast per week (INR):")
    print(weekly_summary.to_string(index=False))

    seen_skus = set(weekly_df[weekly_df["week_no"] <= origin]["sku_id"].unique())
    cold_start = sorted(seen_skus - set(forecast_df["sku_id"].unique()))
    print("\nCold-start SKUs left out:", ", ".join(cold_start))


if __name__ == "__main__":
    main()
