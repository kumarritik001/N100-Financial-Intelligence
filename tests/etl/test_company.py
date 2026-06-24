import sqlite3
import pandas as pd

conn = sqlite3.connect("database/nifty100.db")

df = pd.read_sql(
    "SELECT * FROM sectors LIMIT 5",
    conn
)

print(df.head())
print(df.columns)

conn.close()