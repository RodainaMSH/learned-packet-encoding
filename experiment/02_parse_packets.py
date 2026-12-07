"""Step 2: read every packet and keep only what the encoding needs.

Input : data/raw/Friday-WorkingHours.pcap (pcapng, ~10 million packets)
Output: data/processed/packets.npz, one row per packet:

  WHO (used by the hash to find the slot)
    src, dst        IPv4 addresses (as numbers)
    sport, dport    ports
    proto           6 = TCP, 17 = UDP
    conn            connection number (same for both directions, like the canonical 5-tuple)
    fwd             1 if the packet goes from the connection's first side to the second

  WHAT KIND (used to find the packet's kind -> its 8 numbers)
    size            IP packet length in bytes
    flags           TCP flags (SYN, ACK, FIN, RST, PSH, ...); 0 for UDP
    gap             seconds since the previous packet of the same connection (-1 = first packet)

  WHEN
    ts              time the packet was seen (seconds, UTC)

Skipped (counted in the summary): non-IPv4 (IPv6, ARP, ...), protocols other than
TCP/UDP, IP fragments without ports, packets cut too short to read.

Removed: recording copies. Traffic between two PCs inside the office was saved twice
(once at each PC's switch port). A copy = same connection, direction, size, flags,
IP ID and TCP sequence number as the packet just before it, less than 1 ms later.
A real new packet always has a new sequence number (TCP) or IP ID, so it is kept.
"""
import mmap
import struct
import time
from array import array
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
PCAP = ROOT / "data" / "raw" / "Friday-WorkingHours.pcap"
OUT = ROOT / "data" / "processed" / "packets.npz"
SUMMARY = ROOT / "results" / "step2_packets" / "parse_summary.txt"

FLAG_NAMES = {0x02: "SYN", 0x10: "ACK", 0x01: "FIN", 0x04: "RST", 0x08: "PSH", 0x20: "URG"}

lines = []


def say(text=""):
    print(text)
    lines.append(text)


def tsresol(options):
    """Time unit of an interface (pcapng option 9); default microseconds."""
    i = 0
    while i + 4 <= len(options):
        code, length = struct.unpack_from("<HH", options, i)
        if code == 0:
            break
        if code == 9 and length >= 1:
            v = options[i + 4]
            return 2.0 ** -(v & 0x7F) if v & 0x80 else 10.0 ** -v
        i += 4 + ((length + 3) & ~3)
    return 1e-6


