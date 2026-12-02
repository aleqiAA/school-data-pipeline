import sqlite3
import matplotlib.pyplot as plt
import numpy as np

conn = sqlite3.connect("school_pipeline.db")

data = conn.execute("""
    SELECT
        d.school_name,
        d.pct_poverty,
        d.economic_need_index,
        ROUND(AVG(a.Absent * 100.0 / a.Enrolled), 2) AS absence_rate
    FROM attendance a
    JOIN demographics d ON a."School DBN" = d.school_dbn
    GROUP BY a."School DBN"
    ORDER BY absence_rate DESC
""").fetchall()

conn.close()

names    = [r[0] for r in data]
poverty  = [r[1] for r in data]
eni      = [r[2] for r in data]
absence  = [r[3] for r in data]

print(f"Schools joined: {len(data)}")
print(f"\nTop 5 highest absence + poverty:")
print(f"{'School':<40} {'Poverty%':<12} {'Absence%'}")
print("-" * 62)
for r in data[:5]:
    print(f"{r[0]:<40} {r[1]:<12} {r[3]}")

BG = "#0f1117"
fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=BG)
fig.suptitle("Poverty vs Absence Rate — NYC Schools 2018-2019",
             color="white", fontsize=14, fontweight="bold")

for ax in axes:
    ax.set_facecolor("#1c1f2e")
    ax.spines[:].set_visible(False)
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")

axes[0].scatter(poverty, absence, color="#ff4d6d", alpha=0.5, s=20)
m, b = np.polyfit(poverty, absence, 1)
x_line = np.linspace(min(poverty), max(poverty), 100)
axes[0].plot(x_line, m * x_line + b, color="#4cc9f0", linewidth=2)
axes[0].set_xlabel("Poverty Rate %")
axes[0].set_ylabel("Absence Rate %")
axes[0].set_title("Poverty Rate vs Absence Rate")

axes[1].scatter(eni, absence, color="#06d6a0", alpha=0.5, s=20)
m2, b2 = np.polyfit(eni, absence, 1)
x_line2 = np.linspace(min(eni), max(eni), 100)
axes[1].plot(x_line2, m2 * x_line2 + b2, color="#4cc9f0", linewidth=2)
axes[1].set_xlabel("Economic Need Index")
axes[1].set_ylabel("Absence Rate %")
axes[1].set_title("Economic Need Index vs Absence Rate")

plt.tight_layout()
plt.savefig("reports/poverty_vs_absence.png", dpi=150,
            bbox_inches="tight", facecolor=BG)
print("\nChart saved to reports/poverty_vs_absence.png")
