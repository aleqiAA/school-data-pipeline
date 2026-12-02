import sqlite3
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

conn = sqlite3.connect("school_pipeline.db")

schools = conn.execute("""
    SELECT "School DBN", ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY "School DBN"
    ORDER BY 2 DESC LIMIT 10
""").fetchall()

days = conn.execute("""
    SELECT CASE CAST(strftime('%w', Date) AS INTEGER)
        WHEN 1 THEN 'Monday' WHEN 2 THEN 'Tuesday'
        WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday'
        WHEN 5 THEN 'Friday' END,
    ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY strftime('%w', Date)
    ORDER BY strftime('%w', Date)
""").fetchall()

months = conn.execute("""
    SELECT CASE CAST(strftime('%m', Date) AS INTEGER)
        WHEN 9 THEN 'Sep' WHEN 10 THEN 'Oct' WHEN 11 THEN 'Nov'
        WHEN 12 THEN 'Dec' WHEN 1 THEN 'Jan' WHEN 2 THEN 'Feb'
        WHEN 3 THEN 'Mar' WHEN 4 THEN 'Apr' WHEN 5 THEN 'May'
        WHEN 6 THEN 'Jun' END,
    ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY strftime('%m', Date)
    ORDER BY strftime('%m', Date)
""").fetchall()

conn.close()

BG       = "#0f1117"
CARD     = "#1c1f2e"
RED      = "#ff4d6d"
BLUE     = "#4cc9f0"
GREEN    = "#06d6a0"
TEXT     = "#e0e0e0"
SUBTEXT  = "#888888"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": TEXT,
    "axes.labelcolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
})

fig, axes = plt.subplots(3, 1, figsize=(13, 16), facecolor=BG)
fig.suptitle("NYC School Attendance Dashboard", fontsize=20, fontweight="bold",
             color=TEXT, y=0.99)
fig.text(0.5, 0.972, "2018 – 2019 School Year  |  Source: NYC Open Data via Kaggle",
         ha="center", fontsize=10, color=SUBTEXT)

for ax in axes:
    ax.set_facecolor(CARD)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)

# Chart 1 — Top 10 schools
labels = [r[0] for r in schools]
values = [r[1] for r in schools]
bars = axes[0].barh(labels, values, color=RED, height=0.6, zorder=2)
axes[0].set_title("Top 10 Schools by Absence Rate", color=TEXT, fontsize=13, pad=12)
axes[0].invert_yaxis()
axes[0].xaxis.grid(True, color="#2a2d3e", zorder=1)
for bar, val in zip(bars, values):
    axes[0].text(bar.get_width() + 0.4, bar.get_y() + bar.get_height() / 2,
                 f"{val}%", va="center", color=TEXT, fontsize=9)

# Chart 2 — Day of week
day_labels = [r[0] for r in days]
day_values = [r[1] for r in days]
bars2 = axes[1].bar(day_labels, day_values, color=BLUE, width=0.5, zorder=2)
axes[1].set_title("Absence Rate by Day of Week", color=TEXT, fontsize=13, pad=12)
axes[1].yaxis.grid(True, color="#2a2d3e", zorder=1)
for bar, val in zip(bars2, day_values):
    axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                 f"{val}%", ha="center", color=TEXT, fontsize=9)

# Chart 3 — Month
month_order = ["Sep","Oct","Nov","Dec","Jan","Feb","Mar","Apr","May","Jun"]
month_dict  = {r[0]: r[1] for r in months}
month_values = [month_dict[m] for m in month_order]
bars3 = axes[2].bar(month_order, month_values, color=GREEN, width=0.5, zorder=2)
axes[2].set_title("Absence Rate by Month", color=TEXT, fontsize=13, pad=12)
axes[2].yaxis.grid(True, color="#2a2d3e", zorder=1)
for bar, val in zip(bars3, month_values):
    axes[2].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                 f"{val}%", ha="center", color=TEXT, fontsize=9)

plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig("reports/attendance_dashboard.png", dpi=150, bbox_inches="tight", facecolor=BG)
print("Dashboard saved to reports/attendance_dashboard.png")
