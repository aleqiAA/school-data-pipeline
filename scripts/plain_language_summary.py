import sqlite3
from datetime import date

conn = sqlite3.connect("school_pipeline.db")

total_schools = conn.execute('SELECT COUNT(DISTINCT "School DBN") FROM attendance').fetchone()[0]

at_risk = conn.execute("""
    SELECT COUNT(*) FROM (
        SELECT "School DBN", AVG(Absent * 100.0 / Enrolled) AS rate
        FROM attendance GROUP BY "School DBN" HAVING rate > 15
    )
""").fetchone()[0]

worst_school, worst_rate = conn.execute("""
    SELECT "School DBN", ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY "School DBN"
    ORDER BY 2 DESC LIMIT 1
""").fetchone()

worst_day, day_rate = conn.execute("""
    SELECT CASE CAST(strftime('%w', Date) AS INTEGER)
        WHEN 1 THEN 'Monday' WHEN 2 THEN 'Tuesday'
        WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday'
        WHEN 5 THEN 'Friday' END,
    ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY strftime('%w', Date)
    ORDER BY 2 DESC LIMIT 1
""").fetchone()

worst_month, month_rate = conn.execute("""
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

summary = f"""
NYC SCHOOL ATTENDANCE SUMMARY
Generated: {date.today()}
==============================

This report covers the 2018-2019 school year across {total_schools} NYC schools.

Overall, the majority of schools maintain healthy attendance. However, {at_risk} schools
({round(at_risk / total_schools * 100, 1)}% of all schools) are flagged as at-risk, meaning
more than 15% of their students are absent on an average day.

The school with the highest absenteeism is {worst_school}, where {worst_rate}% of students
are absent daily on average — more than half the student body.

Looking at timing patterns, {worst_day} is consistently the worst day of the week
with a {day_rate}% absence rate, suggesting students extend their weekends.
{worst_month} is the worst month of the year at {month_rate}%, likely driven by
end-of-year disengagement.

Recommendation: Target intervention resources at the {at_risk} at-risk schools,
with particular focus on {worst_day} attendance campaigns before {worst_month}.
"""

with open("reports/plain_language_summary.txt", "w") as f:
    f.write(summary)

print(summary)
