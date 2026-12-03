# School Data Pipeline

A data pipeline project built for learning ETL, SQL, automation, and machine learning.

## 🚀 Live Dashboard
**[https://school-data-pipeline-djlwmcnt3rkgpvt2twdkr7.streamlit.app/](https://school-data-pipeline-djlwmcnt3rkgpvt2twdkr7.streamlit.app/)**

Interactive dashboard with borough filters, at-risk school detection, and demographic insights.

## Data Sources
- **Real data**: NYC school daily attendance 2018-2019 (Kaggle / NYC Open Data)
- **Real data**: NYC school demographics 2018-2019 (NYC Open Data)

> All student-level records are synthetic. No real student data is stored or processed.

## Project Phases
- ✅ Phase 1: Data ingestion and cleaning (ETL) — 277,153 rows
- ✅ Phase 2: SQL analytics — absence by day, month, school
- ✅ Phase 3: Scheduled automation — GitHub Actions every Monday 7am
- ✅ Phase 4: Network graphs and machine learning — Decision Tree, 179 at-risk schools flagged (excl. special-purpose districts)
- ✅ Phase 5: Demographics join — poverty correlation analysis (1,579 matched schools)
- ✅ Phase 6: Interactive Streamlit dashboard — deployed live
- ✅ Phase 7: Predictive modelling — Linear Regression baseline vs Random Forest Regressor, feature importance, actual vs predicted chart

## Key Findings
- Worst comparable school: City As School (02M560) at 56.13% absence rate (alternative program serving at-risk youth)
- Friday is the worst day (11.17%), June is the worst month (15.11%)
- High-poverty schools (>75%) have 61% higher absence than lower-poverty schools (Pearson r=0.305)
- 179 schools flagged as at-risk (>15% absence rate), excluding District 75/79 special-purpose schools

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
