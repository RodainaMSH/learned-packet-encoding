"""Step 5: OUR METHOD = every packet adds its learned 8 numbers into a slot (running sum).

Inputs : data/processed/packets.npz, labels.npz, split.npz (steps 2, 3, 4)
         results/step4_sampling/report_size.csv (the byte budget per N)
Outputs: results/step5_encoding/

Built one part at a time:
  Part 1  HASH      connection WHO -> CRC32 -> remainder of / S = slot number
  Part 2  KIND      size (3) x gap (2) x flag (3) = 18 kinds per packet
  Part 3  TABLE     18 kinds x 8 numbers (random until Part 5 trains it)
  Part 4  SUM       per 5 s and slot: count of each kind -> record = counts x table
  Part 5  TRAIN     learn the table together with a small neural network, then freeze it
  Part 6  DETECT    frozen table -> the same 3 detectors and scores as step 4
          FIX 1     the same, with the alarm bar raised to step 4's false alarms

Fair budget: our report must be the same size as sampling's report at each N.
Two record sizes are tested (idea A):
  49 B  = 13 B key (WHO) + 9 numbers x 4 B (8 numbers + count); S = bytes / 49, rounded
  18 B  = 9 numbers x 2 B, no key: slots are sent in a fixed order, so the position
          already says which slot it is. The router keeps full sums in its memory and
          sends each one squashed (signed log) as a 2-byte number. S = bytes / 18,
          rounded DOWN (never more bytes than sampling)
Scores at two levels (idea B adds the second):
  connection  which connections were caught / falsely flagged (as in step 4)
  window      "is the network under attack in these 5 s?" (same windows as step 4)
"""
import time
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from sklearn.metrics import precision_recall_fscore_support

ROOT = Path(__file__).resolve().parent
PROC = ROOT / "data" / "processed"
STEP4 = ROOT / "results" / "step4_sampling"
RESULTS = ROOT / "results" / "step5_encoding"

WINDOW_S = 5
RECORDS = {"49B": 13 + 9 * 4, "18B": 9 * 2}  # bytes per record, per record design
NAMES = {0: "BENIGN", 1: "Bot", 2: "PortScan", 3: "DDoS"}

lines = []


def say(text=""):
    print(text, flush=True)
    lines.append(text)


# ---------------------------------------------------------------- Part 1: HASH
def slot_budget():
    """S for each N and record design: same bytes per 5 s as today's method."""
    size = pd.read_csv(STEP4 / "report_size.csv")
    parts = []
    for record, nbytes in RECORDS.items():
        d = size[["N", "bytes_per_window"]].copy()
        s = d.bytes_per_window / nbytes
        s = s.round() if record == "49B" else np.floor(s)
        d["record"], d["record_bytes"] = record, nbytes
        d["S"] = s.clip(lower=1).astype(int)
        d["our_bytes"] = d.S * nbytes
        parts.append(d)
    return pd.concat(parts, ignore_index=True)


def who_bytes(a, ap, b, bp, p):
    """The 13 bytes the router hashes: smaller (address, port) first, so replies match."""
    return a.to_bytes(4, "big") + ap.to_bytes(2, "big") + b.to_bytes(4, "big") + \
        bp.to_bytes(2, "big") + p.to_bytes(1, "big")


def connection_crc(P):
    """CRC32 of every connection's WHO (one number per connection id)."""
    first = pd.DataFrame({c: P[c] for c in ["conn", "src", "dst", "sport", "dport",
                                            "proto", "fwd"]}).drop_duplicates("conn")
    fwd = first.fwd.to_numpy() == 1  # fwd = this packet goes from the smaller side
    a = np.where(fwd, first.src, first.dst).tolist()
    b = np.where(fwd, first.dst, first.src).tolist()
    ap = np.where(fwd, first.sport, first.dport).tolist()
    bp = np.where(fwd, first.dport, first.sport).tolist()
    p = first.proto.tolist()
    crc = np.zeros(int(first.conn.max()) + 1, dtype=np.uint32)
    crc[first.conn.to_numpy()] = [zlib.crc32(who_bytes(*k)) for k in zip(a, ap, b, bp, p)]
    return crc


