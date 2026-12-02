import sqlite3

conn = sqlite3.connect("school_pipeline.db")

query = """
SELECT
    "School DBN",
    ROUND(AVG(Absent * 100.0 / Enrolled), 2) AS absence_rate_pct,
    ROUND(AVG(Enrolled), 0) AS avg_enrolled
FROM attendance
GROUP BY "School DBN"
ORDER BY absence_rate_pct DESC
LIMIT 10
"""

rows = conn.execute(query).fetchall()
conn.close()

print(f"{'School DBN':<12} {'Absence Rate %':<18} {'Avg Enrolled'}")
print("-" * 42)
for row in rows:
    print(f"{row[0]:<12} {row[1]:<18} {row[2]}")
