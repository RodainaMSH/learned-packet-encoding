"""Make the figures and result tables of the MS3 paper from the score files of steps 4 and 5.

Reads : ../results/step4_sampling/all_scores.csv   (sampled flow records)
        ../results/step5_encoding/all_scores.csv    (learned encoding, 49 B and 18 B records)
Writes: figures/results_all_metrics.png   5 metrics, Random Forest, sampled | learned (49 B)
        figures/results_vanished.png      attack connections with no record under sampling
        tables/tab_main.tex               5 metrics per budget, Random Forest
        tables/tab_detectors.tex          recall and false-positive rate, 3 detectors
        tables/tab_matched.tex            attacks caught at equal false-positive rate
Run   : ../.venv/bin/python -I make_paper_assets.py   (from this folder)

Definitions (as in Section VII-C): recall and AUPRC = mean over Bot, PortScan, DDoS (each vs benign);
precision and false-positive rate over all flagged / all benign test connections; F1 from these.
Colours: same ordinal ramps as the MS3 deck (checked with the dataviz validator).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
FIG, TAB = HERE / "figures", HERE / "tables"
FIG.mkdir(exist_ok=True)
TAB.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["Times New Roman", "DejaVu Serif"], "font.size": 9,
                     "axes.edgecolor": "#555555", "axes.linewidth": 0.6,
                     "mathtext.fontset": "stix", "ytick.labelsize": 8})
INK, GREY, GRID = "#1a1a1a", "#555555", "#dddddd"
SAMPLED = ["#E8937B", "#C8553D", "#7A2C1D"]
LEARNED = ["#8FA8CC", "#4C6C9C", "#14213D"]
ATT = ["Bot", "PortScan", "DDoS"]
MODELS = {"RandomForest": "Random Forest", "XGBoost": "XGBoost", "NeuralNet": "MLP"}

S4 = pd.read_csv(RES / "step4_sampling" / "all_scores.csv")
S5 = pd.read_csv(RES / "step5_encoding" / "all_scores.csv")


def row(method, n, model="RandomForest"):
    if method == "sampled":
        return S4[(S4.N == n) & (S4.model == model)].iloc[0]
    rec = "49B" if method == "49" else "18B"
    return S5[(S5.N == n) & (S5.model == model) & (S5.record == rec)].iloc[0]


def metrics(r):
    rec = sum(r[f"{a}_caught_conn"] for a in ATT) / 3 * 100
    prec = r["conn_precision"] * 100
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0
    return {"Recall": rec, "Precision": prec, "F1": f1, "FPR": r["conn_false_alarm"] * 100,
            "AUPRC": sum(r[f"conn_auprc_{a}"] for a in ATT) / 3 * 100}


# ---------------- figure: 5 metrics, Random Forest ----------------
COLS = [("Recall", "Recall $\\uparrow$"), ("Precision", "Precision $\\uparrow$"), ("F1", "F1 $\\uparrow$"),
        ("FPR", "FPR $\\downarrow$"), ("AUPRC", "AUPRC $\\uparrow$")]   # arrow: which way is better
fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.55), sharey=True)
for ax, method, shades, title, labels in [
        (axes[0], "sampled", SAMPLED, "(a) Sampled flow records",
         ["$N$=10 (2,378 B)", "$N$=100 (372 B)", "$N$=1000 (46 B)"]),
        (axes[1], "49", LEARNED, "(b) Learned encoding (49-byte records)",
         ["$S$=49 (2,401 B)", "$S$=8 (392 B)", "$S$=1 (49 B)"])]:
    w = 0.26
    for k, n in enumerate([10, 100, 1000]):
        m = metrics(row(method, n))
        xs = [i + (k - 1) * (w + 0.02) for i in range(len(COLS))]
        vals = [round(m[c[0]]) for c in COLS]
        ax.bar(xs, vals, w, color=shades[k], label=labels[k], zorder=2)
        for x, v in zip(xs, vals):
            ax.text(x, v + 1.2, str(v), ha="center", va="bottom", fontsize=6.5, color=INK)
    ax.set_xticks(range(len(COLS)))
    ax.set_xticklabels([c[1] for c in COLS], fontsize=7.5, color=INK)
    ax.set_ylim(0, 118)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.yaxis.grid(True, color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    for sd in ["top", "right"]:
        ax.spines[sd].set_visible(False)
    ax.tick_params(length=0, colors=GREY)
    ax.set_title(title, fontsize=9, color=INK, loc="left")
    ax.legend(loc="upper right", frameon=False, fontsize=6.8, ncol=3, handlelength=1.0, columnspacing=0.8,
              bbox_to_anchor=(1.0, 1.02))
axes[0].set_ylabel("Score (%)", color=GREY)
fig.tight_layout(w_pad=1.2)
fig.savefig(FIG / "results_all_metrics.png", dpi=300)
plt.close(fig)

# ---------------- figure: vanished attack connections ----------------
fig, ax = plt.subplots(figsize=(3.45, 2.1))
w = 0.26
for k, n in enumerate([10, 100, 1000]):
    r = row("sampled", n)
    vals = [round(r[f"{a}_vanished_conn"] * 100) for a in ATT]
    xs = [i + (k - 1) * (w + 0.02) for i in range(3)]
    ax.bar(xs, vals, w, color=SAMPLED[k], label=f"$N$={n}", zorder=2)
    for x, v in zip(xs, vals):
        ax.text(x, v + 1.2, str(v), ha="center", va="bottom", fontsize=6.5, color=INK)
ax.set_xticks(range(3))
ax.set_xticklabels(ATT, fontsize=8, color=INK)
ax.set_ylim(0, 122)
ax.set_yticks([0, 25, 50, 75, 100])
ax.set_ylabel("Connections without a record (%)", color=GREY, fontsize=7.5)
ax.yaxis.grid(True, color=GRID, linewidth=0.5)
ax.set_axisbelow(True)
for sd in ["top", "right"]:
    ax.spines[sd].set_visible(False)
ax.tick_params(length=0, colors=GREY)
ax.legend(loc="upper left", frameon=False, fontsize=7, ncol=3, handlelength=1.0, bbox_to_anchor=(0, 1.04))
fig.tight_layout()
fig.savefig(FIG / "results_vanished.png", dpi=300)
plt.close(fig)

# ---------------- table: 5 metrics per budget (Random Forest) ----------------
f = lambda x: f"{x:.1f}"
lines = [r"\begin{tabular}{rlrrrrr}", r"\toprule",
         r"$N$ & \textbf{Representation} & \textbf{Rec.} & \textbf{Prec.} & \textbf{F1} & \textbf{FPR} & \textbf{AUPRC}\\",
         r"\midrule"]
for n in [1, 10, 100, 1000]:
    for j, (method, name) in enumerate([("sampled", "Sampled"), ("49", "Learned, 49\\,B"), ("18", "Learned, 18\\,B")]):
        m = metrics(row(method, n))
        lines.append(f"{n if j == 0 else ''} & {name} & " + " & ".join(f(m[c]) for c in ["Recall", "Precision", "F1", "FPR", "AUPRC"]) + r"\\")
    if n != 1000:
        lines.append(r"\midrule")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "tab_main.tex").write_text("\n".join(lines) + "\n")

# ---------------- table: 3 detectors, recall and FPR ----------------
lines = [r"\begin{tabular}{llrrrrrr}", r"\toprule",
         r" & & \multicolumn{3}{c}{\textbf{Recall}} & \multicolumn{3}{c}{\textbf{FPR}}\\",
         r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}",
         r"\textbf{Detector} & \textbf{Repr.} & 10 & 100 & 1000 & 10 & 100 & 1000\\", r"\midrule"]
for mk, mname in MODELS.items():
    for j, (method, name) in enumerate([("sampled", "Sampled"), ("49", "Learned")]):
        ms = [metrics(row(method, n, mk)) for n in [10, 100, 1000]]
        lines.append(f"{mname if j == 0 else ''} & {name} & " + " & ".join(f"{m['Recall']:.0f}" for m in ms)
                     + " & " + " & ".join(f"{m['FPR']:.0f}" for m in ms) + r"\\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "tab_detectors.tex").write_text("\n".join(lines) + "\n")

# ---------------- table: equal false-positive rate (Random Forest) ----------------
lines = [r"\begin{tabular}{rrlrrrr}", r"\toprule",
         r"$N$ & \textbf{FPR} & \textbf{Repr.} & \textbf{Bot} & \textbf{PortScan} & \textbf{DDoS} & \textbf{Intervals}\\",
         r"\midrule"]
for n in [10, 100, 1000]:
    s = row("sampled", n)
    lines.append(f"{n} & {s['conn_false_alarm'] * 100:.1f} & Sampled & " + " & ".join(f"{s[f'{a}_caught_conn'] * 100:.1f}" for a in ATT)
                 + f" & {s['win_detect_attack'] * 100:.1f}" + r"\\")
    for method, name in [("49", "Learned, 49\\,B"), ("18", "Learned, 18\\,B")]:
        r = row(method, n)
        lines.append(f" & & {name} & " + " & ".join(f"{r[f'{a}_caught_matched'] * 100:.1f}" for a in ATT)
                     + f" & {r['win_detect_attack_matched'] * 100:.1f}" + r"\\")
    if n != 1000:
        lines.append(r"\midrule")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "tab_matched.tex").write_text("\n".join(lines) + "\n")

for p in sorted(TAB.glob("*.tex")):
    print("==", p.name); print(p.read_text())
