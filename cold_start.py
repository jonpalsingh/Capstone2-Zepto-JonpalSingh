"""E3: forecast, Navratri reality check and intervals for cold-start SKUs (SKU031-SKU033).

Run:  python cold_start.py   (after forecast.py)
"""
import numpy as np
import pandas as pd
from forecast import load_weekly, festive_multipliers, baseline

ORIGIN = 144
COLD = ["SKU031", "SKU032", "SKU033"]


def own_baseline(weekly):
    """Baseline from each cold SKU's OWN non-festive weeks in 133-144 (n_weeks may be 2)."""
    win = weekly[(weekly["sku_id"].isin(COLD)) & (weekly["week_no"].between(133, 144))
                 & (weekly["is_festive_week"] == 0)]
    return (win.groupby("sku_id")["weekly_units"]
            .agg(baseline_units="mean", n_weeks="count", sd="std").reset_index())  # std = sample SD (n-1)


def main():
    weekly = load_weekly(ORIGIN)
    base = own_baseline(weekly)
    mult = festive_multipliers(ORIGIN, weekly)
    cat = weekly[["sku_id", "category"]].drop_duplicates()
    price = weekly.groupby("sku_id")["price_inr"].last().reset_index()
    base = base.merge(cat, on="sku_id").merge(price, on="sku_id")

    cal = pd.read_csv("data/calendar.csv")
    cal = cal[cal["week_no"].between(145, 148)].groupby("week_no").first().reset_index()
    cal = cal[["week_no", "festival_label"]]

    # (b) forecast weeks 145-148
    fc = base.merge(cal, how="cross").merge(mult, on=["category", "festival_label"], how="left")
    fc["multiplier"] = fc["multiplier"].fillna(1.0)
    fc["forecast_units"] = fc["baseline_units"] * fc["multiplier"]
    fc["value_inr"] = fc["forecast_units"] * fc["price_inr"]
    out = fc[["sku_id", "week_no", "festival_label", "n_weeks", "baseline_units", "multiplier",
              "forecast_units", "price_inr", "value_inr"]].sort_values(["sku_id", "week_no"])
    out.to_csv("outputs/forecast_cold_start.csv", index=False)
    print("E3(b): forecast_cold_start.csv rows =", len(out))
    print(out.round(2).to_string(index=False))
    print(f"Cold-start 4-week total: INR {out['value_inr'].sum():,.0f} (kept SEPARATE from cluster figure)")

    # (c) Navratri reality check, weeks 143-144
    nav = mult[mult["festival_label"] == "Navratri"].set_index("category")["multiplier"]
    chk = weekly[(weekly["sku_id"].isin(COLD)) & (weekly["week_no"].isin([143, 144]))].copy()
    chk = chk.merge(base[["sku_id", "baseline_units"]], on="sku_id")
    chk["predicted"] = chk["baseline_units"] * chk["category"].map(nav)
    chk["ape"] = abs(chk["weekly_units"] - chk["predicted"]) / chk["weekly_units"] * 100
    print("\nE3(c) Navratri reality check:")
    print(chk[["sku_id", "week_no", "category", "baseline_units", "predicted", "weekly_units", "ape"]]
          .round(2).to_string(index=False))
    print(f"mean ape = {chk['ape'].mean():.2f}%")

    # (d) interval: baseline +- 1.96 * SD / sqrt(n)
    base["half_width"] = 1.96 * base["sd"] / np.sqrt(base["n_weeks"])
    base["lower"] = base["baseline_units"] - base["half_width"]
    base["upper"] = base["baseline_units"] + base["half_width"]
    print("\nE3(d) baseline intervals (units/week):")
    print(base[["sku_id", "n_weeks", "baseline_units", "sd", "half_width", "lower", "upper"]]
          .round(2).to_string(index=False))
    print(f"t-multiplier for n=2 (df=1) is 12.71 -> 12.71/1.96 = {12.71/1.96:.2f}x wider")


if __name__ == "__main__":
    main()