def part1(P, L, crc, budget):
    say("PART 1: HASH  (WHO -> CRC32 -> remainder of / S = slot)")
    say()
    check = zlib.crc32(bytes.fromhex("0a000005c7385db8d82201bb06"))
    say(f"check against the slides: 10.0.0.5:51000 -> 93.184.216.34:443 TCP "
        f"-> CRC32 {check:,} -> slot {check % 100} (with S = 100)")
    say()
    say("Budget: our report = same bytes per 5 s as sampling")
    for r in budget.itertuples():
        say(f"  {r.record} record | N = {r.N:<5} sampling {r.bytes_per_window:7.0f} B  ->  "
            f"S = {r.S:<4} slots x {r.record_bytes} B = {r.our_bytes:5} B")
    say()

    # who is active in each 5-s window (all packets: our method sees every packet)
    win = ((P["ts"] - P["ts"].min()) // WINDOW_S).astype(np.int32)
    act = pd.DataFrame({"window": win, "conn": P["conn"], "y": L["label"]})
    act = act.groupby(["window", "conn"], sort=False)["y"].max().reset_index()
    say(f"active connections per 5 s: mean {len(act) / (win.max() + 1):.0f}, "
        f"max {act.groupby('window').size().max():,}")
    say()
    say("Collisions: connections that share a slot in the same 5 s")
    say(f"  {'S':>4} | {'connections per used slot':>26} | {'alone in their slot':>19} | "
        f"{'attack conns sharing with normal':>32}")
    for S in budget.S:
        act["slot"] = (crc[act.conn.to_numpy()] % S).astype(np.int32)
        act["normal"] = act.y == 0
        g = act.groupby(["window", "slot"])
        n = g["conn"].transform("size")
        has_normal = g["normal"].transform("max")
        attack = act.y > 0
        say(f"  {S:>4} | {n.mean():>26.1f} | {(n == 1).mean():>18.1%} | "
            f"{(has_normal[attack]).mean():>31.1%}")
    say()

    # one real example of each class
    say("Examples (one connection of each class):")
    for y in [0, 1, 2, 3]:
        k = int(act.conn[act.y == y].iloc[0])
        i = int(np.flatnonzero(P["conn"] == k)[0])
        ip = lambda x: ".".join(str((int(x) >> s) & 255) for s in (24, 16, 8, 0))
        slots = ", ".join(f"S={S}: {crc[k] % S}" for S in budget.S)
        say(f"  {NAMES[y]:8s} {ip(P['src'][i])}:{P['sport'][i]} -> {ip(P['dst'][i])}:"
            f"{P['dport'][i]}  CRC32 {crc[k]:,}  slot {slots}")
    say()


# ---------------------------------------------------------------- Part 2: KIND
SIZE_NAMES = ["small", "medium", "large"]   # <= 100 B (headers only), <= 1000 B, bigger
GAP_NAMES = ["short", "long"]               # < 0.1 s since the connection's last packet, else
FLAG_NAMES = ["SYN", "ACK", "other"]        # SYN set | ACK (no SYN, no RST) | RST, UDP, none
KIND_NAMES = [f"{s}·{g}·{f}" for s in SIZE_NAMES for g in GAP_NAMES for f in FLAG_NAMES]
SMALL_MAX, MEDIUM_MAX, SHORT_GAP_S = 100, 1000, 0.1


def packet_kind(P):
    """Kind number 0..17 for every packet = size x gap x flag (3 x 2 x 3)."""
    size = np.digitize(P["size"], [SMALL_MAX + 1, MEDIUM_MAX + 1])     # 0, 1, 2
    gap = ((P["gap"] < 0) | (P["gap"] >= SHORT_GAP_S)).astype(np.int64)  # first packet = long
    f = P["flags"]
    flag = np.full(len(f), 2)                                          # other
    flag[(f & 0x10 > 0) & (f & 0x04 == 0)] = 1                         # ACK, not RST
    flag[f & 0x02 > 0] = 0                                             # SYN
    return (size * 6 + gap * 3 + flag).astype(np.uint8)


def part2(L, kind):
    say("PART 2: KIND  (size x gap x flag = 18 kinds)")
    say(f"  size : small <= {SMALL_MAX} B, medium <= {MEDIUM_MAX} B, large > {MEDIUM_MAX} B")
    say(f"  gap  : short < {SHORT_GAP_S} s since the connection's last packet; "
        f"long = longer, or the first packet")
    say("  flag : SYN = SYN set | ACK = ACK set, no SYN, no RST | other = RST, UDP, no flags")
    say()
    y = L["label"]
    cols = [0, 1, 2, 3]
    say("Share of each class's packets that are of each kind (each column adds up to 100%):")
    say(f"  {'#':>2} {'kind':22s}" + "".join(f"{NAMES[c]:>10s}" for c in cols) + f"{'all':>10s}")
    table = []
    for k, name in enumerate(KIND_NAMES):
        row = [(kind[y == c] == k).mean() for c in cols] + [(kind == k).mean()]
        table.append(row)
        say(f"  {k:>2} {name:22s}" + "".join(f"{v:>10.1%}" for v in row))
    say()
    out = pd.DataFrame(table, columns=[NAMES[c] for c in cols] + ["all"])
    out.insert(0, "kind", KIND_NAMES)
    return out


# ------------------------------------------------- Part 3: TABLE, Part 4: SUM
D = 8                      # numbers per kind (one row of the code table)
N_KINDS = len(KIND_NAMES)  # 18


def random_table(seed=42):
    """Part 3: the code table before training = 18 rows x 8 random numbers."""
    return np.random.default_rng(seed).normal(0, 1, (N_KINDS, D)).round(2)


def slot_counts(win, slot, kind, label, unc, S):
    """Part 4 (the router's running sum), done in one go for a set of packets.

    For every (5-s window, slot) that got at least one packet:
      H[r, k] = how many packets of kind k were added into record r
    Adding each packet's row one by one gives  record = H @ table  (same numbers),
    so H is all we need to store; the table can change during training.
    Also returns the record's label and whether it holds an uncertain packet.
    Label = max over its CERTAIN packets (any attack -> attack). Uncertain packets are
    still added into the sum (they are real traffic, the router adds them too), but
    they do not decide the label; -1 = the record has no certain packet (left out).
    """
    key = win.astype(np.int64) * S + slot
    keys, rec = np.unique(key, return_inverse=True)
    H = np.bincount(rec * N_KINDS + kind, minlength=len(keys) * N_KINDS)
    H = H.reshape(len(keys), N_KINDS).astype(np.float32)
    y = np.full(len(keys), -1, np.int8)
    np.maximum.at(y, rec, np.where(unc == 1, -1, label).astype(np.int8))
    u = np.zeros(len(keys), np.uint8)
    np.maximum.at(u, rec, unc)
    return H, y, u, keys // S, keys % S, rec


def part34(P, L, crc, kind, budget, is_test):
    say("PART 3: CODE TABLE  (18 kinds x 8 numbers; random now, learned in Part 5)")
    table = random_table()
    for k in [1, 2, 3, 13]:
        say(f"  {k:>2} {KIND_NAMES[k]:18s} " + " ".join(f"{v:6.2f}" for v in table[k]))
    say("  ... (18 rows)")
    say()

    say("PART 4: RUNNING SUM  (every packet adds its kind's row into its slot)")
    win = ((P["ts"] - P["ts"].min()) // WINDOW_S).astype(np.int64)
    conn, label, unc = P["conn"], L["label"], L["uncertain"]
    test = is_test[conn]

    # check on one real record: one-by-one adding == counts x table
    S = int(budget.S.iloc[2])  # the N = 100 budget
    slot = (crc[conn] % S).astype(np.int64)
    first = (win == win[0]) & (slot == slot[0])
    one_by_one = np.zeros(D)
    for k in kind[first]:
        one_by_one += table[k]
    H, *_ = slot_counts(win[first], slot[first], kind[first], label[first], unc[first], S)
    say(f"check (window 0, slot {slot[0]}, S = {S}): {first.sum()} packets added one by one")
    say("  one by one : " + " ".join(f"{v:7.2f}" for v in one_by_one))
    say("  counts x T : " + " ".join(f"{v:7.2f}" for v in (H @ table)[0]))
    say("  kinds in it: " + ", ".join(f"{int(c)} x {KIND_NAMES[k]}"
                                      for k, c in enumerate(H[0]) if c))
    say()

    say("Records (one per 5-s window per used slot), train and test traffic summed apart.")
    say("Uncertain packets are added to the sum but do not decide the label.")
    say(f"  {'N':>5} {'S':>4} | {'part':5} | {'records':>8} | {'hold uncertain':>14} | "
        f"{'left out':>8} | " + " ".join(f"{NAMES[c]:>8}" for c in range(4)))
    built = {}
    for r in budget.itertuples():
        slot = (crc[conn] % r.S).astype(np.int64)
        for part, m in [("train", ~test), ("test", test)]:
            H, y, u, w, s, _ = slot_counts(win[m], slot[m], kind[m], label[m], unc[m], r.S)
            built[(r.S, part)] = (H, y, u, w, s)
            ok = y >= 0
            say(f"  {r.N:>5} {r.S:>4} | {part:5} | {len(y):>8,} | {u.mean():>13.1%} | "
                f"{1 - ok.mean():>7.1%} | "
                + " ".join(f"{int((y[ok] == c).sum()):>8,}" for c in range(4)))
    say()
    return table, built


# ---------------------------------------------------------------- Part 5: TRAIN
EPOCHS, BATCH, LR = 20, 2048, 0.01


def features(H, T, two_bytes=False):
    """What the collector reads from one record: the 8 summed numbers + the packet count.
    Sums can be huge (a DDoS slot holds thousands of packets), so they are squashed
    with a signed log: 5 -> 1.8, 5,000 -> 8.5, -5,000 -> -8.5.
    two_bytes: the 18-B record sends each squashed number as a 2-byte float (float16)."""
    z = H @ T
    x = np.concatenate([np.sign(z) * np.log1p(np.abs(z)), np.log1p(H.sum(1, keepdims=True))], 1)
    return x.astype(np.float16).astype(np.float32) if two_bytes else x


def train_table(H, y, H_test, seed=42):
    """Learn the table and the network together on TRAIN records only.
    Each round: guess the class of a batch of records, compare with the label,
    nudge every table number and network weight to make the guess less wrong.
    Returns the learned table, the loss per round, and the network's guesses on H_test.

    Runs in its own helper process (see part5): PyTorch and XGBoost each bring their own
    OpenMP library, and on a Mac the two crash when loaded in the same process."""
    import torch
    torch.set_num_threads(8)

    class Encoder(torch.nn.Module):
        """The code table (learned) + a small neural network that reads the records."""

        def __init__(self, table):
            super().__init__()
            self.table = torch.nn.Parameter(torch.tensor(table, dtype=torch.float32))
            self.net = torch.nn.Sequential(
                torch.nn.Linear(D + 1, 32), torch.nn.ReLU(),
                torch.nn.Linear(32, 16), torch.nn.ReLU(),
                torch.nn.Linear(16, 4))

        def forward(self, H):
            z = H @ self.table
            x = torch.cat([torch.sign(z) * torch.log1p(z.abs()),
                           torch.log1p(H.sum(1, keepdim=True))], 1)
            return self.net(x)

    torch.manual_seed(seed)
    model = Encoder(random_table(seed))
    Ht, yt = torch.tensor(H), torch.tensor(y, dtype=torch.long)
    counts = np.bincount(y, minlength=4)
    weight = torch.tensor(len(y) / (4 * np.maximum(counts, 1)), dtype=torch.float32)
    loss_fn = torch.nn.CrossEntropyLoss(weight=weight)  # balanced: rare Bot counts more
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    gen = torch.Generator().manual_seed(seed)
    history = []
    for epoch in range(1, EPOCHS + 1):
        order = torch.randperm(len(yt), generator=gen)
        total = 0.0
        for i in range(0, len(yt), BATCH):
            b = order[i:i + BATCH]
            loss = loss_fn(model(Ht[b]), yt[b])
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item() * len(b)
        history.append(total / len(yt))
    with torch.no_grad():   # first look: this same network on the test records
        pred = model(torch.tensor(H_test)).argmax(1).numpy()
    return model.table.detach().numpy().copy(), history, pred


def part5(budget, built):
    say("PART 5: TRAIN  (code table + small neural network together, train records only)")
    say(f"  start: the random table from Part 3 | {EPOCHS} rounds over the data, "
        f"batches of {BATCH}, Adam lr {LR}, balanced classes")
    say()
    tables, logs, rows = {}, [], []
    helper = ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn"))
    for r in budget.itertuples():
        t0 = time.time()
        H, y, *_ = built[(r.S, "train")]
        ok = y >= 0
        Ht, yt, *_ = built[(r.S, "test")]
        okt = yt >= 0
        T, history, pred = helper.submit(train_table, H[ok], y[ok], Ht[okt]).result()
        tables[r.S] = T                                     # FROZEN from here on
        logs += [{"S": r.S, "epoch": e + 1, "loss": v} for e, v in enumerate(history)]
        rows += [{"S": r.S, "kind": KIND_NAMES[k], **{f"n{j + 1}": T[k, j] for j in range(D)}}
                 for k in range(N_KINDS)]

        # first look: this same network on the TEST records
        f = precision_recall_fscore_support(yt[okt], pred, labels=[0, 1, 2, 3],
                                            zero_division=0)[2]
        say(f"  {r.record} N = {r.N:<5} S = {r.S:<4} loss {history[0]:.3f} -> {history[4]:.3f} -> "
            f"{history[-1]:.3f} (rounds 1, 5, {EPOCHS}) | first look on test: macro F1 "
            f"{f.mean():.3f} (" + " ".join(f"{NAMES[c]} {f[c]:.2f}" for c in range(4))
            + f") | {time.time() - t0:.0f} s")
    helper.shutdown()
    say()

    S = int(budget.S.iloc[2])
    start = random_table()
    say(f"How training changed the table (S = {S}, a few rows): before -> after")
    for k in [1, 2, 3, 13]:
        say(f"  {k:>2} {KIND_NAMES[k]:18s} before " + " ".join(f"{v:6.2f}" for v in start[k]))
        say(f"     {'':18s} after  " + " ".join(f"{v:6.2f}" for v in tables[S][k]))
    say("  (kinds that never happen, e.g. large·long·SYN, keep their random numbers: "
        "no packet ever adds them)")
    say()
    return tables, pd.DataFrame(rows), pd.DataFrame(logs)


# ---------------------------------------------------------------- Part 6: DETECT
def step4_detectors():
    """The SAME 3 detectors with the SAME settings as step 4 (imported, not copied)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("step4", ROOT / "04_sampling_baseline.py")
    step4 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(step4)
    return (step4.make_models, step4.fit, step4.window_truth, step4.window_scores,
            step4.conn_ms2)


def part6(P, L, crc, kind, budget, built, tables, is_test):
    say("PART 6: DETECT  (frozen table -> records -> the same 3 detectors as step 4)")
    make_models, fit, window_truth, step4_window_scores, conn_ms2 = step4_detectors()
    s4 = pd.read_csv(STEP4 / "all_scores.csv").set_index(["N", "model"])  # today's method
    win =((P["ts"] - P["ts"].min()) // WINDOW_S).astype(np.int64)
    conn, label, unc = P["conn"], L["label"], L["uncertain"]
    test = is_test[conn]
    n_windows = int(win.max()) + 1
    wt = window_truth(win, conn, label, unc, is_test)   # the same windows as step 4

    # the same test connections as step 4 (uncertain / unknown connections left out)
    cg = pd.DataFrame({"conn": conn, "y": label, "unc": unc}).groupby("conn")
    truth = pd.DataFrame({"y": cg["y"].max(), "unc": cg["unc"].max()})
    truth = truth[(truth.unc == 0) & (truth.y >= 0)]
    truth = truth[is_test[truth.index]]
    say("  test connections: " + ", ".join(f"{NAMES[c]} {int((truth.y == c).sum()):,}"
                                           for c in range(4)))
    say("  a connection is CAUGHT if any record its packets went into is called an attack;")
    say("  it VANISHES only if it is in no record (cannot happen: every packet is added)")
    say()

    rows = []
    for r in budget.itertuples():
        T = tables[r.S]
        H, y, *_ = built[(r.S, "train")]
        ok = y >= 0
        two = r.record == "18B"
        X_train, y_train = features(H[ok], T, two), y[ok]
        Ht, yt, *_ = built[(r.S, "test")]
        X_test = features(Ht, T, two)       # the collector scores EVERY record it gets
        rec_window = built[(r.S, "test")][3]  # which 5-s window each test record is from
        okt = yt >= 0                       # record scores only where a label exists
        # which record each test packet went into -> which connections each record holds
        m = test
        slot = (crc[conn[m]] % r.S).astype(np.int64)
        rec_of_packet = slot_counts(win[m], slot, kind[m], label[m], unc[m], r.S)[5]
        conn_test = conn[m]
        in_any = np.zeros(len(is_test), bool)
        in_any[conn_test] = True
        say(f"--- {r.record} record | N = {r.N}  ->  S = {r.S} slots: train {ok.sum():,} records, "
            f"test {len(yt):,} records")
        for name, model in make_models().items():
            t0 = time.time()
            fit(name, model, X_train, y_train)
            pred = model.predict(X_test)
            p, rc, f, _ = precision_recall_fscore_support(yt[okt], pred[okt],
                                                          labels=[0, 1, 2, 3], zero_division=0)
            flagged = np.zeros(len(is_test), bool)
            flagged[conn_test[pred[rec_of_packet] != 0]] = True
            row = {"record": r.record, "N": r.N, "S": r.S, "model": name, "macro_f1": f.mean(),
                   "train_records": int(ok.sum()), "test_records": int(okt.sum())}
            for c in range(4):
                row[f"{NAMES[c]}_precision"], row[f"{NAMES[c]}_recall"], \
                    row[f"{NAMES[c]}_f1"] = p[c], rc[c], f[c]
                ks = truth.index[truth.y == c].to_numpy()
                if c == 0:
                    row["BENIGN_false_alarm_conn"] = flagged[ks].mean()
                else:
                    row[f"{NAMES[c]}_vanished_conn"] = 1 - in_any[ks].mean()
                    row[f"{NAMES[c]}_caught_conn"] = flagged[ks].mean()
            # FIX 1: same false alarms as step 4. Each connection's score = how sure the
            # detector is that its slot holds an attack (highest over its records).
            # Raise the alarm bar until our false alarms are not above step 4's.
            rec_score = 1 - model.predict_proba(X_test)[:, list(model.classes_).index(0)]
            conn_score = np.zeros(len(is_test))
            np.maximum.at(conn_score, conn_test, rec_score[rec_of_packet])
            target = float(s4.loc[(r.N, name), "BENIGN_false_alarm_conn"])
            normal = np.sort(conn_score[truth.index[truth.y == 0].to_numpy()])[::-1]
            bar = normal[min(int(target * len(normal)), len(normal) - 1)]
            row["matched_bar"] = bar
            row["matched_false_alarm_conn"] = (normal > bar).mean()
            for c in [1, 2, 3]:
                ks = truth.index[truth.y == c].to_numpy()
                row[f"{NAMES[c]}_caught_matched"] = (conn_score[ks] > bar).mean()
            # IDEA B: window level, at the normal bar and at step 4's window false alarms
            conn_ms2(row, truth, flagged, conn_score)          # the 5 MS2 metrics
            step4_window_scores(row, wt, rec_window, pred, n_windows, rec_score)
            win_score = np.zeros(n_windows)
            np.maximum.at(win_score, rec_window, rec_score)
            target = float(s4.loc[(r.N, name), "win_false_alarm"])
            normal_w = np.sort(win_score[wt.index[wt.normal]])[::-1]
            bar_w = normal_w[min(int(target * len(normal_w)), len(normal_w) - 1)]
            row["win_matched_bar"] = bar_w
            row["win_matched_false_alarm"] = (normal_w > bar_w).mean()
            for a in ["attack", "Bot", "PortScan", "DDoS"]:
                row[f"win_detect_{a}_matched"] = (win_score[wt.index[wt[a]]] > bar_w).mean()
            rows.append(row)
            say(f"    {name:12s} macro F1 {f.mean():.3f} | F1 "
                + " ".join(f"{NAMES[c]} {f[c]:.3f}" for c in range(4))
                + f" | caught conns: Bot {row['Bot_caught_conn']:.1%} "
                f"PortScan {row['PortScan_caught_conn']:.1%} DDoS {row['DDoS_caught_conn']:.1%}"
                f" | false alarms {row['BENIGN_false_alarm_conn']:.2%} "
                f"({time.time() - t0:.0f} s)")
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
        say("    vanished attack conns: " + ", ".join(
            f"{NAMES[c]} {rows[-1][f'{NAMES[c]}_vanished_conn']:.1%}" for c in [1, 2, 3]))
        say()

    say("FIX 1: SAME FALSE ALARMS AS TODAY'S METHOD (alarm bar raised until they match)")
    say("  the bar is read off the test connections, like reading one point of a curve;")
    say("  MS4 will pick it on held-out training data instead")
    say()
    say(f"  {'rec':>3} {'N':>5} {'model':12s} | {'false alarms':>12} | {'bar':>5} | "
        f"{'caught: Bot':>16} {'PortScan':>16} {'DDoS':>16}   (today -> ours)")
    for row in rows:
        t4 = s4.loc[(row["N"], row["model"])]
        say(f"  {row['record']:>3} {row['N']:>5} {row['model']:12s} | {t4.BENIGN_false_alarm_conn:5.1%} /"
            f"{row['matched_false_alarm_conn']:5.1%} | {row['matched_bar']:5.2f} | "
            + " ".join(f"{t4[f'{a}_caught_conn']:7.1%} ->{row[f'{a}_caught_matched']:6.1%}"
                       for a in ["Bot", "PortScan", "DDoS"]))
    say()

    say("IDEA B: WINDOW LEVEL - 'is the network under attack in these 5 s?'")
    say(f"  windows: normal {int(wt.normal.sum()):,}, attack {int(wt.attack.sum()):,} "
        f"(Bot {int(wt.Bot.sum())}, PortScan {int(wt.PortScan.sum())}, DDoS {int(wt.DDoS.sum())})")
    say("  same false alarms: our bar raised until normal windows flagged <= today's")
    say()
    say(f"  {'rec':>3} {'N':>5} {'model':12s} | {'normal flagged':>14} | "
        f"{'attack windows flagged: all':>27} {'Bot':>15} {'PortScan':>15} {'DDoS':>15}"
        "   (today -> ours)")
    for row in rows:
        t4 = s4.loc[(row["N"], row["model"])]
        say(f"  {row['record']:>3} {row['N']:>5} {row['model']:12s} | "
            f"{t4.win_false_alarm:5.1%} /{row['win_matched_false_alarm']:5.1%} | "
            f"{t4.win_detect_attack:18.1%} ->{row['win_detect_attack_matched']:6.1%} "
            + " ".join(f"{t4[f'win_detect_{a}']:6.1%} ->{row[f'win_detect_{a}_matched']:6.1%}"
                       for a in ["Bot", "PortScan", "DDoS"]))
    say()

    say("MS2 METRICS (Random Forest, attack vs normal, normal alarm bar; AUPRC needs no bar)")
    say("  today = 1-in-N sampling | ours 49B / ours 18B = same bytes per 5 s")
    for level, title in [("conn", "per CONNECTION ('which connection is attacking?')"),
                         ("win", "per 5-s WINDOW ('is the network under attack now?')")]:
        say(f"  {title}")
        say(f"    {'N':>5} {'method':8s} | {'recall':>6} {'precision':>9} {'F1':>6} "
            f"{'false alarm':>11} {'AUPRC':>6}")
        for N in sorted({row["N"] for row in rows}):
            t4 = s4.loc[(N, "RandomForest")]
            ours = [row for row in rows if row["N"] == N and row["model"] == "RandomForest"]
            for method, src in [("today", t4)] + [(f"ours {o['record']}", o) for o in ours]:
                say(f"    {N:>5} {method:8s} | {src[f'{level}_recall']:6.3f} "
                    f"{src[f'{level}_precision']:9.3f} {src[f'{level}_f1']:6.3f} "
                    f"{src[f'{level}_false_alarm']:11.3f} {src[f'{level}_auprc']:6.3f}")
        say()
    return pd.DataFrame(rows)


def main():
    t_start = time.time()
    P = np.load(PROC / "packets.npz")
    L = np.load(PROC / "labels.npz")
    is_test = np.load(PROC / "split.npz")["is_test"]
    budget = slot_budget()
    crc = connection_crc(P)
    part1(P, L, crc, budget)
    kind = packet_kind(P)
    kinds_table = part2(L, kind)
    table, built = part34(P, L, crc, kind, budget, is_test)
    tables, tables_csv, train_log = part5(budget, built)
    scores = part6(P, L, crc, kind, budget, built, tables, is_test)
    say(f"total {time.time() - t_start:.0f} s")

    RESULTS.mkdir(parents=True, exist_ok=True)
    budget.to_csv(RESULTS / "slot_budget.csv", index=False)
    kinds_table.to_csv(RESULTS / "kinds_per_class.csv", index=False)
    tables_csv.round(4).to_csv(RESULTS / "code_tables.csv", index=False)
    train_log.to_csv(RESULTS / "training_log.csv", index=False)
    scores.to_csv(RESULTS / "all_scores.csv", index=False)
    (RESULTS / "summary.txt").write_text("\n".join(lines) + "\n")
    print(f"saved: {RESULTS}/slot_budget.csv, kinds_per_class.csv, code_tables.csv, "
          "training_log.csv, all_scores.csv, summary.txt")


if __name__ == "__main__":
    main()
