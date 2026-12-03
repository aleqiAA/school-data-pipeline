import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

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
for spine in ["bottom", "left"]:
    ax.spines[spine].set_visible(False)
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

st.subheader("Poverty vs Absence Rate")
st.caption("Pearson r=0.305 — moderate positive correlation. Outliers at very high absence rates are alternative/re-engagement programs.")
import numpy as np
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
st.subheader("School Vulnerability Index")
st.caption("Schools scoring high on poverty + disabilities + ELL simultaneously. The triple burden invisible in any single metric.")
schools["vulnerability"] = (schools["pct_poverty"] + schools["pct_disabilities"] + schools["pct_ell"]) / 3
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
    st.subheader("School Size vs Absence")
    st.caption("Do larger schools have worse attendance? Resource dilution effect.")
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
    st.subheader("ELL Burden vs Absence")
    st.caption("English Language Learner % vs absence — language barriers may drive disengagement.")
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
st.subheader("Disability Rate vs Absence")
st.caption("Schools with higher disability rates — are support systems keeping up with attendance needs?")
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

# --- At-Risk Schools Table ---
st.subheader("At-Risk Schools Table")
st.dataframe(at_risk[["school_name", "borough", "absence_rate", "pct_poverty", "pct_disabilities", "pct_ell", "economic_need_index"]]
             .sort_values("absence_rate", ascending=False).reset_index(drop=True),
             use_container_width=True)
