import pandas as pd

df = pd.read_csv("data/raw/attendance.csv")

print("Missing values:\n", df.isnull().sum())

df["Date"] = pd.to_datetime(df["Date"], format="%Y%m%d")

df.to_csv("data/cleaned/attendance.csv", index=False)

print(f"Done. {len(df)} rows saved to data/cleaned/attendance.csv")
print(df.head(3))
