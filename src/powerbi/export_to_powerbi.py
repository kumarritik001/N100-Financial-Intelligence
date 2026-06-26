import sqlite3
import pandas as pd
from pathlib import Path

# =====================================
# DATABASE PATH
# =====================================

DB_PATH = "database/nifty100.db"

# =====================================
# OUTPUT FOLDER
# =====================================

EXPORT_DIR = Path("powerbi/exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# =====================================
# TABLES TO EXPORT
# =====================================

TABLES = [
    "companies",
    "financial_ratios",
    "health_scores",
    "company_rankings",
    "alerts",
    "red_flags",
    "sector_metrics",
    "radar_metrics",
    "sectors"
]

# =====================================
# CONNECT DATABASE
# =====================================

conn = sqlite3.connect(DB_PATH)

# =====================================
# EXPORT LOOP
# =====================================

for table in TABLES:

    try:

        df = pd.read_sql(
            f"SELECT * FROM {table}",
            conn
        )

        output_file = EXPORT_DIR / f"{table}.csv"

        df.to_csv(
            output_file,
            index=False
        )

        print(
            f"✓ Exported {table} "
            f"({len(df)} rows)"
        )

    except Exception as e:

        print(
            f"✗ Failed {table}: {e}"
        )

# =====================================
# CLOSE
# =====================================

conn.close()

print("\nPower BI export completed.")
print(f"Files saved to: {EXPORT_DIR}")