"""Step 4: TODAY'S METHOD = 1-in-N packet sampling + fixed counters (NetFlow style).

Inputs : data/processed/packets.npz, data/processed/labels.npz (steps 2 and 3)
Outputs: results/step4_sampling/all_scores.csv   one row per (N, model): scores
         results/step4_sampling/summary.txt      the same, readable
         results/step4_sampling/report_size.csv  records and bytes per 5-s report, per N
                                           (step 5 uses this as its byte budget)
         data/processed/split.npz          which connections are test (reused in step 5)

What happens, for each N in 1 (no sampling, reference), 10, 100, 1000:
  1. SAMPLE   keep each packet with chance 1/N (like the router)
  2. WINDOW   cut time into 5-second report windows
  3. RECORD   one record per connection per window, from the KEPT packets only:
              packets, bytes, SYN, ACK, FIN, RST, PSH, duration  (8 fixed counters)
  4. LABEL    record = attack if any of its packets is an attack; records with an
              "uncertain" packet are left out
  5. DETECT   train 3 detectors on the same records, one after another:
              Random Forest, XGBoost, small neural network
  6. SCORE    on test connections (30%, never seen in training):
              record level: precision, recall, F1 per class + macro F1
              connection level: of the attack connections, how many VANISHED
              (no packet sampled) and how many were CAUGHT (any record flagged)
              window level: "is the network under attack in these 5 s?" - share of
              attack windows flagged, and of normal windows flagged (false alarm)
              MS2 metrics at both levels (attack vs normal): recall, precision, F1,
              false-alarm rate, area under the precision-recall curve (AUPRC)

The detector sees only the counters, never addresses or ports (WHO), so it cannot
memorise the attacker's address. Step 5 follows the same rule.
"""
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, precision_recall_fscore_support
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parent
PROC = ROOT / "data" / "processed"
RESULTS = ROOT / "results" / "step4_sampling"

N_VALUES = [1, 10, 100, 1000]
WINDOW_S = 5
TEST_SHARE = 0.3
SEED = 42
CLASSES = [0, 1, 2, 3]
NAMES = {0: "BENIGN", 1: "Bot", 2: "PortScan", 3: "DDoS"}
FEATURES = ["packets", "bytes", "syn", "ack", "fin", "rst", "psh", "duration_ms"]
RECORD_BYTES = 13 + 4 * len(FEATURES)  # key (5-tuple) + 8 counters of 4 bytes = 45 B

lines = []


def say(text=""):
    print(text, flush=True)
    lines.append(text)


class XGBoost:
    """XGBoost (gradient-boosted trees), as promised in MS2. Classes are re-numbered
    0..k-1 for XGBoost (a class can be missing from a small training set) and mapped
    back, so predict / predict_proba / classes_ work like the scikit-learn models."""

    def __init__(self):
        self.model = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1,
                                   tree_method="hist", n_jobs=-1, random_state=SEED)

    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.model.fit(X, np.searchsorted(self.classes_, y),
                       sample_weight=compute_sample_weight("balanced", y))  # balanced, like the others
        return self

    def predict(self, X):
        return self.classes_[self.model.predict(X)]

    def predict_proba(self, X):
        return self.model.predict_proba(X)


def make_models():
    return {
        "RandomForest": RandomForestClassifier(
            n_estimators=100, class_weight="balanced", n_jobs=-1, random_state=SEED),
        "XGBoost": XGBoost(),
        "NeuralNet": make_pipeline(
            StandardScaler(),
            MLPClassifier(hidden_layer_sizes=(32, 16), early_stopping=True,
                          max_iter=100, random_state=SEED)),
    }


def fit(name, model, X, y):
    if name == "NeuralNet":  # the pipeline passes the weights to the network
        model.fit(X, y, mlpclassifier__sample_weight=compute_sample_weight("balanced", y))
    else:
        model.fit(X, y)
    return model


