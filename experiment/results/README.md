# Results: what is where

Each step's script writes into its own folder. The MS3 report uses `ms3_first_results/`.

| Folder | Made by | What's inside |
|---|---|---|
| `step1_data/` | `01_get_data.py` | `data_summary.txt`: fingerprints OK, packet and connection counts, attacks |
| `step2_packets/` | `02_parse_packets.py`, `peek_data.py` | `parse_summary.txt`: packets kept/skipped, copies removed · `sample_packets_readable.csv`: example packets with labels |
| `step3_labels/` | `03_label.py` | `label_summary.txt`: packets per class, uncertain, attack times check |
| `step4_sampling/` | `04_sampling_baseline.py` | Today's method (1-in-N sampling). `summary.txt`, `run_log.txt`: readable output · `all_scores.csv`: every score, per N and detector · `report_size.csv`: report bytes per N (budget for step 5) |
| `step5_encoding/` | `05_encoding.py` | Our method (learned encoding). `summary.txt`, `run_log.txt`: readable output, parts 1-6 · `all_scores.csv`: every score, per record size, N and detector · `slot_budget.csv`: slots S per N (same bytes) · `kinds_per_class.csv`: the 18 packet kinds per class · `code_tables.csv`: the learned table (18 kinds x 8 numbers) per S · `training_log.csv`: training error per round |
| `ms3_first_results/tables/` | `06_results.py` | Both methods side by side, MS2 metrics (recall, precision, F1, false-alarm rate, AUPRC). `table1`-`table6` as CSV (open in Excel) · `all_tables.md`: all 6 together · `simple_table_*.csv` + `simple_tables.md`: the easy-to-read tables (Tables A-D) |
| `ms3_first_results/figures/` | `06_results.py` | `simple_fig_all_metrics_random_forest.png`, `simple_fig_all_metrics_xgboost.png`, `simple_fig_all_metrics_neural_network.png`: one per detector, all 5 metrics as bars, today's method on the left, ours on the right; green ▲/▼ under each metric = which way is better |
