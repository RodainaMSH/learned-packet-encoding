"""Step 1: check the downloaded data and describe it.

Inputs (in data/raw/):
  Friday-WorkingHours.pcap        every packet of Friday 7 July 2017 (~8.8 GB, pcapng format)
  Friday-WorkingHours.md5         its published fingerprint
  GeneratedLabelledFlows.zip/.md5 the labels zip and its fingerprint
  labels/Friday-*.csv             one row per connection, with its label

What it does:
  1. checks both fingerprints (file arrived complete, not corrupted)
  2. counts the packets in the pcap and finds its first/last time
  3. counts the connections and the attacks in the label files
  4. saves the summary to results/step1_data/data_summary.txt (used in the MS3 report)
"""
import hashlib
import struct
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
RESULTS = ROOT / "results" / "step1_data"
PCAP = RAW / "Friday-WorkingHours.pcap"
ZIP = RAW / "GeneratedLabelledFlows.zip"
LABEL_FILES = sorted((RAW / "labels").glob("Friday-*.csv"))

lines = []  # everything we print also goes into the summary file


def say(text=""):
    print(text)
    lines.append(text)


# ---------- 1. fingerprints ----------
def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check_fingerprint(path, md5_file):
    expected = md5_file.read_text().split()[0].lower()
    got = md5_of(path)
    ok = "OK" if got == expected else "MISMATCH"
    say(f"  {path.name:32s} {got}  {ok}")
    return got == expected


# ---------- 2. pcap: count packets without decoding them ----------
def _tsresol(options, endian):
    """Time unit of an interface (option 9 'if_tsresol'); default = microseconds."""
    i = 0
    while i + 4 <= len(options):
        code, length = struct.unpack(endian + "HH", options[i:i + 4])
        if code == 0:
            break
        if code == 9 and length >= 1:
            v = options[i + 4]
            return 2.0 ** -(v & 0x7F) if v & 0x80 else 10.0 ** -v
        i += 4 + ((length + 3) & ~3)  # options are padded to 4 bytes
    return 1e-6


def scan_pcap(path):
    """The file is pcapng: a list of blocks, each = type (4 B), length (4 B), body, length.
    Block 0x0A0D0D0A = section header, 1 = interface (link type, time unit),
    6 = one packet (interface, time high/low, saved length, real length, bytes).
    We only read each block's first bytes and jump to the next block, so this is fast."""
    n, total_bytes, first_ts, last_ts = 0, 0, None, None
    link_types, units = [], []
    endian = "<"
    with open(path, "rb") as f:
        while True:
            head = f.read(8)
            if len(head) < 8:
                break
            if head[:4] == b"\x0a\x0d\x0d\x0a":          # section header
                bom = f.read(4)
                endian = "<" if bom == b"\x4d\x3c\x2b\x1a" else ">"
                blen = struct.unpack(endian + "I", head[4:8])[0]
                f.seek(blen - 12, 1)
                continue
            btype, blen = struct.unpack(endian + "II", head)
            if btype == 6:                                # one packet
                iface, hi, lo, saved, real = struct.unpack(endian + "IIIII", f.read(20))
                ts = ((hi << 32) | lo) * units[iface]
                if first_ts is None:
                    first_ts = ts
                last_ts = ts
                n += 1
                total_bytes += real
                f.seek(blen - 28, 1)
            elif btype == 1:                              # interface description
                body = f.read(blen - 8)
                link_types.append(struct.unpack(endian + "H", body[:2])[0])
                units.append(_tsresol(body[8:-4], endian))
            else:                                         # statistics, names, ...: skip
                f.seek(blen - 8, 1)
    return n, total_bytes, first_ts, last_ts, link_types


# ---------- 3. labels ----------
def read_labels(path):
    df = pd.read_csv(path, encoding="latin-1", low_memory=False)
    df.columns = df.columns.str.strip()  # the CSV headers start with spaces
    df = df.dropna(subset=["Label"])     # some files end with empty rows
    return df


def main():
    t0 = time.time()
    say("STEP 1: data check (CIC-IDS2017, Friday 7 July 2017)")
    say()

    say("1) Fingerprints (MD5) vs the ones CIC published")
    ok1 = check_fingerprint(PCAP, RAW / "Friday-WorkingHours.md5")
    ok2 = check_fingerprint(ZIP, RAW / "GeneratedLabelledFlows.md5")
    say(f"  -> {'both files are complete' if ok1 and ok2 else 'PROBLEM: download again'}")
    say()

    say("2) Packets file (pcap)")
    n, nbytes, t_first, t_last, link = scan_pcap(PCAP)
    fmt = lambda t: time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(t))
    say(f"  packets      : {n:,}")
    say(f"  traffic      : {nbytes / 1e9:.2f} GB on the wire")
    say(f"  first packet : {fmt(t_first)}")
    say(f"  last packet  : {fmt(t_last)}")
    say(f"  duration     : {(t_last - t_first) / 3600:.2f} hours")
    say(f"  format       : pcapng, link type {", ".join(map(str, link))} (1 = Ethernet)")
    say()

    say("3) Labels file (one row per connection)")
    all_labels = []
    for path in LABEL_FILES:
        df = read_labels(path)
        counts = df["Label"].value_counts()
        part = path.name.replace(".pcap_ISCX.csv", "")
        say(f"  {part}: {len(df):,} connections")
        for label, c in counts.items():
            say(f"      {label:10s} {c:>9,}")
        all_labels.append(df[["Source IP", "Destination IP", "Timestamp", "Label"]])
    lab = pd.concat(all_labels, ignore_index=True)
    say()
    say(f"  Whole Friday: {len(lab):,} connections")
    total = lab["Label"].value_counts()
    for label, c in total.items():
        say(f"      {label:10s} {c:>9,}  ({100 * c / len(lab):5.1f}%)")
    say()

    # who attacks whom (attackers appear as 172.16.0.1 because of NAT)
    attacks = lab[lab["Label"] != "BENIGN"]
    say("  Attack connections: top source -> destination pairs")
    pairs = attacks.groupby(["Label", "Source IP", "Destination IP"]).size()
    for (label, s, d), c in pairs.sort_values(ascending=False).head(8).items():
        say(f"      {label:10s} {s:>15s} -> {d:15s} {c:>8,}")
    say()
    say(f"(done in {time.time() - t0:.0f} s)")

    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "data_summary.txt").write_text("\n".join(lines) + "\n")
    print(f"\nsaved: {RESULTS / 'data_summary.txt'}")


if __name__ == "__main__":
    main()
