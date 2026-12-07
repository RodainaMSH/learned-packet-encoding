"""Step 3: give every packet a label (normal, or which attack).

Inputs : data/processed/packets.npz      (step 2: one row per packet)
         data/raw/labels/Friday-*.csv     (CIC: one row per connection, with its label)
Output : data/processed/labels.npz, in the same row order as packets.npz:
           label      0 BENIGN, 1 Bot, 2 PortScan, 3 DDoS, -1 unknown (no row in the label file)
           uncertain  1 if the label file gives the same connection different labels
                      within the same minute, so we cannot tell which one is right

How a packet finds its label:
  1. Both files describe a connection by WHO: addresses, ports, protocol. We put the
     smaller (address, port) first in both (canonical 5-tuple), so direction does not matter.
  2. Most connections have one label in the file -> all their packets get it.
  3. A few connections (same addresses + ports reused) appear several times with
     different labels -> each packet takes the label of the latest row that started
     before it (time decides).

Label file time: "7/7/2017 3:56" = minute precision, 12-hour clock without AM/PM,
local Canadian time (UTC-3). So: hours 1-7 are afternoon (+12), then +3 h to get UTC.
"""
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
PACKETS = ROOT / "data" / "processed" / "packets.npz"
LABEL_FILES = sorted((ROOT / "data" / "raw" / "labels").glob("Friday-*.csv"))
OUT = ROOT / "data" / "processed" / "labels.npz"
SUMMARY = ROOT / "results" / "step3_labels" / "label_summary.txt"

CLASSES = {"BENIGN": 0, "Bot": 1, "PortScan": 2, "DDoS": 3}
NAMES = {v: k for k, v in CLASSES.items()} | {-1: "unknown"}
DAY_UTC = datetime(2017, 7, 7, tzinfo=timezone.utc).timestamp()
UTC_OFFSET_H = 3  # Canada (New Brunswick) summer time = UTC-3

lines = []


def say(text=""):
    print(text)
    lines.append(text)


def ip_to_int(s):
    p = s.str.split(".", expand=True).astype(np.uint32).to_numpy()
    return (p[:, 0] << 24) | (p[:, 1] << 16) | (p[:, 2] << 8) | p[:, 3]


def canonical(src, sport, dst, dport):
    first = (src < dst) | ((src == dst) & (sport <= dport))
    return (np.where(first, src, dst), np.where(first, sport, dport),
            np.where(first, dst, src), np.where(first, dport, sport))


def load_labels():
    parts = []
    for path in LABEL_FILES:
        df = pd.read_csv(path, encoding="latin-1", low_memory=False)
        df.columns = df.columns.str.strip()
        df = df.dropna(subset=["Label"])
        parts.append(df[["Source IP", "Source Port", "Destination IP", "Destination Port",
                         "Protocol", "Timestamp", "Flow Duration", "Label"]])
    lab = pd.concat(parts, ignore_index=True)
    lab = lab[lab["Protocol"].isin([6, 17])].copy()  # same as step 2: TCP/UDP only

    # time: "7/7/2017 3:56" -> seconds UTC (start of that minute)
    hm = lab["Timestamp"].str.split(" ").str[1].str.split(":", expand=True).astype(int)
    hour = hm[0].where(hm[0] >= 8, hm[0] + 12)       # no AM/PM: 1-7 o'clock = afternoon
    lab["t_start"] = DAY_UTC + (hour + UTC_OFFSET_H) * 3600 + hm[1] * 60

    a, ap, b, bp = canonical(ip_to_int(lab["Source IP"]),
                             lab["Source Port"].astype(np.uint32).to_numpy(),
                             ip_to_int(lab["Destination IP"]),
                             lab["Destination Port"].astype(np.uint32).to_numpy())
    lab["a"], lab["ap"], lab["b"], lab["bp"] = a, ap, b, bp
    lab["p"] = lab["Protocol"].astype(np.uint32)
    lab["y"] = lab["Label"].map(CLASSES).astype(np.int8)
    return lab[["a", "ap", "b", "bp", "p", "t_start", "y"]]


