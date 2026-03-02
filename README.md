# Company XYZ Promo Sales Analysis

A Python project that analyses Company XYZ's promo sale data to support age-targeted
marketing by summarising total item quantities purchased by customers aged **18–35**.

Two independent solutions are provided:

| File | Approach |
|---|---|
| `solution_sql.py` | Pure SQL (`GROUP BY`, `SUM`, `HAVING`) |
| `solution_pandas.py` | Pandas joins + `groupby` aggregation |

Both produce **identical** semicolon-delimited CSV output.

---

## Schema (ER diagram)

```
Customer (CustomerID PK, Age)
    │
    └─▶ Sales (SalesID PK, CustomerID FK)
              │
              └─▶ Orders (OrderID PK, SalesID FK, ItemID FK, Quantity NULLABLE)
                                                        │
                                             Items (ItemID PK, ItemName)
```

**Business rules:**
- A sales receipt can have multiple items (one `Orders` row per item per sale).
- Every item is recorded for every receipt; items not purchased have `Quantity = NULL`.
- Each customer can have multiple sales transactions.

---

## Requirements

- Python 3.10+
- `pandas` (see `requirements.txt`)

---

## Setup

```bash
# 1. Clone the repo
git clone <repo-url>
cd xyz_sales_project

# 2. Create and activate a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create and seed the database
python setup_db.py
```

---

## Running the solutions

### Solution 1 – Pure SQL

```bash
python solution_sql.py
```

Output: `output_sql.csv`

### Solution 2 – Pandas

```bash
python solution_pandas.py
```

Output: `output_pandas.csv`

### Verify both outputs match

```bash
python verify.py
```

This runs all three scripts in sequence and confirms the two CSVs are identical.

---

## Expected output format

```
Customer;Age;Item;Quantity
1;21;x;10
2;23;x;1
2;23;y;1
2;23;z;1
3;35;z;2
```

*(Actual values depend on the seeded data.)*

---

## Assumptions

1. **NULL means not purchased** – `NULL` quantity rows are excluded entirely before
   aggregation; they do not contribute a 0 to the sum.
2. **Age range is inclusive** – customers aged exactly 18 or exactly 35 are included
   (`BETWEEN 18 AND 35`).
3. **No decimal quantities** – all totals are cast to `INTEGER` / `int`.
4. **Item names are stored in the `Items` table** – the output `Item` column uses the
   `ItemName` value from that table (e.g. `x`, `y`, `z`).
5. **The database is recreated by `setup_db.py`** – running it multiple times is safe
   (idempotent); existing data is wiped and re-seeded.
6. **SQLite3 is used** – no external database server is required; `sqlite3` is part of
   Python's standard library.

---

## Project structure

```
xyz_sales_project/
├── setup_db.py          # Creates + seeds the SQLite database
├── solution_sql.py      # Solution 1: pure SQL
├── solution_pandas.py   # Solution 2: Pandas
├── verify.py            # Runs both solutions and diffs the CSVs
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Suggested commit history

```
feat: add schema DDL and seed data in setup_db.py
feat: implement pure SQL solution (solution_sql.py)
feat: implement Pandas solution (solution_pandas.py)
test: add verify.py to diff both CSV outputs
docs: add README, requirements.txt, .gitignore
```
