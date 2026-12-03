import streamlit as st
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Must be set before importing pyplot for headless environments
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import LabelEncoder

st.set_page_config(page_title="NYC School Attendance", layout="wide", page_icon="🏫")

st.title("🏫 NYC School Attendance Dashboard")
st.caption("2018-2019 School Year · Source: NYC Open Data via Kaggle")

@st.cache_data
def load_data():
    conn = sqlite3.connect("school_pipeline.db")

    schools = pd.read_sql("""
        SELECT a."School DBN" as school_dbn, d.school_name,
               CASE substr(d.school_dbn,3,1)
                   WHEN 'M' THEN 'Manhattan' WHEN 'X' THEN 'Bronx'
                   WHEN 'K' THEN 'Brooklyn' WHEN 'Q' THEN 'Queens'
                   WHEN 'R' THEN 'Staten Island' END AS borough,
               ROUND(AVG(a.Absent * 100.0 / a.Enrolled), 2) AS absence_rate,
               ROUND(AVG(a.Released * 100.0 / a.Enrolled), 2) AS release_rate,
               d.pct_poverty, d.pct_disabilities, d.pct_ell,
               d.economic_need_index, d.total_enrollment
        FROM attendance a
        JOIN demographics d ON a."School DBN" = d.school_dbn
        GROUP BY a."School DBN"
    """, conn)

    days = pd.read_sql("""
        SELECT CASE CAST(strftime('%w', Date) AS INTEGER)
            WHEN 1 THEN 'Monday' WHEN 2 THEN 'Tuesday'
            WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday'
            WHEN 5 THEN 'Friday' END AS day,
            ROUND(AVG(Absent * 100.0 / Enrolled), 2) AS absence_rate
        FROM attendance GROUP BY strftime('%w', Date)
        ORDER BY strftime('%w', Date)
    """, conn)

    months = pd.read_sql("""
        SELECT CASE CAST(strftime('%m', Date) AS INTEGER)
            WHEN 9 THEN 'Sep' WHEN 10 THEN 'Oct' WHEN 11 THEN 'Nov'
            WHEN 12 THEN 'Dec' WHEN 1 THEN 'Jan' WHEN 2 THEN 'Feb'
            WHEN 3 THEN 'Mar' WHEN 4 THEN 'Apr' WHEN 5 THEN 'May'
            WHEN 6 THEN 'Jun' END AS month,
            ROUND(AVG(Absent * 100.0 / Enrolled), 2) AS absence_rate,
            strftime('%m', Date) AS month_num
        FROM attendance GROUP BY strftime('%m', Date)
        ORDER BY month_num
    """, conn)

    conn.close()
    return schools, days, months

schools, days, months = load_data()

st.sidebar.header("Filters")
all_boroughs = ["Manhattan", "Bronx", "Brooklyn", "Queens", "Staten Island"]
selected_boroughs = st.sidebar.multiselect("Borough", all_boroughs, default=all_boroughs)
threshold = st.sidebar.slider("At-risk threshold (%)", 5, 50, 15)
top_n = st.sidebar.slider("Top N schools to show", 5, 30, 10)
exclude_special = st.sidebar.checkbox("Exclude special-purpose districts (75, 79)", value=True)
st.sidebar.caption("District 75 = special ed, District 79 = re-engagement. Excluding gives a fairer comparison of regular schools.")

schools = schools[schools["borough"].isin(selected_boroughs)]
if exclude_special:
    schools = schools[~schools["school_dbn"].str[:2].isin(["75", "79"])]
schools["total_enrollment"] = pd.to_numeric(schools["total_enrollment"], errors="coerce")
at_risk = schools[schools["absence_rate"] > threshold]
st.sidebar.metric("At-risk schools", len(at_risk))
st.sidebar.metric("Total schools", len(schools))

if schools.empty:
    st.warning("No schools match the selected filters.")
    st.stop()

def r_val(df, x, y):
    d = df.dropna(subset=[x, y])
    return np.corrcoef(d[x], d[y])[0, 1]

col1, col2, col3 = st.columns(3)
col1.metric("Worst School", schools.nlargest(1, "absence_rate")["school_name"].values[0],
            f"{schools['absence_rate'].max()}% absence")
