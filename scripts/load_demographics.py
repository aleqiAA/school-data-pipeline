import pandas as pd
import sqlite3

df = pd.read_csv("data/raw/2018-2019_School_Demographic_Snapshot_20261202.csv")

df = df[df["Year"] == "2018-19"]

df = df[["DBN", "School Name", "Total Enrollment", "% Poverty",
         "% Students with Disabilities", "% English Language Learners",
         "Economic Need Index"]]

df.columns = ["school_dbn", "school_name", "total_enrollment",
              "pct_poverty", "pct_disabilities", "pct_ell", "economic_need_index"]

for col in ["pct_poverty", "pct_disabilities", "pct_ell", "economic_need_index"]:
    df[col] = df[col].astype(str).str.replace("%", "").str.strip()
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("Missing values:\n", df.isnull().sum())
print(f"\n{len(df)} schools loaded")
print(df.head(3))

df.to_csv("data/cleaned/demographics.csv", index=False)

conn = sqlite3.connect("school_pipeline.db")
df.to_sql("demographics", conn, if_exists="replace", index=False)
conn.close()

print("\nSaved to data/cleaned/demographics.csv and school_pipeline.db")
