import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(HERE, "outputs", "model.json")))
OUT = os.path.join(HERE, "outputs"); os.makedirs(OUT, exist_ok=True)
NAVY, BLUE, LIGHT, RED, GREY = "#002D72", "#056DAE", "#8FB8DE", "#C8102E", "#6B7280"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#BFC5CE", "axes.labelcolor": "#333", "xtick.color": "#333", "ytick.color": "#333"})

# 1. EBITDA vs net leverage history
labels = [h["period"] for h in m["history"]] + ["LTM Sep-26"]
ebitda = [h["adj_ebitda"] for h in m["history"]] + [m["ltm"]["adj_ebitda"]]
lev = [h["net_leverage"] for h in m["history"]] + [m["ltm"]["net_leverage"]]
fig, ax = plt.subplots(figsize=(4.6, 2.4), dpi=200)
ax.bar(labels, ebitda, color=[LIGHT, LIGHT, LIGHT, BLUE], width=0.55)
ax.set_ylabel("Adj. EBITDA (£m)")
for i, v in enumerate(ebitda): ax.text(i, v + 6, f"{v:.0f}", ha="center", fontsize=8)
ax2 = ax.twinx(); ax2.plot(labels, lev, color=NAVY, marker="o", lw=2); ax2.set_ylabel("Net debt / EBITDA (x)", color=NAVY)
for i, v in enumerate(lev): ax2.text(i + 0.18, v + 0.9, f"{v:.1f}x", ha="left", color=NAVY, fontsize=8, fontweight="bold", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
ax2.set_ylim(0, 15); ax2.spines["right"].set_visible(True)
ax.set_title("EBITDA fell in 2025; leverage peaked", loc="left", fontsize=9.5, color=NAVY, fontweight="bold")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "chart_leverage.png")); plt.close(fig)

# 2. Liquidity runway vs 2029 notes
fig, ax = plt.subplots(figsize=(4.6, 2.4), dpi=200)
yrs = ["Sep-26"] + [f"Dec-{str(r['year'])[2:]}" for r in m["projection"]["base"]]
base = [m["ltm"]["liquidity"]] + [r["liquidity"] for r in m["projection"]["base"]]
down = [m["ltm"]["liquidity"]] + [r["liquidity"] for r in m["projection"]["downside"]]
ax.plot(yrs, base, color=BLUE, marker="o", lw=2, label="Base")
ax.plot(yrs, down, color=RED, marker="o", lw=2, ls="--", label="Downside")
ax.axhline(m["assumptions"]["min_liquidity_test"], color=GREY, lw=1, ls=":")
ax.text(0.02, m["assumptions"]["min_liquidity_test"] + 12, "Proposed £150m minimum liquidity", color=GREY, fontsize=7.5)
ax.axhline(0, color="#999", lw=0.8)
ax.set_ylabel("Liquidity (£m)")
ax.legend(frameon=False, fontsize=8, loc="lower left")
ax.set_title("Liquidity runs out before the Mar-2029 notes", loc="left", fontsize=9.5, color=NAVY, fontweight="bold")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "chart_liquidity.png")); plt.close(fig)

# 3. Recovery before vs after
rec = m["recovery"]
fig, ax = plt.subplots(figsize=(3.4, 2.1), dpi=200)
vals = [rec["before"]["notes_recovery_pct"] * 100, rec["after"]["notes_recovery_pct"] * 100]
ax.bar(["Before\nJul-26", "After\ndrop-down"], vals, color=[LIGHT, RED], width=0.5)
for i, v in enumerate(vals): ax.text(i, v + 2, f"{v:.0f}%", ha="center", fontweight="bold")
ax.set_ylim(0, 100); ax.set_ylabel("2029 notes recovery (%)")
ax.set_title("Illustrative noteholder recovery", loc="left", fontsize=9.5, color=NAVY, fontweight="bold")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "chart_recovery.png")); plt.close(fig)
print("charts ok")
