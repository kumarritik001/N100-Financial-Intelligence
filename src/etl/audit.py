# src/etl/audit.py

import pandas as pd

audit_data = [
    ["companies", 92],
    ["profitandloss", 0],
    ["balancesheet", 0],
    ["cashflow", 0],
    ["analysis", 0],
    ["documents", 0],
    ["prosandcons", 0]
]

audit_df = pd.DataFrame(
    audit_data,
    columns=["table_name", "rows_loaded"]
)

audit_df.to_csv(
    "logs/load_audit.csv",
    index=False
)

print("Audit Report Created")