col2.metric("Worst Day", days.nlargest(1, "absence_rate")["day"].values[0],
            f"{days['absence_rate'].max()}%")
col3.metric("Worst Month", "June", "15.11%")

st.subheader(f"Top {top_n} Schools by Absence Rate")
top_schools = schools.nlargest(top_n, "absence_rate")
fig, ax = plt.subplots(figsize=(10, 4), facecolor="#0f1117")
ax.set_facecolor("#1c1f2e")
ax.barh(top_schools["school_name"], top_schools["absence_rate"], color="#ff4d6d")
ax.invert_yaxis()
ax.tick_params(colors="white")
ax.spines[:].set_visible(False)
st.pyplot(fig)

col4, col5 = st.columns(2)

with col4:
    st.subheader("Absence by Day of Week")
    fig2, ax2 = plt.subplots(figsize=(5, 3), facecolor="#0f1117")
    ax2.set_facecolor("#1c1f2e")
    ax2.bar(days["day"], days["absence_rate"], color="#4cc9f0")
    ax2.tick_params(colors="white")
    ax2.spines[:].set_visible(False)
    st.pyplot(fig2)

with col5:
    st.subheader("Absence by Month")
    month_order = ["Sep","Oct","Nov","Dec","Jan","Feb","Mar","Apr","May","Jun"]
    months = months.set_index("month").reindex(month_order).reset_index()
    fig3, ax3 = plt.subplots(figsize=(5, 3), facecolor="#0f1117")
    ax3.set_facecolor("#1c1f2e")
    ax3.bar(months["month"], months["absence_rate"], color="#06d6a0")
    ax3.tick_params(colors="white")
    ax3.spines[:].set_visible(False)
    st.pyplot(fig3)

# --- Poverty vs Absence ---
r_poverty = r_val(schools, "pct_poverty", "absence_rate")
st.subheader("Poverty vs Absence Rate")
st.caption(f"Pearson r = {r_poverty:.3f} — moderate positive correlation. Outliers at very high absence rates are alternative/re-engagement programs.")
fig4, ax4 = plt.subplots(figsize=(10, 4), facecolor="#0f1117")
ax4.set_facecolor("#1c1f2e")
clean = schools.dropna(subset=["pct_poverty", "absence_rate"])
ax4.scatter(clean["pct_poverty"], clean["absence_rate"], color="#ff4d6d", alpha=0.5, s=15)
m, b = np.polyfit(clean["pct_poverty"], clean["absence_rate"], 1)
x = np.linspace(clean["pct_poverty"].min(), clean["pct_poverty"].max(), 100)
ax4.plot(x, m * x + b, color="white", linewidth=1.5)
ax4.tick_params(colors="white")
ax4.spines[:].set_visible(False)
ax4.set_xlabel("Poverty Rate %", color="white")
ax4.set_ylabel("Absence Rate %", color="white")
st.pyplot(fig4)

# --- Borough Comparison ---
st.subheader("Absence Rate by Borough")
st.caption("Which borough struggles most? Aggregated average across all schools per borough.")
borough_avg = schools.groupby("borough")["absence_rate"].mean().sort_values(ascending=False).reset_index()
fig5, ax5 = plt.subplots(figsize=(8, 3), facecolor="#0f1117")
ax5.set_facecolor("#1c1f2e")
bars = ax5.bar(borough_avg["borough"], borough_avg["absence_rate"], color="#f77f00")
ax5.bar_label(bars, fmt="%.1f%%", color="white", padding=3)
ax5.tick_params(colors="white")
ax5.spines[:].set_visible(False)
ax5.set_ylabel("Avg Absence Rate %", color="white")
st.pyplot(fig5)

# --- Vulnerability Index ---
r_vuln = r_val(schools, "vulnerability", "absence_rate") if "vulnerability" in schools.columns else None
schools["vulnerability"] = (schools["pct_poverty"] + schools["pct_disabilities"] + schools["pct_ell"]) / 3
r_vuln = r_val(schools, "vulnerability", "absence_rate")
st.subheader("School Vulnerability Index")
st.caption(f"Pearson r = {r_vuln:.3f} — combined poverty + disabilities + ELL score vs absence. The triple burden invisible in any single metric.")
fig6, ax6 = plt.subplots(figsize=(10, 4), facecolor="#0f1117")
ax6.set_facecolor("#1c1f2e")
sc = ax6.scatter(schools["vulnerability"], schools["absence_rate"],
                 c=schools["absence_rate"], cmap="RdYlGn_r", alpha=0.6, s=20)
