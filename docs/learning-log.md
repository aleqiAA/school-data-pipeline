# Learning Log

## Phase 0 — Setup
Confirmed environment: Windows 11, Git 2.53, Python 3.11.9, pip 26.3, VS Code 1.148.
Initialized local Git repo and connected it to GitHub at https://github.com/aleqiAA/school-data-pipeline.
Downloaded real NYC school attendance data (2018-2019) from Kaggle — 277,000 rows, 6 columns.
Raw file saved to `data/raw/attendance.csv` and will never be edited directly.
Learned that absence rate = absent ÷ enrolled × 100.

## Phase 1 — ETL
Cleaned raw attendance data by converting date format from YYYYMMDD to YYYY-MM-DD using pandas.
Loaded 277,153 rows into a SQLite database (`school_pipeline.db`) using a 7-line Python script.
Learned that ETL = Extract → Transform → Load, and that raw data is never edited directly.
Verified the database covers the full 2018-2019 school year (Sep 2018 → Jun 2019).

## Phase 2 — SQL Analytics
Wrote SQL queries to find top 10 schools by absence rate — school 79Q344 had 62.27%, more than half the student body absent daily.
Discovered Friday is the worst day (11.17%) and June is the worst month (15.11%) — both surprised me.
Learned that GROUP BY in SQL works like a pivot table in Excel.
Built a modern dark-theme dashboard with 3 charts saved to reports/attendance_dashboard.png.

## Phase 3 — Automation
Created a GitHub Actions workflow that runs the full pipeline every Monday at 7am automatically.
Added data quality checks — discovered the Released column was missing from the Absent + Present = Enrolled formula.
Built an automated weekly report saved to reports/weekly_report.txt.
Learned that cron syntax controls scheduling and workflow_dispatch adds a manual trigger button.

## Phase 4 — Networks and ML
Built a network graph connecting 50 schools with similar absence rates using networkx.
Trained a Decision Tree model that flagged 203 out of 1,583 schools as at-risk (above 15% absence).
Generated a plain-language narrative summary that turns database numbers into human-readable insights.
Learned that the simplest ML model (one threshold) is often the most useful and explainable.
