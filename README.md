# Beyond 1-in-N: A Learned Packet Encoding for Attack Detection from Router Telemetry

Youssef Araby, Rodaina Hebishy, Nile University

Routers today send a sample of traffic (keep 1 packet in N) to the monitoring system.
We compare this with a learned encoding: every packet is hashed into a few shared
summaries, and the summaries are sent in a report of the same size.
The test uses one day (Friday) of the CIC-IDS2017 dataset.

## What is in this repo

| Folder | What it holds |
|--------|---------------|
| `experiment/` | The implementation: steps 1 to 6 (`01_get_data.py` … `06_results.py`) |
| `experiment/results/` | The results we got (tables, logs, figures), so you can compare with your run |
| `experiment/ms3_paper/` | LaTeX sources of the MS3 paper and the script that makes its figures and tables |
| `experiment/ms3_presentation/` | Scripts that build the MS3 slides, their figures, and the explainer PDF |
| `ms1&ms2/` | LaTeX sources and build scripts from MS1 and MS2 |

Not in the repo: the dataset (about 9 GB), the Python environment, PDFs, slides (.pptx) and zips.

## 1. Set up Python (once)

Python 3.10 or newer. On a Mac, XGBoost also needs the OpenMP library first:

```bash
brew install libomp
```

```bash
cd experiment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Get the dataset (once, by hand)

1. Open the CIC-IDS2017 page: https://www.unb.ca/cic/datasets/ids-2017.html and follow its download link (it asks you to fill in a short form).
2. Download these files and put them in `experiment/data/raw/`:

```
experiment/data/raw/
├── Friday-WorkingHours.pcap        (all packets of Friday, about 8.8 GB)
├── Friday-WorkingHours.md5
├── GeneratedLabelledFlows.zip
├── GeneratedLabelledFlows.md5
└── labels/
    └── Friday-*.csv                (unzip the Friday label files from GeneratedLabelledFlows.zip here)
```

## 3. Run the steps in order (from `experiment/`, with the environment active)

```bash
python 01_get_data.py          # checks the files, counts packets and connections
python 02_parse_packets.py     # pcap -> packet table (data/processed/)
python 03_label.py             # gives every packet its label (normal or attack type)
python 04_sampling_baseline.py # today's method: keep 1 in N, then 3 detectors (Random Forest, XGBoost, neural network)
python 05_encoding.py          # our method: learned encoding, then 3 detectors
python 06_results.py           # tables and figures in results/ms3_first_results/
```

Each step writes its output to `experiment/results/stepX_.../`.
The results already in the repo are from our run, so you can check that yours match
(the random split uses seed 42).

## 4. Rebuild the paper and slides (optional)

- Paper figures and tables: `cd experiment/ms3_paper && python make_paper_assets.py`, then compile `main.tex` (Overleaf or `tectonic main.tex`).
- Slide figures: `cd experiment/ms3_presentation && python make_deck_figures.py`.
- Slides: `npm install pptxgenjs@3`, then `node build_deck_ms3.js`.
