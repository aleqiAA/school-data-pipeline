import sqlite3
from datetime import date

conn = sqlite3.connect("school_pipeline.db")

top_schools = conn.execute("""
    SELECT "School DBN", ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY "School DBN"
    ORDER BY 2 DESC LIMIT 5
""").fetchall()

worst_day = conn.execute("""
    SELECT CASE CAST(strftime('%w', Date) AS INTEGER)
        WHEN 1 THEN 'Monday' WHEN 2 THEN 'Tuesday'
        WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday'
        WHEN 5 THEN 'Friday' END,
    ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY strftime('%w', Date)
    ORDER BY 2 DESC LIMIT 1
""").fetchone()

worst_month = conn.execute("""
    SELECT CASE CAST(strftime('%m', Date) AS INTEGER)
        WHEN 9 THEN 'September' WHEN 10 THEN 'October' WHEN 11 THEN 'November'
        WHEN 12 THEN 'December' WHEN 1 THEN 'January' WHEN 2 THEN 'February'
        WHEN 3 THEN 'March' WHEN 4 THEN 'April' WHEN 5 THEN 'May' WHEN 6 THEN 'June'
    END,
    ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY strftime('%m', Date)
    ORDER BY 2 DESC LIMIT 1
""").fetchone()

conn.close()

report = f"""
NYC SCHOOL ATTENDANCE WEEKLY REPORT
Generated: {date.today()}
=====================================

TOP 5 SCHOOLS WITH HIGHEST ABSENCE RATES
-----------------------------------------
"""
for school, rate in top_schools:
    report += f"  {school:<12} {rate}%\n"

report += f"""
KEY FINDINGS
------------
  Worst day of week : {worst_day[0]} ({worst_day[1]}%)
  Worst month       : {worst_month[0]} ({worst_month[1]}%)

Source: NYC Open Data 2018-2019 School Year
"""

with open("reports/weekly_report.txt", "w") as f:
    f.write(report)

print(report)
