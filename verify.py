"""
verify.py
---------
Runs setup_db, both solutions, then confirms their CSV outputs are identical.
Use this as a quick sanity-check before submitting.
"""

import subprocess
import sys
import csv
from pathlib import Path


def run_script(script: str) -> None:
    result = subprocess.run([sys.executable, script], capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(f"[ERROR] {script} failed:\n{result.stderr}")
        sys.exit(1)


def read_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def main() -> None:
    print("=" * 50)
    print("Step 1: Set up database")
    print("=" * 50)
    run_script("setup_db.py")

    print("=" * 50)
    print("Step 2: Run SQL solution")
    print("=" * 50)
    run_script("solution_sql.py")

    print("=" * 50)
    print("Step 3: Run Pandas solution")
    print("=" * 50)
    run_script("solution_pandas.py")

    print("=" * 50)
    print("Step 4: Compare outputs")
    print("=" * 50)

    sql_rows    = read_csv("output_sql.csv")
    pandas_rows = read_csv("output_pandas.csv")

    if sql_rows == pandas_rows:
        print(f"✅  Both outputs match ({len(sql_rows)} rows).")
    else:
        print("❌  Outputs differ!")
        print("\nSQL output:")
        for r in sql_rows:
            print(r)
        print("\nPandas output:")
        for r in pandas_rows:
            print(r)
        sys.exit(1)


if __name__ == "__main__":
    main()
