"""Plot measured holdout MAE from the portfolio audit CSV."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = pd.read_csv(root / "validation-metrics.csv")
labels = ["Archived 25\nSame month", "Intended 10\nSame month", "Intended 10\n1-month lag"]
scopes = [("archived", 0), ("ten", 0), ("ten", 1)]
models = ["Linear Regression", "Random Forest", "Persistence baseline"]
colors = ["#26699B", "#D18843", "#218575"]
fig, ax = plt.subplots(figsize=(10, 5.3))
x = np.arange(3)
for i, (model, color) in enumerate(zip(models, colors)):
    vals = [data.loc[(data.scope == s) & (data.economic_lag_months == l) &
                    (data.model == model), "mae"].iloc[0] for s, l in scopes]
    bars = ax.bar(x + (i - 1) * .24, vals, width=.22, color=color, label=model)
    ax.bar_label(bars, fmt="%.3f", padding=4, fontsize=9)
ax.set_xticks(x, labels, fontsize=10)
ax.set_ylabel("Mean absolute error (percentage points)")
ax.set_ylim(0, 1.4)
ax.set_title("Persistence outperforms both trained models", loc="left", fontweight="bold", fontsize=16, pad=15)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=.2)
ax.set_axisbelow(True)
ax.legend(loc="upper left", ncol=3, frameon=False, bbox_to_anchor=(0, -.17), fontsize=9)
fig.text(.1, .02, "Chronological held-out evaluation • lagged run has a different test window.", fontsize=9, color="#555555")
fig.subplots_adjust(left=.10, right=.97, top=.87, bottom=.27)
fig.savefig(root / "validation-comparison.png", dpi=170, bbox_inches="tight", facecolor="white")