def parse(path):
    # columns, filled packet by packet (array = compact list of numbers)
    ts, src, dst = array("d"), array("I"), array("I")
    sport, dport, size = array("H"), array("H"), array("H")
    proto, flags = array("B"), array("B")
    ipid, seq = array("H"), array("I")      # only used to find recording copies
    skipped = {"not IPv4": 0, "not TCP/UDP": 0, "IP fragment": 0, "too short": 0}
    units = []
    seen = 0

    u32, u16be = struct.Struct("<I"), struct.Struct(">H")
    with open(path, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        pos, end = 0, len(m)
        assert m[0:4] == b"\x0a\x0d\x0d\x0a", "expected a pcapng file"
        t0 = time.time()
        while pos + 8 <= end:
            btype, blen = struct.unpack_from("<II", m, pos)
            if btype == 6:                                   # one packet
                iface, hi, lo, cap = struct.unpack_from("<IIII", m, pos + 8)
                seen += 1
                d = pos + 28                                 # start of the Ethernet frame
                et = u16be.unpack_from(m, d + 12)[0]
                ip = d + 14
                if et == 0x8100:                             # VLAN tag: skip 4 more bytes
                    et = u16be.unpack_from(m, d + 16)[0]
                    ip = d + 18
                if et != 0x0800:
                    skipped["not IPv4"] += 1
                elif cap < (ip - d) + 20:
                    skipped["too short"] += 1
                else:
                    ihl = (m[ip] & 0x0F) * 4
                    p = m[ip + 9]
                    if p != 6 and p != 17:
                        skipped["not TCP/UDP"] += 1
                    elif u16be.unpack_from(m, ip + 6)[0] & 0x1FFF:
                        skipped["IP fragment"] += 1      # later pieces of a split packet: no ports
                    elif cap < (ip - d) + ihl + (14 if p == 6 else 4):
                        skipped["too short"] += 1
                    else:
                        l4 = ip + ihl
                        ts.append(((hi << 32) | lo) * units[iface])
                        src.append(struct.unpack_from(">I", m, ip + 12)[0])
                        dst.append(struct.unpack_from(">I", m, ip + 16)[0])
                        sport.append(u16be.unpack_from(m, l4)[0])
                        dport.append(u16be.unpack_from(m, l4 + 2)[0])
                        size.append(u16be.unpack_from(m, ip + 2)[0])
                        proto.append(p)
                        flags.append(m[l4 + 13] if p == 6 else 0)
                        ipid.append(u16be.unpack_from(m, ip + 4)[0])
                        seq.append(struct.unpack_from(">I", m, l4 + 4)[0] if p == 6 else 0)
                if seen % 1_000_000 == 0:
                    print(f"  ... {seen:,} packets read ({time.time() - t0:.0f} s)")
            elif btype == 1:                                 # interface description
                units.append(tsresol(m[pos + 16:pos + blen - 4]))
            pos += blen

    cols = {
        "ts": np.frombuffer(ts, dtype=np.float64),
        "src": np.frombuffer(src, dtype=np.uint32),
        "dst": np.frombuffer(dst, dtype=np.uint32),
        "sport": np.frombuffer(sport, dtype=np.uint16),
        "dport": np.frombuffer(dport, dtype=np.uint16),
        "proto": np.frombuffer(proto, dtype=np.uint8),
        "size": np.frombuffer(size, dtype=np.uint16),
        "flags": np.frombuffer(flags, dtype=np.uint8),
        "ipid": np.frombuffer(ipid, dtype=np.uint16),
        "seq": np.frombuffer(seq, dtype=np.uint32),
    }
    return pd.DataFrame(cols), seen, skipped


def add_connection_and_gap(df):
    """Connection = canonical 5-tuple: put the smaller (address, port) first,
    so a request and its reply get the same connection number (same slot later)."""
    src_first = (df.src < df.dst) | ((df.src == df.dst) & (df.sport <= df.dport))
    df["fwd"] = src_first.astype(np.uint8)
    a_ip = np.where(src_first, df.src, df.dst)
    b_ip = np.where(src_first, df.dst, df.src)
    a_pt = np.where(src_first, df.sport, df.dport)
    b_pt = np.where(src_first, df.dport, df.sport)
    key = pd.DataFrame({"a": a_ip, "ap": a_pt, "b": b_ip, "bp": b_pt, "p": df.proto})
    df["conn"] = key.groupby(["a", "ap", "b", "bp", "p"], sort=False).ngroup().astype(np.uint32)

    # put packets in time order
    df = df.sort_values("ts", kind="stable", ignore_index=True)

    # remove recording copies: identical to the connection's previous packet, < 1 ms later
    g = df.groupby("conn")
    copy = g["ts"].diff().lt(0.001)
    for col in ["fwd", "size", "flags", "ipid", "seq"]:
        copy &= g[col].shift().eq(df[col])
    net = 0xC0A80A00 >> 8                                   # 192.168.10.x
    inside = ((df.src.to_numpy() >> 8) == net) & ((df.dst.to_numpy() >> 8) == net)
    copies = {"inside <-> inside": int((copy & inside).sum()),
              "with an outside end": int((copy & ~inside).sum())}
    df = df[~copy.to_numpy()].drop(columns=["ipid", "seq"]).reset_index(drop=True)

    # gap = time since the same connection's previous (real) packet
    df["gap"] = df.groupby("conn")["ts"].diff().fillna(-1).astype(np.float32)
    return df, copies


def main():
    t0 = time.time()
    say("STEP 2: parse packets (keep WHO + WHAT KIND + WHEN)")
    say()
    df, seen, skipped = parse(PCAP)
    df, copies = add_connection_and_gap(df)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez(OUT, **{c: df[c].to_numpy() for c in df.columns})

    kept = len(df)
    say(f"Packets in the file : {seen:,}")
    say(f"Packets kept        : {kept:,} ({100 * kept / seen:.1f}%)")
    for reason, c in skipped.items():
        say(f"  skipped, {reason:12s}: {c:,}")
    for where, c in copies.items():
        say(f"  removed, recording copy ({where}): {c:,}")
    say()
    say(f"TCP packets : {(df.proto == 6).sum():,}")
    say(f"UDP packets : {(df.proto == 17).sum():,}")
    say(f"Connections (canonical 5-tuple, both directions together): {df.conn.nunique():,}")
    per_conn = df.groupby("conn").size()
    say(f"Packets per connection: median {per_conn.median():.0f}, "
        f"mean {per_conn.mean():.1f}, max {per_conn.max():,}")
    say()
    say("WHAT KIND, quick look:")
    q = df["size"].quantile([0.1, 0.5, 0.9]).astype(int).tolist()
    say(f"  size (bytes): 10% <= {q[0]}, median {q[1]}, 90% <= {q[2]}")
    g = df.loc[df.gap >= 0, "gap"]
    qg = g.quantile([0.1, 0.5, 0.9]).tolist()
    say(f"  gap (s)     : 10% <= {qg[0]:.6f}, median {qg[1]:.6f}, 90% <= {qg[2]:.3f}")
    tcp = df[df.proto == 6]
    flag_counts = ", ".join(f"{name} {((tcp["flags"] & bit) > 0).mean() * 100:.1f}%"
                            for bit, name in FLAG_NAMES.items())
    say(f"  TCP flags (share of TCP packets): {flag_counts}")
    say()
    say(f"Saved {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.0f} MB) "
        f"in {time.time() - t0:.0f} s")

    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text("\n".join(lines) + "\n")
    print(f"saved: {SUMMARY}")


if __name__ == "__main__":
    main()
