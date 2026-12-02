import sqlite3
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text

conn = sqlite3.connect("school_pipeline.db")
df = conn.execute("""
    SELECT
        "School DBN",
        ROUND(AVG(Absent * 100.0 / Enrolled), 2) AS absence_rate,
        ROUND(AVG(Enrolled), 0) AS avg_enrolled,
        ROUND(AVG(Released * 100.0 / Enrolled), 2) AS release_rate
    FROM attendance
    GROUP BY "School DBN"
""").fetchall()
conn.close()

df = pd.DataFrame(df, columns=["school", "absence_rate", "avg_enrolled", "release_rate"])
df["at_risk"] = (df["absence_rate"] > 15).astype(int)

print(f"Total schools  : {len(df)}")
print(f"At-risk schools: {df['at_risk'].sum()}")

features = ["absence_rate", "avg_enrolled", "release_rate"]
model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(df[features], df["at_risk"])

print("\nDecision Tree Rules:")
print(export_text(model, feature_names=features))

at_risk_schools = df[df["at_risk"] == 1].sort_values("absence_rate", ascending=False)
print("At-Risk Schools:")
print(at_risk_schools[["school", "absence_rate"]].to_string(index=False))
