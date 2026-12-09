"""Step 6: turn the scores of step 4 (today's method) and step 5 (ours) into the MS3
tables and figures. Main detector: Random Forest; table 5 shows all 3 detectors agree.

Input : results/step4_sampling/all_scores.csv, report_size.csv   (today: 1-in-N sampling)
        results/step5_encoding/all_scores.csv, slot_budget.csv    (ours: 49 B and 18 B record)
Output: results/ms3_first_results/
  tables/table1_report_size.csv        what the router sends per 5 s (same bytes for all)
  tables/table2_ms2_connection.csv     the 5 MS2 metrics: "which connection is attacking?"
  tables/table3_ms2_window.csv         the 5 MS2 metrics: "is the network under attack now?"
  tables/table4_vanished_caught.csv    attack connections vanished / caught, per attack
  tables/table5_auprc_3_models.csv     AUPRC for all 3 detectors
  tables/table6_same_false_alarms.csv  attacks caught when both methods are equally strict
  tables/all_tables.md                 all tables together, ready to copy
  tables/simple_table_attacks_caught.csv   simple: attacks caught out of 100 (recall)
  tables/simple_table_calculation.csv      simple: how that number is worked out
  tables/simple_table_precision.csv        simple: precision, with its calculation
  tables/simple_table_all_metrics.csv      simple: all 5 metrics, all 3 detectors
  tables/simple_tables.md                  the simple tables together (Tables A-D)
  figures/simple_fig_all_metrics_random_forest.png   all 5 metrics as bars, Random Forest
  figures/simple_fig_all_metrics_xgboost.png         the same, XGBoost
  figures/simple_fig_all_metrics_neural_network.png  the same, Neural network
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
STEP4, STEP5 = ROOT / "results" / "step4_sampling", ROOT / "results" / "step5_encoding"
OUT = ROOT / "results" / "ms3_first_results"
TABLES, FIGURES = OUT / "tables", OUT / "figures"
TABLES.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

R4 = pd.read_csv(STEP4 / "all_scores.csv")
R5 = pd.read_csv(STEP5 / "all_scores.csv")
SIZE4 = pd.read_csv(STEP4 / "report_size.csv")
SIZE5 = pd.read_csv(STEP5 / "slot_budget.csv")

MAIN = "RandomForest"
MODELS = {"RandomForest": "Random Forest", "XGBoost": "XGBoost",
          "NeuralNet": "Neural network"}
ATTACKS = ["Bot", "PortScan", "DDoS"]
TODAY, OURS49, OURS18 = "Today (1-in-N sampling)", "Ours, 49 B record", "Ours, 18 B record"
METHODS = [TODAY, OURS49, OURS18]

# one long table: one row per (method, N, model)
ALL = pd.concat([R4.assign(method=TODAY),
                 R5[R5.record == "49B"].assign(method=OURS49),
                 R5[R5.record == "18B"].assign(method=OURS18)], ignore_index=True)
RF = ALL[ALL.model == MAIN]


def get(method, N, col, model=MAIN):
    return ALL[(ALL.method == method) & (ALL.N == N) & (ALL.model == model)][col].iloc[0]


INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
NS = [1, 10, 100, 1000]
plt.rcParams.update({"font.size": 11, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})


# ---------- Tables ----------
pct = lambda v: f"{100 * v:.1f}%"
r3 = lambda v: f"{v:.3f}"
tables = {}

s49 = SIZE5[SIZE5.record == "49B"].set_index("N")
s18 = SIZE5[SIZE5.record == "18B"].set_index("N")
tables["table1_report_size"] = ("Table 1. What the router sends every 5 s (same bytes for all methods)",
    pd.DataFrame({
        "N": NS,
        "Today: records": [f"{SIZE4.set_index('N').records_per_window[n]:.0f}" for n in NS],
        "Today: bytes": [f"{SIZE4.set_index('N').bytes_per_window[n]:,.0f} B" for n in NS],
        "Ours 49 B: slots": [s49.S[n] for n in NS],
        "Ours 49 B: bytes": [f"{s49.our_bytes[n]:,} B" for n in NS],
        "Ours 18 B: slots": [s18.S[n] for n in NS],
        "Ours 18 B: bytes": [f"{s18.our_bytes[n]:,} B" for n in NS]}))

for name, level, title in [
        ("table2_ms2_connection", "conn",
         "Table 2. MS2 metrics per connection: 'which connection is attacking?' (Random Forest)"),
        ("table3_ms2_window", "win",
         "Table 3. MS2 metrics per 5-s window: 'is the network under attack now?' (Random Forest)")]:
    rows = []
    for n in NS:
        for m in METHODS:
            rows.append({"N": n, "Method": m,
                         "Recall": r3(get(m, n, f"{level}_recall")),
                         "Precision": r3(get(m, n, f"{level}_precision")),
                         "F1": r3(get(m, n, f"{level}_f1")),
                         "False-alarm rate": r3(get(m, n, f"{level}_false_alarm")),
                         "AUPRC": r3(get(m, n, f"{level}_auprc"))})
    tables[name] = (title, pd.DataFrame(rows))

rows = []
for n in NS:
    for m in METHODS:
        row = {"N": n, "Method": m}
        for a in ATTACKS:
            row[f"{a} vanished"] = pct(get(m, n, f"{a}_vanished_conn"))
            row[f"{a} caught"] = pct(get(m, n, f"{a}_caught_conn"))
        rows.append(row)
tables["table4_vanished_caught"] = (
    "Table 4. Attack connections: vanished (never seen) and caught (Random Forest)",
    pd.DataFrame(rows))

rows = []
for level, lname in [("conn", "connection"), ("win", "window")]:
    for model, mname in MODELS.items():
        row = {"Level": lname, "Detector": mname}
        for n in NS:
            row[f"N={n} today"] = r3(get(TODAY, n, f"{level}_auprc", model))
            row[f"N={n} ours 49 B"] = r3(get(OURS49, n, f"{level}_auprc", model))
        rows.append(row)
tables["table5_auprc_3_models"] = (
    "Table 5. AUPRC for all 3 detectors (they tell the same story)", pd.DataFrame(rows))

rows = []
for n in NS:
    for m in [OURS49, OURS18]:
        row = {"N": n, "Method": m,
               "False alarms (conn, today = ours)": pct(get(TODAY, n, "BENIGN_false_alarm_conn"))}
        for a in ATTACKS:
            row[f"{a} caught: today -> ours"] = (f"{pct(get(TODAY, n, f'{a}_caught_conn'))} -> "
                                                 f"{pct(get(m, n, f'{a}_caught_matched'))}")
        row["Attack windows flagged (same window false alarms): today -> ours"] = (
            f"{pct(get(TODAY, n, 'win_detect_attack'))} -> "
            f"{pct(get(m, n, 'win_detect_attack_matched'))}")
        rows.append(row)
tables["table6_same_false_alarms"] = (
    "Table 6. Same false alarms: our alarm bar raised until ours = today's, then who "
    "catches more? (Random Forest; bar read off the test data)", pd.DataFrame(rows))


def to_md(df):
    out = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    out += ["| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)]
    return out


md = ["# MS3 first results: today's method (1-in-N sampling) vs ours (learned encoding)", "",
      "Same report size per 5 s for every method. Main detector: Random Forest.",
      "Metrics as promised in MS2: recall, precision, F1, false-alarm rate, AUPRC.", ""]
for name, (title, df) in tables.items():
    df.to_csv(TABLES / f"{name}.csv", index=False)
    md += [f"## {title}", ""] + to_md(df) + [""]
(TABLES / "all_tables.md").write_text("\n".join(md))
print(f"saved: {len(tables)} tables in {TABLES}, 3 figures in {FIGURES}")


# ---------- SIMPLE version: one table + one figure, "out of 100 attacks, how many caught?"
# average of the 3 attacks (Bot, PortScan, DDoS), Random Forest, ours = 49 B record
SIMPLE_N = [10, 100, 1000]
caught = lambda m, n: 100 * sum(get(m, n, f"{a}_caught_conn") for a in ATTACKS) / 3
size4 = SIZE4.set_index("N")
today_c = [caught(TODAY, n) for n in SIMPLE_N]
ours_c = [caught(OURS49, n) for n in SIMPLE_N]
simple = pd.DataFrame({
    "Report size (both methods)": [f"{size4.bytes_per_window[n]:,.0f} bytes per 5 s"
                                   for n in SIMPLE_N],
    "Today's method: how": [f"keeps 1 packet in {n} -> {size4.records_per_window[n]:.0f} "
                            f"record(s)" for n in SIMPLE_N],
    "Today's method: attacks caught (out of 100)": [round(v) for v in today_c],
    "Our method: how": [f"uses ALL packets -> {s49.S[n]} shared "
                        f"{'summary' if s49.S[n] == 1 else 'summaries'}" for n in SIMPLE_N],
    "Our method: attacks caught (out of 100)": [round(v) for v in ours_c]})
simple.to_csv(TABLES / "simple_table_attacks_caught.csv", index=False)

print(simple.to_string(index=False))

# ---------- SIMPLE table 2: how each "out of 100" number is calculated
# real attack connections in the test part (step 4: "test connections for connection-level
# scores"; the same 30% split is used by both methods)
TOTALS = {"Bot": 353, "PortScan": 47534, "DDoS": 8387}
rows = []
for n in SIMPLE_N:
    for m, mname, how in [
            (TODAY, "Today's method", f"keeps 1 packet in {n}"),
            (OURS49, "Our method", f"all packets, {s49.S[n]} shared "
                                   f"{'summary' if s49.S[n] == 1 else 'summaries'}")]:
        row = {"Report size": f"{size4.bytes_per_window[n]:,.0f} bytes per 5 s",
               "Method": mname, "How": how}
        out100 = []
        for a, total in TOTALS.items():
            frac = get(m, n, f"{a}_caught_conn")
            k = round(frac * total)
            assert abs(frac * total - k) < 1e-6, (a, frac, total)  # a whole number of attacks
            out100.append(100 * k / total)
            row[f"{a}: caught of total -> out of 100"] = f"{k:,} of {total:,} -> {out100[-1]:.0f}"
        row["Average of the 3 (out of 100)"] = f"{sum(out100) / 3:.0f}"
        rows.append(row)
calc = pd.DataFrame(rows)
calc.to_csv(TABLES / "simple_table_calculation.csv", index=False)
md_simple = ["# Simple results: attacks caught out of 100", "",
             "Out of 100 = caught / total x 100 (like an exam mark). The average gives Bot, "
             "PortScan and DDoS an equal vote. Detector: Random Forest.", "",
             "## Table A. The result", ""] + to_md(simple) + [
             "", "## Table B. How each number is calculated", ""] + to_md(calc) + [""]
(TABLES / "simple_tables.md").write_text("\n".join(md_simple))
print(calc.to_string(index=False))

# ---------- SIMPLE: PRECISION = "when it says attack, how often is it right?"
# out of 100 alarms, how many were real attacks. Per connection, attack vs normal.
N_ATTACK, N_NORMAL = sum(TOTALS.values()), 57585   # real attack / normal test connections
rows, prec = [], {TODAY: [], OURS49: []}
for n in SIMPLE_N:
    for m, mname, how in [
            (TODAY, "Today's method", f"keeps 1 packet in {n}"),
            (OURS49, "Our method", f"all packets, {s49.S[n]} shared "
                                   f"{'summary' if s49.S[n] == 1 else 'summaries'}")]:
        tp_f, fp_f = get(m, n, "conn_recall") * N_ATTACK, get(m, n, "conn_false_alarm") * N_NORMAL
        tp, fp = round(tp_f), round(fp_f)
        assert abs(tp_f - tp) < 1e-6 and abs(fp_f - fp) < 1e-6        # whole connections
        p100 = 100 * tp / (tp + fp)
        assert abs(p100 / 100 - get(m, n, "conn_precision")) < 1e-9    # same as the scores file
        prec[m].append(p100)
        rows.append({"Report size": f"{size4.bytes_per_window[n]:,.0f} bytes per 5 s",
                     "Method": mname, "How": how,
                     "Alarms raised (said 'attack')": f"{tp + fp:,}",
                     "Of these, real attacks": f"{tp:,}",
                     "Of these, normal (wrong)": f"{fp:,}",
                     "Correct out of 100 alarms": f"{p100:.0f}"})
prec_calc = pd.DataFrame(rows)
prec_calc.to_csv(TABLES / "simple_table_precision.csv", index=False)
(TABLES / "simple_tables.md").write_text("\n".join(md_simple + [
    "## Table C. Precision: when it says 'attack', how often is it right?", "",
    "Correct out of 100 alarms = real attacks among the alarms / all alarms x 100.", ""]
    + to_md(prec_calc) + [""]))
print(prec_calc.to_string(index=False))

# ---------- SIMPLE: ALL 5 MS2 METRICS IN ONE FIGURE (today's method | ours), out of 100
# One figure per detector. Same definitions for every detector:
# Recall and AUPRC: average of Bot, PortScan, DDoS (equal vote, same as the recall figure).
# Precision: out of all alarms, how many were real attacks (the precision figure).
# F1: from the recall and precision shown (2 x P x R / (P + R)), so it can be checked by hand.
# False alarms: normal connections wrongly flagged (lower is better).
METRICS = ["Recall\n(attacks caught)", "Precision\n(correct alarms)", "F1\n(both together)",
           "False alarms\n(normal flagged)", "AUPRC\n(overall quality)"]
BETTER = ["\u25b2 higher\n= better"] * 3 + ["\u25bc lower\n= better", "\u25b2 higher\n= better"]
GOOD = "#2E7D32"
SHADES = {TODAY: ["#f9b48a", "#f47230", "#a8430f"], OURS49: ["#93bdf2", "#257de0", "#12457f"]}
FILES = {"RandomForest": "simple_fig_all_metrics_random_forest.png",
         "XGBoost": "simple_fig_all_metrics_xgboost.png",
         "NeuralNet": "simple_fig_all_metrics_neural_network.png"}


def five_metrics(m, n, model):
    """Recall, precision, F1, false alarms, AUPRC (out of 100) for one method, N, detector."""
    r = 100 * sum(get(m, n, f"{a}_caught_conn", model) for a in ATTACKS) / 3
    tp_f = get(m, n, "conn_recall", model) * N_ATTACK
    fp_f = get(m, n, "conn_false_alarm", model) * N_NORMAL
    tp, fp = round(tp_f), round(fp_f)
    assert abs(tp_f - tp) < 1e-6 and abs(fp_f - fp) < 1e-6      # whole connections
    p = 100 * tp / max(tp + fp, 1)
    f = 2 * p * r / (p + r) if p + r else 0.0
    fa = 100 * get(m, n, "conn_false_alarm", model)
    au = 100 * sum(get(m, n, f"conn_auprc_{a}", model) for a in ATTACKS) / 3
    return [r, p, f, fa, au]


rows, ALLM = [], {}
for model, mname in MODELS.items():
    ALLM[model] = {m: [five_metrics(m, n, model) for n in SIMPLE_N] for m in [TODAY, OURS49]}
    for m, meth in [(TODAY, "Today's method"), (OURS49, "Our method")]:
        for i, n in enumerate(SIMPLE_N):
            r, p, f, fa, au = ALLM[model][m][i]
            rows.append({"Detector": mname, "Method": meth,
                         "How": (f"keeps 1 packet in {n}" if m == TODAY else
                                 f"all packets, {s49.S[n]} shared "
                                 f"{'summary' if s49.S[n] == 1 else 'summaries'}"),
                         "Report size": f"{(size4.bytes_per_window[n] if m == TODAY else s49.our_bytes[n]):,.0f} bytes",
                         "Recall": f"{r:.0f}", "Precision": f"{p:.0f}", "F1": f"{f:.0f}",
                         "False alarms": f"{fa:.0f}", "AUPRC": f"{au:.0f}"})
all_tab = pd.DataFrame(rows)
all_tab.to_csv(TABLES / "simple_table_all_metrics.csv", index=False)


def bars_all_metrics(model, mname, filename):
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), dpi=200, sharey=True)
    for ax, m, title, sub, labels in [
            (axes[0], TODAY, "Today's method", "keeps only 1 packet in N, throws the rest away",
             [f"keeps 1 in {n} ({size4.bytes_per_window[n]:,.0f} bytes)" for n in SIMPLE_N]),
            (axes[1], OURS49, "Our method", "uses ALL packets, added into a few shared summaries",
             [f"{s49.S[n]} shared {'summary' if s49.S[n] == 1 else 'summaries'} "
              f"({s49.our_bytes[n]:,} bytes)" for n in SIMPLE_N])]:
        w = 0.26
        for i in range(3):
            xs = [k + (i - 1) * w for k in range(len(METRICS))]
            vals = ALLM[model][m][i]
            ax.bar(xs, vals, width=w * 0.92, color=SHADES[m][i], label=labels[i])
            for x_, v in zip(xs, vals):
                ax.annotate(f"{v:.0f}", (x_, v), xytext=(0, 3), textcoords="offset points",
                            ha="center", fontsize=9, fontweight="bold", color=INK)
        ax.set_xticks(range(len(METRICS)), METRICS, fontsize=10)
        for k, b in enumerate(BETTER):   # which way is better, under each metric
            ax.text(k, -0.135, b, transform=ax.get_xaxis_transform(), ha="center", va="top",
                    fontsize=10, fontweight="bold", color=GOOD, linespacing=1.0)
        ax.set_ylim(0, 112)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        ax.set_title(f"{title}\n", loc="left", fontsize=15, fontweight="bold",
                     color=SHADES[m][1])
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=11, color=INK2)
        ax.legend(frameon=False, fontsize=9.5, loc="upper right", bbox_to_anchor=(1.0, 1.0),
                  title="Report size: big \u2192 tiny", title_fontsize=9.5)
    axes[0].set_ylabel("Out of 100", fontsize=12)
    fig.text(0.995, 0.975, f"Detector: {mname}", ha="right", va="top", fontsize=13,
             fontweight="bold", color=INK)
    fig.text(0.01, 0.01, "Same shade = same report size in both charts. \u25b2 higher is better for recall, "
             "precision, F1, AUPRC; \u25bc lower is better for false alarms. Recall and AUPRC: average of Bot, PortScan, DDoS (guessing "
             f"would score AUPRC about 20). Detector: {mname}.", fontsize=9, color=INK2)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(FIGURES / filename)
    plt.close(fig)


for model, mname in MODELS.items():
    bars_all_metrics(model, mname, FILES[model])
(TABLES / "simple_tables.md").write_text("\n".join(md_simple + [
    "## Table C. Precision: when it says 'attack', how often is it right?", "",
    "Correct out of 100 alarms = real attacks among the alarms / all alarms x 100.", ""]
    + to_md(prec_calc) + ["", "## Table D. All 5 MS2 metrics (out of 100), all 3 detectors", "",
    "Recall and AUPRC: average of Bot, PortScan, DDoS. Precision: correct alarms out of 100. "
    "F1 = 2 x P x R / (P + R). False alarms: normal connections flagged, out of 100 "
    "(lower is better).", ""] + to_md(all_tab) + [""]))
print(all_tab.to_string(index=False))