plt.colorbar(sc, ax=ax6).ax.yaxis.set_tick_params(color="white")
m6, b6 = np.polyfit(schools["vulnerability"], schools["absence_rate"], 1)
x6 = np.linspace(schools["vulnerability"].min(), schools["vulnerability"].max(), 100)
ax6.plot(x6, m6 * x6 + b6, color="white", linewidth=1.5)
ax6.tick_params(colors="white")
ax6.spines[:].set_visible(False)
ax6.set_xlabel("Vulnerability Index (avg of poverty, disabilities, ELL %)", color="white")
ax6.set_ylabel("Absence Rate %", color="white")
st.pyplot(fig6)

# --- Release Rate Anomaly ---
st.subheader("Early Release Rate Anomaly")
st.caption("Schools releasing students early at unusually high rates — a hidden attendance problem often overlooked.")
top_release = schools.nlargest(15, "release_rate")
fig7, ax7 = plt.subplots(figsize=(10, 4), facecolor="#0f1117")
ax7.set_facecolor("#1c1f2e")
ax7.barh(top_release["school_name"], top_release["release_rate"], color="#f4a261")
ax7.invert_yaxis()
ax7.tick_params(colors="white")
ax7.spines[:].set_visible(False)
ax7.set_xlabel("Avg Daily Release Rate %", color="white")
st.pyplot(fig7)

# --- School Size vs Absence / ELL vs Absence ---
col6, col7 = st.columns(2)

with col6:
    r_size = r_val(schools, "total_enrollment", "absence_rate")
    st.subheader("School Size vs Absence")
    st.caption(f"Pearson r = {r_size:.3f} — do larger schools have worse attendance? Resource dilution effect.")
    fig8, ax8 = plt.subplots(figsize=(5, 4), facecolor="#0f1117")
    ax8.set_facecolor("#1c1f2e")
    s8 = schools.dropna(subset=["total_enrollment", "absence_rate"])
    ax8.scatter(s8["total_enrollment"], s8["absence_rate"], color="#4cc9f0", alpha=0.4, s=15)
    m8, b8 = np.polyfit(s8["total_enrollment"], s8["absence_rate"], 1)
    x8 = np.linspace(s8["total_enrollment"].min(), s8["total_enrollment"].max(), 100)
    ax8.plot(x8, m8 * x8 + b8, color="white", linewidth=1.5)
    ax8.tick_params(colors="white")
    ax8.spines[:].set_visible(False)
    ax8.set_xlabel("Total Enrollment", color="white")
    ax8.set_ylabel("Absence Rate %", color="white")
    st.pyplot(fig8)

with col7:
    r_ell = r_val(schools, "pct_ell", "absence_rate")
    st.subheader("ELL Burden vs Absence")
    st.caption(f"Pearson r = {r_ell:.3f} — English Language Learner % vs absence. Language barriers may drive disengagement.")
    fig9, ax9 = plt.subplots(figsize=(5, 4), facecolor="#0f1117")
    ax9.set_facecolor("#1c1f2e")
    ax9.scatter(schools["pct_ell"], schools["absence_rate"], color="#06d6a0", alpha=0.4, s=15)
    m9, b9 = np.polyfit(schools["pct_ell"], schools["absence_rate"], 1)
    x9 = np.linspace(schools["pct_ell"].min(), schools["pct_ell"].max(), 100)
    ax9.plot(x9, m9 * x9 + b9, color="white", linewidth=1.5)
    ax9.tick_params(colors="white")
    ax9.spines[:].set_visible(False)
    ax9.set_xlabel("ELL %", color="white")
    ax9.set_ylabel("Absence Rate %", color="white")
    st.pyplot(fig9)