def window_truth(window, conn, label, unc, is_test):
    """WINDOW-LEVEL truth: one row per 5-s window, from the TEST connections' packets.
      Bot / PortScan / DDoS  that attack really happened in this window (certain packets)
      attack                 any of the three
      normal                 no attack, and every test packet in it has a certain label
    Windows with no test packet, or with only unsure labels and no attack, are left out."""
    m = is_test[conn]
    d = pd.DataFrame({"w": window[m], "y": label[m],
                      "unsure": (unc[m] == 1) | (label[m] < 0)})
    idx = pd.RangeIndex(int(window.max()) + 1)
    has = lambda rows: rows.groupby("w").size().reindex(idx, fill_value=0) > 0
    out = pd.DataFrame(index=idx)
    for c in [1, 2, 3]:
        out[NAMES[c]] = has(d[(d.y == c) & ~d.unsure])
    out["attack"] = out[["Bot", "PortScan", "DDoS"]].any(axis=1)
    out["normal"] = ~out.attack & ~has(d[d.unsure]) & has(d)
    return out


def ms2_metrics(row, prefix, normal, positives, flag, score):
    """The 5 metrics promised in MS2, for "attack vs normal" (used by steps 4 and 5).
      normal     True for the normal items (connections or windows)
      positives  {"attack": mask, "Bot": mask, ...}  True for the attack items
      flag       the alarm was raised (normal bar)
      score      how sure the detector is that it is an attack (0..1)
    recall     = attacks flagged / all attacks          ("caught")
    precision  = attacks flagged / everything flagged   (when it says attack, is it right?)
    f1         = both together
    false_alarm= normal flagged / all normal
    auprc      = area under the precision-recall curve: quality at EVERY strictness,
                 so no alarm bar has to be chosen. A guess scores the share of attacks.
    """
    pos = positives["attack"]
    keep = normal | pos
    tp, fp = int((flag & pos).sum()), int((flag & normal).sum())
    r = tp / max(int(pos.sum()), 1)
    p = tp / max(tp + fp, 1)
    row[f"{prefix}_recall"], row[f"{prefix}_precision"] = r, p
    row[f"{prefix}_f1"] = 2 * p * r / (p + r) if p + r else 0.0
    row[f"{prefix}_false_alarm"] = fp / max(int(normal.sum()), 1)
    row[f"{prefix}_auprc"] = average_precision_score(pos[keep], score[keep])
    for a, m in positives.items():   # one attack type against normal only
        k = normal | m
        row[f"{prefix}_auprc_{a}"] = average_precision_score(m[k], score[k])


def conn_ms2(row, conn_truth, flagged, conn_score):
    """MS2 metrics per CONNECTION. flagged / conn_score are indexed by connection id."""
    ks, y = conn_truth.index.to_numpy(), conn_truth.y.to_numpy()
    ms2_metrics(row, "conn", y == 0,
                {"attack": y > 0, **{NAMES[c]: y == c for c in [1, 2, 3]}},
                flagged[ks], conn_score[ks])


def window_scores(row, wt, rec_window, pred, n_windows, rec_score=None):
    """Add window-level scores to a result row: a window is FLAGGED if any record the
    collector got in it is called an attack; its score is the highest record score."""
    flagged = np.zeros(n_windows, bool)
    flagged[rec_window[pred != 0]] = True
    row["win_false_alarm"] = flagged[wt.index[wt.normal]].mean()
    row["win_detect_attack"] = flagged[wt.index[wt.attack]].mean()
    for a in ["Bot", "PortScan", "DDoS"]:
        row[f"win_detect_{a}"] = flagged[wt.index[wt[a]]].mean()
    if rec_score is not None:
        win_score = np.zeros(n_windows)
        np.maximum.at(win_score, rec_window, rec_score)
        ms2_metrics(row, "win", wt.normal.to_numpy(),
                    {a: wt[a].to_numpy() for a in ["attack", "Bot", "PortScan", "DDoS"]},
                    flagged, win_score)


def build_records(pk, keep):
    """One record per (5-s window, connection) from the kept packets."""
    s = pk[keep]
    g = s.groupby(["window", "conn"], sort=False)
    rec = g.agg(packets=("size", "size"), bytes=("size", "sum"),
                syn=("syn", "sum"), ack=("ack", "sum"), fin=("fin", "sum"),
                rst=("rst", "sum"), psh=("psh", "sum"),
                t0=("ts", "min"), t1=("ts", "max"),
                y=("label", "max"), unc=("uncertain", "max")).reset_index()
    rec["duration_ms"] = (rec.t1 - rec.t0) * 1000
    return rec


