"""Helper: turn the .npz files (raw numbers) into a readable table you can open in VS Code.

Writes results/step2_packets/sample_packets_readable.csv:
  the first 20 packets of the day + the first 10 packets of each attack,
  with addresses as text, flags as names, times as clock time, and the label as a word.
Run: .venv/bin/python peek_data.py
"""
import ipaddress
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
P = np.load(ROOT / "data" / "processed" / "packets.npz")
L = np.load(ROOT / "data" / "processed" / "labels.npz")
OUT = ROOT / "results" / "step2_packets" / "sample_packets_readable.csv"

NAMES = {0: "normal", 1: "Bot", 2: "PortScan", 3: "DDoS", -1: "unknown"}
BITS = [(0x02, "SYN"), (0x10, "ACK"), (0x08, "PSH"), (0x01, "FIN"), (0x04, "RST"), (0x20, "URG")]

label = L["label"]
rows = list(range(20))
for y in [1, 2, 3]:
    rows += np.flatnonzero(label == y)[:10].tolist()

ip = lambda x: str(ipaddress.IPv4Address(int(x)))
table = pd.DataFrame({
    "row": rows,
    "time_local": [time.strftime("%H:%M:%S", time.gmtime(P["ts"][i] - 3 * 3600))
                   + f".{int(P['ts'][i] % 1 * 1e6):06d}" for i in rows],
    "src": [ip(P["src"][i]) for i in rows],
    "sport": P["sport"][rows],
    "dst": [ip(P["dst"][i]) for i in rows],
    "dport": P["dport"][rows],
    "proto": ["TCP" if P["proto"][i] == 6 else "UDP" for i in rows],
    "size_bytes": P["size"][rows],
    "flags": ["+".join(n for b, n in BITS if P["flags"][i] & b) or "-" for i in rows],
    "direction": ["A->B" if P["fwd"][i] else "B->A" for i in rows],
    "conn": P["conn"][rows],
    "gap_ms": ["first" if P["gap"][i] < 0 else f"{P['gap'][i] * 1000:.3f}" for i in rows],
    "label": [NAMES[int(label[i])] for i in rows],
    "uncertain": L["uncertain"][rows],
})
OUT.parent.mkdir(parents=True, exist_ok=True)
table.to_csv(OUT, index=False)
print(table.to_string(index=False))
print(f"\nsaved: {OUT}")
