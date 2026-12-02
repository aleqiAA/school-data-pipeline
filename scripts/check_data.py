import pandas as pd

df = pd.read_csv("data/cleaned/attendance.csv")

issues = []

bad_math = df[df["Absent"] + df["Present"] + df["Released"] != df["Enrolled"]]
if len(bad_math) > 0:
    issues.append(f"FAIL: {len(bad_math)} rows where Absent + Present != Enrolled")

negatives = df[(df["Enrolled"] < 0) | (df["Absent"] < 0) | (df["Present"] < 0)]
if len(negatives) > 0:
    issues.append(f"FAIL: {len(negatives)} rows with negative numbers")

df["Date"] = pd.to_datetime(df["Date"])
bad_dates = df[(df["Date"] < "2018-09-01") | (df["Date"] > "2019-06-30")]
if len(bad_dates) > 0:
    issues.append(f"FAIL: {len(bad_dates)} rows with dates outside school year")

if issues:
    for issue in issues:
        print(issue)
    raise SystemExit("Data quality check failed.")

print(f"All checks passed. {len(df)} rows look clean.")
