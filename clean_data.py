
import numpy as np
import pandas as pd
import os

os.makedirs('data', exist_ok=True)
raw = pd.read_csv('data/raw_daily_sales.csv')
print(raw.shape)
raw.head(10)

raw.info()

raw.describe()

"""## Before Clean: Find Dictinct SKU IDs , Duplicates Rows ,Units Sold Above 1000"""

# Before cleaning summary

print("BEFORE CLEANING")
print("--------------------")

print("Total Rows:", len(raw))
print("Unique SKUs:", raw['sku_id'].nunique())

# Check missing values
print("\nMissing Values:")
print(raw.isnull().sum())
# Units sold above 1000
print("\nUnits Sold above 1000:")
print((raw['units_sold'] > 1000).sum())
# Check duplicate rows
print("\nDuplicate Rows:", raw.duplicated().sum())

"""## Data Cleaning"""

# Make a copy of raw data
cleaned = raw.copy()


# BEFORE CLEANING
print("BEFORE CLEANING")
print("Total Rows:", len(cleaned))
print("Distinct SKU IDs:", cleaned['sku_id'].nunique())


# Rule 1: Drop exact duplicate rows
cleaned = cleaned.drop_duplicates()

print("\nAFTER RULE 1: DROP DUPLICATES")
print("Total Rows:", len(cleaned))
print("Distinct SKU IDs:", cleaned['sku_id'].nunique())


# Rule 2: Clean SKU ID
cleaned['sku_id'] = cleaned['sku_id'].str.strip().str.upper()

print("\nAFTER RULE 2: CLEAN SKU ID")
print("Total Rows:", len(cleaned))
print("Distinct SKU IDs:", cleaned['sku_id'].nunique())


# Rule 3: Clean selling price
cleaned['price_inr'] = (
    cleaned['selling_price']
    .astype(str)
    .str.replace(r'₹|Rs\.?', '', regex=True)
    .str.strip()
    .astype(float)
    .astype('Int64')
)

print("\nAFTER RULE 3: CLEAN PRICE")
print("Total Rows:", len(cleaned))
print("Distinct SKU IDs:", cleaned['sku_id'].nunique())


# Rule 4: Units sold above 1000 are entry errors
cleaned.loc[cleaned['units_sold'] > 1000, 'units_sold'] = pd.NA

print("\nAFTER RULE 4: FIX UNITS SOLD")
print("Total Rows:", len(cleaned))
print("Distinct SKU IDs:", cleaned['sku_id'].nunique())


# Rule 5: Keep blank units_sold values blank
cleaned['units_sold'] = cleaned['units_sold'].astype('Int64')

print("\nAFTER RULE 5: PRESERVE BLANKS")
print("Total Rows:", len(cleaned))
print("Distinct SKU IDs:", cleaned['sku_id'].nunique())


# Keep only required columns
cleaned = cleaned[['sale_date', 'sku_id', 'units_sold', 'price_inr']]


# Final cleaned data
print("\nCLEANING COMPLETED!")
print(cleaned.head())

"""## After Cleaning"""

print("AFTER CLEANING")
print("--------------------")

print("Total Rows:", len(cleaned))
print("Unique SKUs:", cleaned['sku_id'].nunique())

# Check missing values
print("\nMissing Values:")
print(cleaned.isnull().sum())

# Check duplicate rows
print("\nDuplicate Rows:", cleaned.duplicated().sum())

# Check sold above 1000
print("\nUnits Sold above 1000:")
print((cleaned['units_sold'] > 1000).sum())

print(cleaned.head(10))

cleaned.info()

cleaned.describe()

cleaned['price_inr'].sum()

"""## Download clean_daily_sales.csv"""

cleaned.to_csv('data/clean_daily_sales.csv', index=False)

print("File saved successfully!")