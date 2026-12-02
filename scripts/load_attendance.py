import pandas as pd
import sqlite3

df = pd.read_csv("data/cleaned/attendance.csv")

conn = sqlite3.connect("school_pipeline.db")
df.to_sql("attendance", conn, if_exists="replace", index=False)
conn.close()

print(f"Loaded {len(df)} rows into table 'attendance' in school_pipeline.db")
