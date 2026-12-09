# Learned Packet Encoding: experiment (MS3)

Youssef Araby, Rodaina Hebishy, Nile University

Goal for MS3: on one day of CIC-IDS2017, compare
1-in-N sampling (N = 10, 100, 1000) with our learned packet encoding
at the same report size.

## Steps (one file each, run in order)

| # | File | What it does |
|---|------|--------------|
| 0 | setup | Python environment + packages (`requirements.txt`) |
| 1 | `01_get_data.py` | Get one day of CIC-IDS2017: packets (pcap) + labels |
| 2 | `02_parse_packets.py` | pcap → table: time, sender, receiver, size, flag |
| 3 | `03_label.py` | Join packets with labels → attack / normal per connection |
| 4 | `04_sampling_baseline.py` | 1-in-N sampling → NetFlow-style counters → Random Forest |
| 5 | `05_encoding.py` | Ours: hash → kind → look up → running sum; train table + detector |
| 6 | `06_results.py` | Results table + graph |

## Folders

- `data/raw/`: downloaded dataset files (large, never edited)
- `data/processed/`: tables our scripts produce
- `results/`: one folder per step + `ms3_first_results/` (tables and figures for the report); see `results/README.md`

## Setup (step 0), in the VS Code terminal

```
cd experiment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Mac only, for XGBoost: brew install libomp
```
