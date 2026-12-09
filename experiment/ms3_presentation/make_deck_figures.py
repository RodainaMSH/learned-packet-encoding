"""Draw the MS3 result figures in the colours and font of the MS1/MS2 deck.

Reads : ../results/ms3_first_results/tables/simple_table_all_metrics.csv
        ../results/step4_sampling/all_scores.csv
Writes: figures/deck_fig_all_metrics_random_forest.png
        figures/deck_fig_all_metrics_xgboost.png
        figures/deck_fig_all_metrics_neural_network.png
        figures/deck_fig_vanished.png
Run   : ../.venv/bin/python -I make_deck_figures.py   (from this folder)

Colours (deck theme, checked with the dataviz palette validator, ordinal light->dark on #F6F5EF):
  today's method = coral ramp  #E8937B  #C8553D  #7A2C1D
  our method     = navy ramp   #8FA8CC  #4C6C9C  #14213D
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)

FONT_DIR = Path("/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts")
for name in ["Calibri.ttf", "Calibrib.ttf"]:
    if (FONT_DIR / name).exists():
        font_manager.fontManager.addfont(str(FONT_DIR / name))
plt.rcParams.update({"font.family": ["Calibri", "DejaVu Sans"], "font.size": 13,
                     "axes.edgecolor": "#5B6B7F", "axes.linewidth": 0.8})

BG, NAVY, GREY, GRID = "#F6F5EF", "#14213D", "#5B6B7F", "#D9D6CC"
TODAY = ["#E8937B", "#C8553D", "#7A2C1D"]
OURS = ["#8FA8CC", "#4C6C9C", "#14213D"]
METRICS = [("Recall", "Recall\n(attacks\ncaught)"), ("Precision", "Precision\n(correct\nalarms)"),
           ("F1", "F1\n(both\ntogether)"), ("False alarms", "False alarms\n(normal\nflagged)"),
           ("AUPRC", "AUPRC\n(overall\nquality)")]
# which way is better, printed in green under each metric
BETTER = ["\u25b2 higher\n= better"] * 3 + ["\u25bc lower\n= better", "\u25b2 higher\n= better"]
GOOD = "#2E7D32"

ALLM = pd.read_csv(RES / "ms3_first_results" / "tables" / "simple_table_all_metrics.csv")


def style(ax):
    ax.set_facecolor(BG)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=GREY, length=0)


def bars(ax, values, shades, labels, legend_title):
    """values: list of 3 lists (one per report size), each with 5 metric values."""
    width, gap = 0.26, 0.02
    for k, (vals, shade, lab) in enumerate(zip(values, shades, labels)):
        xs = [i + (k - 1) * (width + gap) for i in range(len(METRICS))]
        ax.bar(xs, vals, width, color=shade, label=lab, zorder=2)
        for x, v in zip(xs, vals):
            ax.text(x, v + 1.5, f"{v}", ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=NAVY)
    ax.set_xticks(range(len(METRICS)))
    ax.set_xticklabels([m[1] for m in METRICS], color=NAVY, fontsize=11)
    for k, b in enumerate(BETTER):
        ax.annotate(b, (k, 0), xycoords=("data", "axes fraction"), xytext=(0, -56),
                    textcoords="offset points", ha="center", va="top", fontsize=11,
                    fontweight="bold", color=GOOD, linespacing=1.0)
    pos = ax.get_position()   # legend pinned to the bottom of the figure, under this chart
    leg = ax.legend(title=legend_title, loc="lower center", bbox_to_anchor=((pos.x0 + pos.x1) / 2, 0.0),
                    bbox_transform=ax.figure.transFigure, ncol=3,
                    frameon=False, fontsize=11, title_fontsize=11, handlelength=1.4, columnspacing=1.2)
    for t in leg.get_texts():
        t.set_color(NAVY)
    leg.get_title().set_color(GREY)


def all_metrics(detector, filename):
    d = ALLM[ALLM.Detector == detector]
    t = d[d.Method == "Today's method"]
    o = d[d.Method == "Our method"]
    fig, axes = plt.subplots(1, 2, figsize=(14.2, 5.9), sharey=True, facecolor=BG)
    # fixed layout (no tight_layout): room at the bottom for labels, "better" lines and legend
    fig.subplots_adjust(left=0.05, right=0.99, top=0.87, bottom=0.35, wspace=0.12)
    for ax in axes:
        style(ax)
    bars(axes[0], [list(t.iloc[i][[m[0] for m in METRICS]]) for i in range(3)], TODAY,
         [f"1 in {n}\n{b}" for n, b in zip([10, 100, 1000], t["Report size"])], "Report size every 5 s: big → tiny")
    bars(axes[1], [list(o.iloc[i][[m[0] for m in METRICS]]) for i in range(3)], OURS,
         [f"{s}\n{b}" for s, b in zip(["49 summaries", "8 summaries", "1 summary"],
                                       o["Report size"])], "Report size every 5 s: big → tiny")
    axes[0].set_ylabel("Out of 100", color=GREY)
    axes[0].set_title("Today's method: keeps 1 packet in N", loc="left", color=NAVY, fontweight="bold", fontsize=15)
    axes[1].set_title("Our method: all packets, a few shared summaries", loc="left", color=NAVY,
                      fontweight="bold", fontsize=15)
    fig.suptitle(f"Detector: {detector}", x=0.99, y=0.97, ha="right", fontsize=15, fontweight="bold",
                 color=NAVY)
    fig.savefig(FIG / filename, dpi=200, facecolor=BG, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


all_metrics("Random Forest", "deck_fig_all_metrics_random_forest.png")
all_metrics("XGBoost", "deck_fig_all_metrics_xgboost.png")
all_metrics("Neural network", "deck_fig_all_metrics_neural_network.png")

# ---- attack connections that never reach the detector (today's method) ----
S4 = pd.read_csv(RES / "step4_sampling" / "all_scores.csv")
rf = S4[S4.model == "RandomForest"].set_index("N")
ATT = ["Bot", "PortScan", "DDoS"]
fig, ax = plt.subplots(figsize=(8.2, 4.4), facecolor=BG)
style(ax)
width, gap = 0.26, 0.02
for k, n in enumerate([10, 100, 1000]):
    vals = [round(rf.loc[n, f"{a}_vanished_conn"] * 100) for a in ATT]
    xs = [i + (k - 1) * (width + gap) for i in range(3)]
    ax.bar(xs, vals, width, color=TODAY[k], label=f"keeps 1 in {n}", zorder=2)
    for x, v in zip(xs, vals):
        ax.text(x, v + 1.5, f"{v}", ha="center", va="bottom", fontsize=12, fontweight="bold", color=NAVY)
ax.set_ylim(0, 124)
ax.set_xticks(range(3))
ax.set_xticklabels(ATT, color=NAVY, fontsize=13)
ax.set_ylabel("Vanished, out of 100 attack connections", color=GREY)
leg = ax.legend(loc="upper left", frameon=False, fontsize=11.5, ncol=3, bbox_to_anchor=(0, 1.02))
for t in leg.get_texts():
    t.set_color(NAVY)
fig.tight_layout()
fig.savefig(FIG / "deck_fig_vanished.png", dpi=200, facecolor=BG, bbox_inches="tight", pad_inches=0.12)
plt.close(fig)
print("saved", sorted(p.name for p in FIG.glob("*.png")))
