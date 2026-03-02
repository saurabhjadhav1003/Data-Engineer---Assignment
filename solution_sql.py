"""
solution_sql.py
---------------
Solution 1 – Pure SQL approach.

Connects to the SQLite3 database, runs a single SQL query to extract total
quantities per item per customer (age 18-35), and writes the result to a
semicolon-delimited CSV file.
"""

import csv
import sqlite3
from pathlib import Path

from setup_db import DB_PATH, get_connection

OUTPUT_CSV = "output_sql.csv"


# ---------------------------------------------------------------------------
# Query
# ---------------------------------------------------------------------------
QUERY = """
SELECT
    c.CustomerID  AS Customer,
    c.Age         AS Age,
    i.ItemName    AS Item,
    CAST(SUM(o.Quantity) AS INTEGER) AS Quantity
FROM Customer  c
JOIN Sales     s ON s.CustomerID = c.CustomerID
JOIN Orders    o ON o.SalesID    = s.SalesID
JOIN Items     i ON i.ItemID     = o.ItemID
WHERE c.Age BETWEEN 18 AND 35
  AND o.Quantity IS NOT NULL        -- exclude items that were not purchased
GROUP BY c.CustomerID, i.ItemID
HAVING SUM(o.Quantity) > 0          -- omit rows whose total is zero
ORDER BY c.CustomerID, i.ItemName
;
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def fetch_results(conn: sqlite3.Connection) -> list[dict]:
    """Execute the aggregation query and return a list of row dicts."""
    cursor = conn.execute(QUERY)
    columns = [description[0] for description in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def write_csv(rows: list[dict], output_path: str = OUTPUT_CSV) -> None:
    """Write rows to a semicolon-delimited CSV file."""
    if not rows:
        print("[WARN] No data to write.")
        return

    fieldnames = ["Customer", "Age", "Item", "Quantity"]

    with open(output_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)

    print(f"[SQL] Results written to '{output_path}' ({len(rows)} rows).")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    if not Path(DB_PATH).exists():
        print(f"[ERROR] Database '{DB_PATH}' not found. Run setup_db.py first.")
        return

    try:
        conn = get_connection()
        rows = fetch_results(conn)
        conn.close()
    except sqlite3.Error as e:
        print(f"[ERROR] Database query failed: {e}")
        raise

    try:
        write_csv(rows)
    except OSError as e:
        print(f"[ERROR] Failed to write CSV: {e}")
        raise

    # Preview
    print("\nPreview:")
    print("Customer;Age;Item;Quantity")
    for r in rows:
        print(f"{r['Customer']};{r['Age']};{r['Item']};{r['Quantity']}")


if __name__ == "__main__":
    main()
