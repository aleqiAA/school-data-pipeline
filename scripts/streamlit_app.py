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
               ROUND(AVG(a.Absent * 100.0 / a.Enrolled), 2) AS absence_rate,
               d.pct_poverty, d.economic_need_index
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
threshold = st.sidebar.slider("At-risk threshold (%)", 5, 50, 15)
top_n = st.sidebar.slider("Top N schools to show", 5, 30, 10)

at_risk = schools[schools["absence_rate"] > threshold]
st.sidebar.metric("At-risk schools", len(at_risk))
st.sidebar.metric("Total schools", len(schools))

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

st.subheader("At-Risk Schools Table")
st.dataframe(at_risk[["school_name", "absence_rate", "pct_poverty", "economic_need_index"]]
             .sort_values("absence_rate", ascending=False).reset_index(drop=True),
             use_container_width=True)
