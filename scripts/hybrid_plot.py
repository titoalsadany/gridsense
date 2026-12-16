from pathlib import Path
import pandas as pd
import numpy as np
import json
from gridsense import recipe
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    out = Path("results/hybrid")
    src = recipe.data_root() / "hybrid"
    screen = json.loads((out / "screen.json").read_text())
    stats = json.loads((out / "forecast.json").read_text())
    assert len(screen) == 13
    for site, methods in screen.items():
        a = pd.read_parquet(src / (site + "_screen.parquet"))
        b = pd.read_parquet(src / (site + ".parquet"))
        assert a.origin.equals(b.origin)
        for key, row in methods.items():
            e = b.truth - a[key]
            assert np.isfinite(e).all()
            assert np.isclose(
                np.where(e > 0, 0.98 * e, -0.02 * e).mean() * 100 / stats[site]["unit"],
                row["scaled"],
            )
    for k in ("Temporal", "Patch"):
        print(
            k,
            np.mean([s[k]["scaled"] for name, s in screen.items() if name != "WPuQ"]),
            screen["WPuQ"][k],
        )
    data = pd.read_csv(out / "scores.csv")
    a = data[data.site.str.startswith("TR")].pivot(
        index="site", columns="model", values="scaled"
    )
    a = a.loc[sorted(a.index, key=lambda s: int(s[2:]))]
    fig, (ax, bx) = plt.subplots(
        1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.25, 1]}
    )
    for key, label, colour in [
        ("PWCF", "Calibrated PWCF", "#b66d04"),
        ("direct", "Direct neural net", "#385177"),
        ("hybrid", "Hybrid", "#007762"),
    ]:
        ax.scatter(a[key], a.index, label=label, color=colour, s=57, zorder=3)
    ax.invert_yaxis()
    ax.set_xlim(0, 2.25)
    ax.set_title(
        "Slovenia    /    12 transformer stations", loc="left", pad=18, weight="bold"
    )
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, -0.32),
        frameon=False,
        ncol=3,
        fontsize=9,
    )
    ax.set_xlabel("Loss as % of mean absolute training power", labelpad=10)
    r = data[data.site == "WPuQ"].set_index("model")
    for j, (key, label) in enumerate(
        [
            ("PWCF", "Calibrated PWCF"),
            ("direct", "Direct neural net"),
            ("pwcf_raw", "Original bound"),
            ("hybrid", "Hybrid"),
            ("tuned98_cal", "Prior LSTM"),
            ("hybrid_online", "Rolling hybrid"),
            ("tree_online", "Rolling trees"),
        ]
    ):
        v = r.loc[key, "loss"]
        bx.barh(
            label, v, color="#007762" if "hybrid" in key else "#385177", height=0.54
        )
        bx.text(v + 0.025, j, f"{v:.3f}", va="center")
    bx.invert_yaxis()
    bx.set_xlim(0, 1.65)
    bx.set_xlabel("Loss in kW", labelpad=10)
    bx.set_title("Germany    /    WPuQ district", loc="left", pad=18, weight="bold")
    for a in (ax, bx):
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=6)
        a.grid(axis="x", color="#dbe5e1")
        a.set_axisbelow(True)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.76, bottom=0.26, wspace=0.50)
    fig.text(
        0.035,
        0.91,
        "Where does the neural correction help?",
        fontsize=22,
        weight="bold",
        color="#102327",
    )
    fig.text(
        0.035,
        0.855,
        "98th-percentile forecast loss. Lower is better. Compare methods within each panel.",
        fontsize=12,
    )
    fig.text(
        0.035,
        0.02,
        "GridSense    /    STREAM 2025, October–December available readings and WPuQ 2020, April–December. Rolling variants are exploratory.",
        fontsize=9,
    )
    fig.savefig(out / "comparison.png", dpi=150)


if __name__ == "__main__":
    main()
