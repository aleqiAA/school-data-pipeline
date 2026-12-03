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

## Phase 5 — Demographics Join
Downloaded NYC School Demographics 2018-2019 dataset (1,841 schools, 39 columns) from NYC Open Data.
Cleaned the data by filtering to 2018-19 school year, keeping 7 key columns, and stripping % signs from numeric fields.
Joined the demographics table to attendance on School DBN — the unique school identifier.
Discovered that high-poverty schools (>75% poverty rate) have 11.37% absence vs 7.0% for lower-poverty schools — a 62% difference.
Learned that joining two datasets on a shared key is one of the most powerful moves in data analysis.
Built a scatter plot showing poverty rate vs absence rate with a trend line saved to reports/poverty_vs_absence.png.

## Phase 6 — Interactive Streamlit Dashboard
Built a fully interactive web dashboard using Streamlit and deployed it live on Streamlit Cloud.
Added a borough filter by extracting the 3rd character of the School DBN code (M=Manhattan, X=Bronx, K=Brooklyn, Q=Queens, R=Staten Island).
Built 9 insight sections: top schools, day/month patterns, poverty correlation, borough comparison, vulnerability index, early release anomaly, school size vs absence, ELL burden, and disability rate.
The vulnerability index combines poverty + disabilities + ELL into a single score — revealing schools under triple burden that no single metric would catch.
Learned that early release rate is a hidden attendance problem — some schools dismiss students early at rates that rival their absence rates.
Deployed to Streamlit Cloud for free with a permanent public URL: https://school-data-pipeline-rod6x6gzeskt2bsivjpyko.streamlit.app/
Learned that a requirements.txt file is essential for cloud deployment — without it the app crashes on missing packages.
