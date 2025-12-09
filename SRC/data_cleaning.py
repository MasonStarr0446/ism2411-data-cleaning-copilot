import os
import re
import pandas as pd


# Load data from a CSV file path and return a pandas DataFrame.
def load_data(file_path: str) -> pd.DataFrame:
    """Load CSV into DataFrame.

    What: Read the CSV from `file_path` using pandas.
    Why: Centralize loading and provide a single place to handle read options.
    """
    return pd.read_csv(file_path)


# Standardize column names: lowercase, strip, replace spaces and punctuation with underscores.
def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize DataFrame column names.

    What: Convert column names to lowercase, strip whitespace, and replace
    non-alphanumeric characters with underscores.
    Why: Makes downstream column access predictable and consistent.
    """
    def _clean(name: str) -> str:
        name = str(name).strip().lower()
        name = re.sub(r"[^0-9a-z]+", "_", name)
        name = re.sub(r"_+", "_", name)
        return name.strip("_")

    df = df.rename(columns=_clean)
    return df


# Handle missing values for price and quantity consistently.
def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Fill or coerce missing values for price and quantity-like column.

    What: Ensure price and quantity are numeric, fill missing prices with
    product-level median (or global median if product median not available),
    and fill missing quantities with 0.
    Why: Missing prices prevent analysis; filling with a median is a simple,
    consistent approach. Missing quantities are likely entry omissions; 0
    keeps the row but marks no items sold.
    """
    df = df.copy()

    # Figure out which columns to treat as price and quantity
    price_col = "price"
    qty_col = "quantity"
    if price_col not in df.columns:
        raise KeyError(f"Expected price column '{price_col}' not found.")
    if qty_col not in df.columns and "qty" in df.columns:
        qty_col = "qty"
    elif qty_col not in df.columns:
        raise KeyError("Expected a quantity column ('quantity' or 'qty') not found.")

    # Ensure numeric types (coerce bad strings to NaN)
    df[price_col] = pd.to_numeric(df[price_col], errors="coerce")

    # Clean quantity-like column aggressively, then coerce to numeric
    df[qty_col] = (
        df[qty_col]
        .astype(str)
        .str.strip()
        .replace({"": None, "NA": None, "N/A": None, "null": None, "None": None})
    )
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce")

    # Fill price using product-level median when possible
    if "product_name" in df.columns:
        product_median = df.groupby("product_name")[price_col].transform("median")
        overall_median = df[price_col].median()
        df[price_col] = df[price_col].fillna(product_median)
        df[price_col] = df[price_col].fillna(overall_median)
    else:
        df[price_col] = df[price_col].fillna(df[price_col].median())

    # Fill missing quantities with 0 (consistent policy) and cast to int
    df[qty_col] = df[qty_col].fillna(0).round().astype(int)

    return df

# Remove rows with clearly invalid values (negative quantities or prices).
# Also strip leading/trailing whitespace from key text fields.
def remove_invalid_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows with negative price or negative quantity and tidy text fields.

    What: Drop rows where `price < 0` or `quantity < 0`. Strip whitespace
    from `product_name` and `category` to normalize text values.
    Why: Negative values are almost always data entry errors and will
    distort summaries; stripping fixes inconsistent user input.
    """
    # Strip whitespace from text fields if they exist
    for col in ("product_name", "category"):
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Remove rows where price or quantity is negative
    if "price" in df.columns and "quantity" in df.columns:
        mask_valid = (df["price"] >= 0) & (df["quantity"] >= 0)
        df = df[mask_valid].copy()
    else:
        df = df.copy()

    # Reset index after row removals for cleanliness
    df = df.reset_index(drop=True)
    return df


# ---------------------------
# Main script pipeline
# ---------------------------

if __name__ == "__main__":
    raw_path = "data/raw/sales_data_raw.csv"
    cleaned_path = "data/processed/sales_data_clean.csv"

    df_raw = load_data(raw_path)
    df_clean = clean_column_names(df_raw)
    df_clean = handle_missing_values(df_clean)
    df_clean = remove_invalid_rows(df_clean)

    out_dir = os.path.dirname(cleaned_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    df_clean.to_csv(cleaned_path, index=False)

    print("Cleaning complete. First few rows:")
    print(df_clean.head())
