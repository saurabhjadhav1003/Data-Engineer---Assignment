"""
setup_db.py
-----------
Creates and seeds the SQLite3 database for Company XYZ promo sales.

Schema (based on ER diagram):
    Customer (CustomerID PK, Age)
    Sales    (SalesID PK, CustomerID FK)
    Orders   (OrderID PK, SalesID FK, ItemID FK, Quantity NULLABLE)
    Items    (ItemID PK, ItemName)
"""

import sqlite3
import os

DB_PATH = "sales.db"


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    """Return a sqlite3 connection with row_factory set."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    """Create all four tables if they do not already exist."""
    ddl = """
    CREATE TABLE IF NOT EXISTS Customer (
        CustomerID INTEGER PRIMARY KEY,
        Age        INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Items (
        ItemID   INTEGER PRIMARY KEY,
        ItemName TEXT    NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Sales (
        SalesID    INTEGER PRIMARY KEY,
        CustomerID INTEGER NOT NULL,
        FOREIGN KEY (CustomerID) REFERENCES Customer(CustomerID)
    );

    CREATE TABLE IF NOT EXISTS Orders (
        OrderID  INTEGER PRIMARY KEY,
        SalesID  INTEGER NOT NULL,
        ItemID   INTEGER NOT NULL,
        Quantity INTEGER,          -- NULL means item was not purchased
        FOREIGN KEY (SalesID) REFERENCES Sales(SalesID),
        FOREIGN KEY (ItemID)  REFERENCES Items(ItemID)
    );
    """
    conn.executescript(ddl)
    conn.commit()


def seed_data(conn: sqlite3.Connection) -> None:
    """Populate tables with sample data that matches the assignment test case."""
    # Wipe existing data so the script is idempotent
    conn.executescript("""
        DELETE FROM Orders;
        DELETE FROM Sales;
        DELETE FROM Items;
        DELETE FROM Customer;
    """)

    # -- Customers ----------------------------------------------------------
    # Customer 1 (age 21) – buys only Item X, multiple transactions → total 10
    # Customer 2 (age 23) – buys x, y, z once each → total 1 each
    # Customer 3 (age 35) – buys only Item Z, two occasions  → total 2
    # Customer 4 (age 40) – outside 18-35 range, should be excluded
    customers = [
        (1, 21),
        (2, 23),
        (3, 35),
        (4, 40),
    ]
    conn.executemany("INSERT INTO Customer VALUES (?, ?)", customers)

    # -- Items --------------------------------------------------------------
    items = [
        (1, "x"),
        (2, "y"),
        (3, "z"),
    ]
    conn.executemany("INSERT INTO Items VALUES (?, ?)", items)

    # -- Sales & Orders -----------------------------------------------------
    # Each sale records ALL items; unpurchased items have Quantity = NULL
    sales_and_orders = [
        # SalesID, CustomerID,  [(ItemID, Quantity), ...]
        (1,  1, [(1, 6),    (2, None), (3, None)]),   # C1 sale 1: buys x=6
        (2,  1, [(1, 4),    (2, None), (3, None)]),   # C1 sale 2: buys x=4
        (3,  2, [(1, 1),    (2, 1),    (3, 1)]),      # C2 sale 1: buys all
        (4,  3, [(1, None), (2, None), (3, 1)]),      # C3 sale 1: buys z=1
        (5,  3, [(1, None), (2, None), (3, 1)]),      # C3 sale 2: buys z=1
        (6,  4, [(1, 5),    (2, 3),    (3, 2)]),      # C4 (age 40) excluded
    ]

    order_id = 1
    for sale_id, cust_id, order_items in sales_and_orders:
        conn.execute("INSERT INTO Sales VALUES (?, ?)", (sale_id, cust_id))
        for item_id, qty in order_items:
            conn.execute(
                "INSERT INTO Orders VALUES (?, ?, ?, ?)",
                (order_id, sale_id, item_id, qty),
            )
            order_id += 1

    conn.commit()
    print(f"Database '{DB_PATH}' created and seeded successfully.")


def main() -> None:
    try:
        conn = get_connection()
        create_tables(conn)
        seed_data(conn)
        conn.close()
    except sqlite3.Error as e:
        print(f"[ERROR] Database setup failed: {e}")
        raise


if __name__ == "__main__":
    main()
