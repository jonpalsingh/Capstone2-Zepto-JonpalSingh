# Capstone2-Zepto-JonpalSingh

## A3. Data-quality log

| Rule | Description | Rows Affected | Verification Check |
|---|---|---|---|
| Rule 1 | Drop exact duplicate rows | 50 duplicate rows removed (`30,374` → `30,324`) | `cleaned.duplicated().sum()` equals `0` |
| Rule 2 | Strip whitespace and convert `sku_id` to uppercase | SKU formatting normalized (`96` distinct → `33` distinct) | `cleaned['sku_id'].nunique()` equals `33`; no leading/trailing spaces or lowercase IDs |
| Rule 3 | Convert `selling_price` text (`₹560`, `Rs. 560`) into whole-number `price_inr` | All `30,324` rows processed | `cleaned['price_inr'].dtype` is `Int64`, with `0` missing values |
| Rule 4 | Set `units_sold > 1,000` entry errors to blank | 12 invalid entries blanked | `(cleaned['units_sold'] > 1000).sum()` equals `0` |
| Rule 5 | Preserve existing blank `units_sold` values instead of replacing them with `0` | 242 existing blanks preserved; 12 invalid entries added; 254 total blanks | `cleaned['units_sold'].isna().sum()` equals `254` |

### Blank `units_sold` (254 total)

- **Do I need this column?** Yes. `units_sold` is the main demand measure required to calculate weekly product demand (R1).

- **What does a blank mean?** A blank (`NaN`/NULL) means the daily sales quantity is missing or the recorded value was invalid (above 1,000) and was blanked during cleaning. It does not mean zero sales.

- **Would filling it invent information?** Yes. Filling missing values with `0` or an estimated quantity would create sales information that was not present in the original dataset and could distort weekly demand calculations.

**Final decision:** All 254 missing `units_sold` values were kept blank. No missing values were replaced with zero.
