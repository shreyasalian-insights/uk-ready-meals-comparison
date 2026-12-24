"""Compare ready meals on protein value and customer rating.

Run with:  pip install pandas matplotlib  then  python analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
COLOURS = {"M&S": "#257de0", "Tesco": "#f47230", "Sainsbury's": "#00b894"}
MARKERS = {"M&S": "o", "Tesco": "s", "Sainsbury's": "^"}
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.family": "sans-serif", "text.color": INK,
                     "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"]})

# 1. Load the data and work out protein per £1
df = pd.read_csv(HERE / "data" / "ready_meals.csv")
df["shop"] = df["shop"].str.replace(" (via Ocado)", "", regex=False)
df["protein_per_pound"] = df["protein_g"] / df["price_gbp"]
df["protein_per_pound_offer"] = df["protein_g"] / df["offer_price_each_gbp"]
print(df[["shop", "meal", "protein_per_pound", "protein_per_pound_offer", "rating"]].round(1).to_string(index=False))

# 2. Chart: protein value against customer rating
SHORT = {"Chicken tikka masala": "Tikka masala", "Beef lasagne": "Lasagne", "Cottage pie": "Cottage pie"}
fig, ax = plt.subplots(figsize=(9, 5.6), dpi=150)
for shop, g in df.groupby("shop", sort=False):
    ax.scatter(g["protein_per_pound"], g["rating"], s=110, color=COLOURS[shop],
               marker=MARKERS[shop], edgecolor="white", linewidth=1.5, label=shop, zorder=3)
for _, r in df.iterrows():
    note = "*" if r["reviews"] < 10 else ""
    offset, align = (0, 10), "center"
    if r["shop"] == "M&S" and r["meal"] == "Cottage pie":
        offset = (0, -17)
    if r["shop"] == "M&S" and r["meal"] == "Chicken tikka masala":
        offset, align = (10, -4), "left"
    ax.annotate(SHORT[r["meal"]] + note, (r["protein_per_pound"], r["rating"]), fontsize=10,
                xytext=offset, textcoords="offset points", ha=align)
ax.set(xlim=(3.5, 10), ylim=(2.9, 4.9), yticks=[3, 3.5, 4, 4.5])
ax.set_xlabel("Protein per £1 at full price (g)", color=MUTED)
ax.set_ylabel("Customer rating (out of 5)", color=MUTED)
ax.grid(color=GRID, linewidth=0.8)
ax.tick_params(length=0, colors=MUTED)
ax.spines[:].set_visible(False)
ax.legend(frameon=False, loc="upper right", fontsize=10)
fig.suptitle("The best protein value isn't the best rated", x=0.02, ha="left", fontsize=15, fontweight="bold")
fig.text(0.02, 0.02, "* Only 4 reviews. Ratings come from each shop's own website, so compare with care.",
         fontsize=9.5, color=MUTED)
fig.tight_layout(rect=(0, 0.05, 1, 0.98))
fig.savefig(HERE / "charts" / "value_vs_rating.png", facecolor="white")

# 3. Chart: what multi-buy offers do to protein value
fig, ax = plt.subplots(figsize=(9, 5.8), dpi=150)
y, ticks, names = 0, [], []
for meal, g in df.groupby("meal", sort=False):
    ax.text(0.1, y, meal, fontweight="bold", fontsize=11, va="center")
    for _, r in g.iterrows():
        y -= 1
        full, offer = r["protein_per_pound"], r["protein_per_pound_offer"]
        if pd.notna(offer):
            ax.plot([full, offer], [y, y], color="#c4c4c4", linewidth=2, zorder=2)
            ax.scatter(offer, y, s=90, color="#2a78d6", edgecolor="white", zorder=3)
            ax.text(offer + 0.25, y, f"{offer:.1f}", va="center", fontsize=10)
        ax.scatter(full, y, s=90, facecolor="white", edgecolor=INK, linewidth=1.5, zorder=3)
        ax.text(full - 0.25, y, f"{full:.1f}", va="center", ha="right", fontsize=10)
        ticks.append(y); names.append(r["shop"])
    y -= 1.4
ax.scatter([], [], s=90, facecolor="white", edgecolor=INK, linewidth=1.5, label="Full price")
ax.scatter([], [], s=90, color="#2a78d6", edgecolor="white", label="With multi-buy offer")
ax.set_yticks(ticks, names, fontsize=10.5)
ax.set(xlim=(0, 15), ylim=(y + 0.8, 0.7))
ax.set_xlabel("Protein per £1 (g)", color=MUTED)
ax.grid(axis="x", color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.tick_params(length=0)
ax.spines[:].set_visible(False)
ax.legend(frameon=False, loc="lower right", fontsize=10)
fig.suptitle("Offers put Tesco ahead on two of the three meals", x=0.02, ha="left", fontsize=15, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.98))
fig.savefig(HERE / "charts" / "offers.png", facecolor="white")