def main():
    t_start = time.time()
    P = np.load(PROC / "packets.npz")
    L = np.load(PROC / "labels.npz")
    pk = pd.DataFrame({"ts": P["ts"], "conn": P["conn"], "size": P["size"].astype(np.int64),
                       "label": L["label"], "uncertain": L["uncertain"]})
    for bit, name in [(0x02, "syn"), (0x10, "ack"), (0x01, "fin"), (0x04, "rst"), (0x08, "psh")]:
        pk[name] = ((P["flags"] & bit) > 0).astype(np.uint8)
    pk["window"] = ((pk.ts - pk.ts.min()) // WINDOW_S).astype(np.int32)
    n_windows = int(pk.window.max()) + 1

    # ---- the split: 30% of connections are test, the same for every N and for step 5
    n_conn = int(pk.conn.max()) + 1
    is_test = np.random.default_rng(SEED).random(n_conn) < TEST_SHARE
    np.savez(PROC / "split.npz", is_test=is_test)

    # ---- truth per connection (for "vanished" and "caught")
    cg = pk.groupby("conn")
    conn_truth = pd.DataFrame({"y": cg["label"].max(), "unc": cg["uncertain"].max()})
    conn_truth = conn_truth[(conn_truth.unc == 0) & (conn_truth.y >= 0)]
    conn_truth = conn_truth[is_test[conn_truth.index]]
    wt = window_truth(pk.window.to_numpy(), pk.conn.to_numpy(), pk.label.to_numpy(),
                      pk.uncertain.to_numpy(), is_test)

    say("STEP 4: today's method = 1-in-N sampling + fixed counters")
    say(f"packets {len(pk):,} | connections {n_conn:,} (test {is_test.mean():.0%}) | "
        f"5-s windows {n_windows:,}")
    say(f"test connections for connection-level scores: "
        + ", ".join(f"{NAMES[c]} {int((conn_truth.y == c).sum()):,}" for c in CLASSES))
    say(f"5-s windows for window-level scores: normal {int(wt.normal.sum()):,}, attack "
        f"{int(wt.attack.sum()):,} (Bot {int(wt.Bot.sum()):,}, PortScan "
        f"{int(wt.PortScan.sum()):,}, DDoS {int(wt.DDoS.sum()):,})")
    say()

    rows, sizes = [], []
    for N in N_VALUES:
        t0 = time.time()
        keep = np.ones(len(pk), bool) if N == 1 else \
            np.random.default_rng(SEED + N).random(len(pk)) < 1.0 / N
        rec = build_records(pk, keep)
        per_window = len(rec) / n_windows
        sizes.append({"N": N, "packets_kept": int(keep.sum()), "records": len(rec),
                      "records_per_window": per_window,
                      "bytes_per_window": per_window * RECORD_BYTES})

        # window level: the collector scores EVERY test record it gets, labelled or not
        rec_all_test = rec[is_test[rec.conn.to_numpy()]]
        X_all_test = np.log1p(rec_all_test[FEATURES].to_numpy(dtype=np.float64))

        rec = rec[(rec.unc == 0) & (rec.y >= 0)]
        X = np.log1p(rec[FEATURES].to_numpy(dtype=np.float64))
        y = rec.y.to_numpy()
        test = is_test[rec.conn.to_numpy()]
        say(f"--- N = {N}: kept {keep.sum():,} packets -> {len(rec):,} records "
            f"(train {(~test).sum():,}, test {test.sum():,}); report = "
            f"{per_window:.0f} records = {per_window * RECORD_BYTES / 1000:.1f} kB per 5 s")
        say("    test records per class: " +
            ", ".join(f"{NAMES[c]} {int((y[test] == c).sum()):,}" for c in CLASSES))

        # connections that never produced a record = vanished
        seen = set(rec.conn[test].unique())
        for name, model in make_models().items():
            t1 = time.time()
            fit(name, model, X[~test], y[~test])
            pred = model.predict(X[test])
            p, r, f, _ = precision_recall_fscore_support(y[test], pred, labels=CLASSES,
                                                         zero_division=0)
            row = {"N": N, "model": name, "macro_f1": f.mean(),
                   "train_records": int((~test).sum()), "test_records": int(test.sum())}
            for c in CLASSES:
                row[f"{NAMES[c]}_precision"], row[f"{NAMES[c]}_recall"], row[f"{NAMES[c]}_f1"] = \
                    p[c], r[c], f[c]

            # connection level: flagged = any of its records predicted as an attack
            flagged = set(rec.conn[test][pred != 0].unique())
            for c in CLASSES:
                conns = conn_truth.index[conn_truth.y == c]
                vanished = np.mean([k not in seen for k in conns]) if len(conns) else 0
                hit = np.mean([k in flagged for k in conns]) if len(conns) else 0
                if c == 0:
                    row["BENIGN_false_alarm_conn"] = hit
                else:
                    row[f"{NAMES[c]}_vanished_conn"], row[f"{NAMES[c]}_caught_conn"] = vanished, hit
            # the 5 MS2 metrics per connection: score = how sure, highest over its records
            attack_prob = lambda X: 1 - model.predict_proba(X)[:, list(model.classes_).index(0)]
            flag_arr = np.zeros(n_conn, bool)
            flag_arr[list(flagged)] = True
            conn_score = np.zeros(n_conn)
            np.maximum.at(conn_score, rec.conn[test].to_numpy(), attack_prob(X[test]))
            conn_ms2(row, conn_truth, flag_arr, conn_score)
            window_scores(row, wt, rec_all_test.window.to_numpy(),
                          model.predict(X_all_test), n_windows, attack_prob(X_all_test))
            rows.append(row)
            say(f"    {name:12s} macro F1 {f.mean():.3f} | F1 " +
                " ".join(f"{NAMES[c]} {f[c]:.3f}" for c in CLASSES) +
                f" | caught conns: Bot {row['Bot_caught_conn']:.1%} "
                f"PortScan {row['PortScan_caught_conn']:.1%} DDoS {row['DDoS_caught_conn']:.1%}"
                f" | false alarms {row['BENIGN_false_alarm_conn']:.2%} ({time.time() - t1:.0f} s)")
            say(f"    {'':12s} windows: attack windows flagged {row['win_detect_attack']:.1%}"
                f" (Bot {row['win_detect_Bot']:.1%} PortScan {row['win_detect_PortScan']:.1%}"
                f" DDoS {row['win_detect_DDoS']:.1%}) | normal windows flagged "
                f"{row['win_false_alarm']:.1%}")
            say(f"    {'':12s} MS2 metrics   connection: recall {row['conn_recall']:.3f} "
                f"precision {row['conn_precision']:.3f} F1 {row['conn_f1']:.3f} "
                f"false alarms {row['conn_false_alarm']:.3f} AUPRC {row['conn_auprc']:.3f}"
                f"  |  window: recall {row['win_recall']:.3f} precision "
                f"{row['win_precision']:.3f} F1 {row['win_f1']:.3f} false alarms "
                f"{row['win_false_alarm']:.3f} AUPRC {row['win_auprc']:.3f}")
        say("    vanished attack conns (no packet sampled): " +
            ", ".join(f"{NAMES[c]} {rows[-1][f'{NAMES[c]}_vanished_conn']:.1%}" for c in [1, 2, 3]))
        say(f"    ({time.time() - t0:.0f} s)")
        say()

    RESULTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(RESULTS / "all_scores.csv", index=False)
    pd.DataFrame(sizes).to_csv(RESULTS / "report_size.csv", index=False)
    say(f"total {time.time() - t_start:.0f} s")
    (RESULTS / "summary.txt").write_text("\n".join(lines) + "\n")
    print(f"saved: {RESULTS}/all_scores.csv, report_size.csv, summary.txt")


if __name__ == "__main__":
    main()
