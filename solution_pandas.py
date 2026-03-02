"""
solution_pandas.py
------------------
Solution 2 – Pandas approach.

Connects to the SQLite3 database, loads each table into a DataFrame, performs
the aggregation using Pandas operations (no GROUP BY SQL), and writes the
result to a semicolon-delimited CSV file.
"""

import sqlite3
from pathlib import Path

import pandas as pd

from setup_db import DB_PATH, get_connection

OUTPUT_CSV = "output_pandas.csv"


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_tables(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    """Load all four tables into DataFrames."""
    tables = {}
    for table in ("Customer", "Sales", "Orders", "Items"):
        tables[table] = pd.read_sql_query(f"SELECT * FROM {table}", conn)
    return tables


# ---------------------------------------------------------------------------
# Transformation
# ---------------------------------------------------------------------------

def transform(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Apply business logic using Pandas:
    - Join Customer → Sales → Orders → Items
    - Filter customers aged 18-35
    - Exclude NULL quantities (not purchased)
    - Sum quantities per customer per item
    - Drop items where total == 0
    - Enforce integer quantities
    """
    customer = tables["Customer"]
    sales    = tables["Sales"]
    orders   = tables["Orders"]
    items    = tables["Items"]

    # Step 1 – filter age range
    customers_filtered = customer[customer["Age"].between(18, 35)]

    # Step 2 – join chain
    df = (
        customers_filtered
        .merge(sales,  on="CustomerID")
        .merge(orders, on="SalesID")
        .merge(items,  on="ItemID")
    )

    # Step 3 – drop rows where item was not purchased (NULL → NaN in pandas)
    df = df.dropna(subset=["Quantity"])

    # Step 4 – aggregate
    df = (
        df.groupby(["CustomerID", "Age", "ItemName"], as_index=False)
          .agg(Quantity=("Quantity", "sum"))
    )

    # Step 5 – omit items where total quantity == 0
    df = df[df["Quantity"] > 0]

    # Step 6 – enforce integer (no decimals)
    df["Quantity"] = df["Quantity"].astype(int)

    # Step 7 – rename & reorder columns to match expected output
    df = (
        df.rename(columns={"CustomerID": "Customer", "ItemName": "Item"})
          .sort_values(["Customer", "Item"])
          .reset_index(drop=True)
    )

    return df[["Customer", "Age", "Item", "Quantity"]]


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def write_csv(df: pd.DataFrame, output_path: str = OUTPUT_CSV) -> None:
    """Write DataFrame to a semicolon-delimited CSV file."""
    if df.empty:
        print("[WARN] No data to write.")
        return

    df.to_csv(output_path, sep=";", index=False)
    print(f"[Pandas] Results written to '{output_path}' ({len(df)} rows).")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    if not Path(DB_PATH).exists():
        print(f"[ERROR] Database '{DB_PATH}' not found. Run setup_db.py first.")
        return

    try:
        conn = get_connection()
        tables = load_tables(conn)
        conn.close()
    except sqlite3.Error as e:
        print(f"[ERROR] Failed to load tables: {e}")
        raise

    try:
        result = transform(tables)
    except Exception as e:
        print(f"[ERROR] Data transformation failed: {e}")
        raise

    try:
        write_csv(result)
    except OSError as e:
        print(f"[ERROR] Failed to write CSV: {e}")
        raise

    # Preview
    print("\nPreview:")
    print(result.to_csv(sep=";", index=False).strip())


if __name__ == "__main__":
    main()
