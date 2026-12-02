import sqlite3
import networkx as nx
import matplotlib.pyplot as plt

conn = sqlite3.connect("school_pipeline.db")
schools = conn.execute("""
    SELECT "School DBN", ROUND(AVG(Absent * 100.0 / Enrolled), 2)
    FROM attendance GROUP BY "School DBN"
    ORDER BY 2 DESC LIMIT 50
""").fetchall()
conn.close()

G = nx.Graph()
for school, rate in schools:
    G.add_node(school, rate=rate)

for i, (school_a, rate_a) in enumerate(schools):
    for school_b, rate_b in schools[i+1:]:
        if abs(rate_a - rate_b) <= 2.0:
            G.add_edge(school_a, school_b)

rates = [G.nodes[n]["rate"] for n in G.nodes]

BG = "#0f1117"
fig, ax = plt.subplots(figsize=(14, 10), facecolor=BG)
ax.set_facecolor(BG)

pos = nx.spring_layout(G, seed=42)
nodes = nx.draw_networkx_nodes(G, pos, node_color=rates, cmap="RdYlGn_r",
                                node_size=300, ax=ax)
nx.draw_networkx_edges(G, pos, edge_color="#444466", ax=ax)
nx.draw_networkx_labels(G, pos, font_size=6, font_color="white", ax=ax)

plt.colorbar(nodes, ax=ax, label="Absence Rate %")
ax.set_title("School Absence Rate Network — Top 50 Schools",
             color="white", fontsize=14, pad=15)
fig.text(0.5, 0.01, "Connected schools share similar absence rates (within 2%)",
         ha="center", color="#888888", fontsize=9)

plt.tight_layout()
plt.savefig("reports/school_network.png", dpi=150, bbox_inches="tight", facecolor=BG)
print("Network graph saved to reports/school_network.png")