def main():
    t0 = time.time()
    say("STEP 3: label every packet")
    say()
    z = np.load(PACKETS)
    pk = pd.DataFrame({c: z[c] for c in ["ts", "src", "dst", "sport", "dport", "proto", "conn"]})
    n = len(pk)

    # one row per connection (from step 2), with its canonical key
    first = pk.drop_duplicates("conn")
    a, ap, b, bp = canonical(first.src.to_numpy(), first.sport.to_numpy().astype(np.uint32),
                             first.dst.to_numpy(), first.dport.to_numpy().astype(np.uint32))
    conns = pd.DataFrame({"conn": first.conn.to_numpy(), "a": a, "ap": ap, "b": b, "bp": bp,
                          "p": first.proto.to_numpy().astype(np.uint32)})

    lab = load_labels()
    keys = ["a", "ap", "b", "bp", "p"]
    per_key = lab.groupby(keys)["y"].agg(["nunique", "first"]).reset_index()
    conns = conns.merge(per_key, on=keys, how="left")

    label = np.full(n, -1, dtype=np.int8)
    uncertain = np.zeros(n, dtype=np.uint8)

    # case 2: one label for the whole connection
    single = conns[conns["nunique"] == 1].set_index("conn")["first"]
    m = pk["conn"].map(single)
    ok = m.notna().to_numpy()
    label[ok] = m[ok].astype(np.int8).to_numpy()

    # case 3: several labels for the same connection -> time decides
    mixed = conns[conns["nunique"] > 1]
    if len(mixed):
        mk = mixed[["conn"] + keys]
        rows = lab.merge(mk, on=keys)[["conn", "t_start", "y"]]
        # rows in the same minute with different labels -> we cannot tell them apart
        clash = rows.groupby(["conn", "t_start"])["y"].nunique().rename("clash").reset_index()
        rows = rows.drop_duplicates(["conn", "t_start", "y"], keep="last")
        rows = rows.merge(clash, on=["conn", "t_start"]).sort_values("t_start")
        sel = np.flatnonzero(pk["conn"].isin(mixed["conn"]).to_numpy())
        pm = pd.DataFrame({"i": sel, "conn": pk["conn"].to_numpy()[sel],
                           "ts": pk["ts"].to_numpy()[sel]}).sort_values("ts")
        got = pd.merge_asof(pm, rows, left_on="ts", right_on="t_start", by="conn",
                            direction="backward")
        # a packet that came before the first row's minute: take the earliest row
        early = got["y"].isna()
        if early.any():
            firsts = rows.drop_duplicates("conn", keep="first").set_index("conn")
            got.loc[early, "y"] = got.loc[early, "conn"].map(firsts["y"])
            got.loc[early, "clash"] = got.loc[early, "conn"].map(firsts["clash"])
        label[got["i"].to_numpy()] = got["y"].astype(np.int8).to_numpy()
        uncertain[got["i"].to_numpy()] = (got["clash"] > 1).to_numpy()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez(OUT, label=label, uncertain=uncertain)

    # ---------- summary ----------
    say(f"Connections in packets file : {len(conns):,}")
    say(f"  found in the label file   : {conns['nunique'].notna().sum():,} "
        f"({100 * conns['nunique'].notna().mean():.1f}%)")
    say(f"  with one label            : {(conns['nunique'] == 1).sum():,}")
    say(f"  with several labels       : {len(mixed):,} (time decides)")
    say()
    say(f"Packets: {n:,}")
    for y in [0, 1, 2, 3, -1]:
        c = int((label == y).sum())
        say(f"  {NAMES[y]:9s} {c:>10,}  ({100 * c / n:5.2f}%)")
    say(f"  uncertain {int(uncertain.sum()):>10,}  ({100 * uncertain.mean():5.2f}%)  "
        f"(same connection, same minute, different labels)")
    say()
    say("Sanity check: when do attack packets happen? (local time, CIC's schedule in brackets)")
    schedule = {1: "10:02-11:02", 2: "13:55-15:29", 3: "15:56-16:16"}
    local = lambda t: time.strftime("%H:%M", time.gmtime(t - UTC_OFFSET_H * 3600))
    ts = pk["ts"].to_numpy()
    for y in [1, 2, 3]:
        t = ts[label == y]
        say(f"  {NAMES[y]:9s} {local(t.min())} - {local(t.max())}   [{schedule[y]}]")
    say()
    say(f"Saved {OUT.relative_to(ROOT)} in {time.time() - t0:.0f} s")
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text("\n".join(lines) + "\n")
    print(f"saved: {SUMMARY}")


if __name__ == "__main__":
    main()
