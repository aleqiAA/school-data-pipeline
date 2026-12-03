# School Data Pipeline

A data pipeline project built for learning ETL, SQL, automation, and machine learning.

## 🚀 Live Dashboard
**[https://school-data-pipeline-rod6x6gzeskt2bsivjpyko.streamlit.app/](https://school-data-pipeline-rod6x6gzeskt2bsivjpyko.streamlit.app/)**

Interactive dashboard with borough filters, at-risk school detection, and demographic insights.

## Data Sources
- **Real data**: NYC school daily attendance 2018-2019 (Kaggle / NYC Open Data)
- **Real data**: NYC school demographics 2018-2019 (NYC Open Data)

> All student-level records are synthetic. No real student data is stored or processed.

## Project Phases
- ✅ Phase 1: Data ingestion and cleaning (ETL) — 277,153 rows
- ✅ Phase 2: SQL analytics — absence by day, month, school
- ✅ Phase 3: Scheduled automation — GitHub Actions every Monday 7am
- ✅ Phase 4: Network graphs and machine learning — Decision Tree, 203 at-risk schools flagged
- ✅ Phase 5: Demographics join — poverty correlation analysis (1,841 schools)
- ✅ Phase 6: Interactive Streamlit dashboard — deployed live

## Key Findings
- Worst school: East River Academy (79Q344) at 62.27% absence rate
- Friday is the worst day (11.17%), June is the worst month (15.11%)
- High-poverty schools (>75%) have 62% higher absence than lower-poverty schools
- 203 schools flagged as at-risk (>15% absence rate)

## Folder Structure
```
data/raw/        ← original files, never edited
data/cleaned/    ← cleaned versions
scripts/         ← Python scripts
docs/            ← schema, learning log
reports/         ← output reports
```

## Setup
```
pip install -r requirements.txt
```