# --- Disability Rate vs Absence ---
r_dis = r_val(schools, "pct_disabilities", "absence_rate")
st.subheader("Disability Rate vs Absence")
st.caption(f"Pearson r = {r_dis:.3f} — schools with higher disability rates. Are support systems keeping up with attendance needs?")
fig10, ax10 = plt.subplots(figsize=(10, 4), facecolor="#0f1117")
ax10.set_facecolor("#1c1f2e")
ax10.scatter(schools["pct_disabilities"], schools["absence_rate"], color="#c77dff", alpha=0.5, s=15)
m10, b10 = np.polyfit(schools["pct_disabilities"], schools["absence_rate"], 1)
x10 = np.linspace(schools["pct_disabilities"].min(), schools["pct_disabilities"].max(), 100)
ax10.plot(x10, m10 * x10 + b10, color="white", linewidth=1.5)
ax10.tick_params(colors="white")
ax10.spines[:].set_visible(False)
ax10.set_xlabel("Disability Rate %", color="white")
ax10.set_ylabel("Absence Rate %", color="white")
st.pyplot(fig10)

# --- Phase 7: Predictive Model ---
st.subheader("🤖 Predicting Absence Rate (Phase 7)")
st.caption("Can we predict a school's absence rate from its demographics? Linear Regression baseline vs Random Forest.")

ml_data = schools.dropna(subset=["pct_poverty", "pct_ell", "pct_disabilities", "economic_need_index", "borough", "absence_rate"]).copy()
le = LabelEncoder()
ml_data["borough_enc"] = le.fit_transform(ml_data["borough"])

features = ["pct_poverty", "pct_ell", "pct_disabilities", "economic_need_index", "borough_enc"]
X = ml_data[features]
y = ml_data["absence_rate"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

lr = LinearRegression().fit(X_train, y_train)
rf = RandomForestRegressor(n_estimators=100, random_state=42).fit(X_train, y_train)

lr_r2 = r2_score(y_test, lr.predict(X_test))
rf_r2 = r2_score(y_test, rf.predict(X_test))
lr_mae = mean_absolute_error(y_test, lr.predict(X_test))
rf_mae = mean_absolute_error(y_test, rf.predict(X_test))

mc1, mc2, mc3, mc4 = st.columns(4)
mc1.metric("Linear R²", f"{lr_r2:.3f}")
mc2.metric("Random Forest R²", f"{rf_r2:.3f}", f"{rf_r2 - lr_r2:+.3f} vs linear")
mc3.metric("Linear MAE", f"{lr_mae:.2f}%")
mc4.metric("Random Forest MAE", f"{rf_mae:.2f}%", f"{rf_mae - lr_mae:+.2f}% vs linear")

st.caption("R² = how much variance the model explains (1.0 = perfect). MAE = average prediction error in percentage points.")

# Feature importance
importances = pd.Series(rf.feature_importances_, index=features).sort_values()
fig11, ax11 = plt.subplots(figsize=(8, 3), facecolor="#0f1117")
ax11.set_facecolor("#1c1f2e")
ax11.barh(importances.index, importances.values, color="#4cc9f0")
ax11.tick_params(colors="white")
ax11.spines[:].set_visible(False)
ax11.set_xlabel("Feature Importance", color="white")
ax11.set_title("What drives absence rate most? (Random Forest)", color="white")
st.pyplot(fig11)

# Actual vs Predicted
fig12, ax12 = plt.subplots(figsize=(8, 4), facecolor="#0f1117")
ax12.set_facecolor("#1c1f2e")
ax12.scatter(y_test, rf.predict(X_test), color="#ff4d6d", alpha=0.5, s=15)
lims = [min(y_test.min(), rf.predict(X_test).min()), max(y_test.max(), rf.predict(X_test).max())]
ax12.plot(lims, lims, color="white", linewidth=1, linestyle="--")
ax12.tick_params(colors="white")
ax12.spines[:].set_visible(False)
ax12.set_xlabel("Actual Absence Rate %", color="white")
ax12.set_ylabel("Predicted Absence Rate %", color="white")
ax12.set_title("Actual vs Predicted (Random Forest)", color="white")
st.pyplot(fig12)

# --- At-Risk Schools Table ---
st.subheader("At-Risk Schools Table")
st.dataframe(at_risk[["school_name", "borough", "absence_rate", "pct_poverty", "pct_disabilities", "pct_ell", "economic_need_index"]]
             .sort_values("absence_rate", ascending=False).reset_index(drop=True),
             use_container_width=True)
