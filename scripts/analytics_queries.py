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

print(f"{'School DBN':<12} {'Absence Rate %':<18} {'Avg Enrolled'}")
print("-" * 42)
for row in rows:
    print(f"{row[0]:<12} {row[1]:<18} {row[2]}")

query2 = """
SELECT
    CASE CAST(strftime('%w', Date) AS INTEGER)
        WHEN 1 THEN 'Monday'
        WHEN 2 THEN 'Tuesday'
        WHEN 3 THEN 'Wednesday'
        WHEN 4 THEN 'Thursday'
        WHEN 5 THEN 'Friday'
    END AS day_of_week,
    ROUND(AVG(Absent * 100.0 / Enrolled), 2) AS absence_rate_pct
FROM attendance
GROUP BY day_of_week
ORDER BY absence_rate_pct DESC
"""

rows2 = conn.execute(query2).fetchall()
conn.close()

print(f"\n{'Day':<12} {'Absence Rate %'}")
print("-" * 26)
for row in rows2:
    print(f"{row[0]:<12} {row[1]}")
