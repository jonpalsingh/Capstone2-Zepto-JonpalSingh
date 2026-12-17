Zepto Mumbai dark-store category lead needs to approve SKU-level purchase orders every week ahead of Diwali so that sweets do not expire unsold and diyas do not stock out.

## Headline
The 30 core SKUs are forecast at **87,707.2 units (INR 34,970,763)** across weeks 145–148 (6 Oct to 2 Nov 2025), with a 95% accuracy band of **70,224.8 to 108,558.3 units (INR 28,000,126 to INR 43,284,519)**. Separately, the three cold-start SKUs (`SKU031`–`SKU033`) add **INR 4,043,766** (8,747.7 units) in `outputs/forecast_cold_start.csv` and are not included in the core cluster total.

## Context
Origin is week 144 (ending 5 Oct 2025). The backtest over origins 94, 113, and 134 cuts overall MAPE from **16.22%** (no-uplift baseline benchmark) to **8.81%** (model), and cuts festive-week MAPE from **28.17%** to **10.39%**. Because data is synthetic, real-world factors such as competitor discounts or weather have **cause unknown**.

## Insight
Peak demand falls in **week 147 (Diwali, 20 Oct 2025)** at **29,851.7 units (INR 12,222,899)**, versus 17,603.7 units (INR 6,908,891) in non-festive week 145. The five highest-value SKUs over the four weeks are:
- **SKU029 (Sugar 1kg, Staples):** 5,475.4 units, INR 3,449,487
- **SKU026 (Sunflower Oil 1L, Staples):** 3,447.4 units, INR 2,982,038
- **SKU030 (Ghee 500ml, Staples):** 4,818.3 units, INR 2,794,611
- **SKU006 (Almonds 500g, Dry Fruits):** 1,811.9 units, INR 1,938,768
- **SKU007 (Cashews 500g, Dry Fruits):** 1,830.2 units, INR 1,894,293

## Recommendation
By **10 Oct 2025**, the category lead should issue purchase orders covering the core forecast (**87,707.2 units**) with buffer stock toward the **upper band (108,558.3 units)** for non-perishable Diyas & Decor and Staples, while holding perishable Sweets near the **point forecast to lower band (70,224.8-unit cluster pace)** to limit expiry. Review actual week 145–146 sales against plan before releasing week 147 cold-start reorders.
