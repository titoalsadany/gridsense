from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

out = Path("results/feeders")
df = pd.read_csv(out / "summary.csv")
fig, axes = plt.subplots(2, 1, figsize=(9, 6.6), sharex=True)
fig.subplots_adjust(left=0.12, right=0.96, top=0.81, bottom=0.17, hspace=0.22)
fig.text(
    0.08,
    0.94,
    "How much local history helps?",
    fontsize=20,
    weight="bold",
    color="#17354a",
)
fig.text(
    0.08,
    0.885,
    "FeederBW 002–021   /   Two 14-day tests starting in July 2024 and January 2025",
    fontsize=11,
)
for name, label, color, marker in [
    ("tree", "Tree", "#006b75", "o"),
    ("hybrid", "PWCF + tree", "#be502b", "s"),
    ("PWCF", "PWCF", "#69539d", "^"),
]:
    g = df[df.model == name]
    for ax, v in zip(axes, [g.loss, g.coverage * 100]):
        ax.plot(g.days, v, label=label, color=color, marker=marker, lw=2)
        ax.set_xscale("log")
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
        ax.minorticks_off()
axes[0].set_ylabel("Scaled loss\nLower is better")
axes[0].legend(frameon=False, ncol=3, fontsize=9)
axes[1].axhline(98, color="#63778b", ls="--", lw=1)
axes[1].set_ylabel("Coverage (%)\nTarget 98%")
ticks = sorted(df.days.unique())
axes[1].set_xticks(ticks, labels=ticks)
axes[1].set_xlabel("Days available before testing, including calibration (log scale)")
fig.text(
    0.08,
    0.035,
    "Loss is scaled by mean absolute power. The hybrid needs a 28-day history before fitting.",
    fontsize=9,
)
fig.savefig(out / "history.png", dpi=180)
