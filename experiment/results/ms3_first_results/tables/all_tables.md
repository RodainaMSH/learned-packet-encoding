# MS3 first results: today's method (1-in-N sampling) vs ours (learned encoding)

Same report size per 5 s for every method. Main detector: Random Forest.
Metrics as promised in MS2: recall, precision, F1, false-alarm rate, AUPRC.

## Table 1. What the router sends every 5 s (same bytes for all methods)

| N | Today: records | Today: bytes | Ours 49 B: slots | Ours 49 B: bytes | Ours 18 B: slots | Ours 18 B: bytes |
|---|---|---|---|---|---|---|
| 1 | 170 | 7,665 B | 156 | 7,644 B | 425 | 7,650 B |
| 10 | 53 | 2,378 B | 49 | 2,401 B | 132 | 2,376 B |
| 100 | 8 | 372 B | 8 | 392 B | 20 | 360 B |
| 1000 | 1 | 46 B | 1 | 49 B | 2 | 36 B |

## Table 2. MS2 metrics per connection: 'which connection is attacking?' (Random Forest)

| N | Method | Recall | Precision | F1 | False-alarm rate | AUPRC |
|---|---|---|---|---|---|---|
| 1 | Today (1-in-N sampling) | 0.999 | 0.979 | 0.989 | 0.021 | 0.997 |
| 1 | Ours, 49 B record | 0.995 | 0.884 | 0.936 | 0.128 | 0.955 |
| 1 | Ours, 18 B record | 0.998 | 0.899 | 0.946 | 0.109 | 0.964 |
| 10 | Today (1-in-N sampling) | 0.280 | 0.671 | 0.395 | 0.134 | 0.613 |
| 10 | Ours, 49 B record | 0.992 | 0.893 | 0.940 | 0.116 | 0.935 |
| 10 | Ours, 18 B record | 0.995 | 0.882 | 0.935 | 0.130 | 0.948 |
| 100 | Today (1-in-N sampling) | 0.046 | 0.573 | 0.085 | 0.034 | 0.510 |
| 100 | Ours, 49 B record | 0.988 | 0.881 | 0.931 | 0.131 | 0.952 |
| 100 | Ours, 18 B record | 0.989 | 0.890 | 0.937 | 0.120 | 0.932 |
| 1000 | Today (1-in-N sampling) | 0.005 | 0.371 | 0.009 | 0.008 | 0.495 |
| 1000 | Ours, 49 B record | 0.988 | 0.752 | 0.854 | 0.318 | 0.959 |
| 1000 | Ours, 18 B record | 0.989 | 0.829 | 0.902 | 0.199 | 0.953 |

## Table 3. MS2 metrics per 5-s window: 'is the network under attack now?' (Random Forest)

| N | Method | Recall | Precision | F1 | False-alarm rate | AUPRC |
|---|---|---|---|---|---|---|
| 1 | Today (1-in-N sampling) | 0.924 | 0.599 | 0.727 | 0.085 | 0.817 |
| 1 | Ours, 49 B record | 0.974 | 0.300 | 0.459 | 0.313 | 0.832 |
| 1 | Ours, 18 B record | 0.984 | 0.286 | 0.443 | 0.338 | 0.864 |
| 10 | Today (1-in-N sampling) | 0.871 | 0.175 | 0.291 | 0.565 | 0.503 |
| 10 | Ours, 49 B record | 0.922 | 0.526 | 0.670 | 0.114 | 0.847 |
| 10 | Ours, 18 B record | 0.976 | 0.305 | 0.464 | 0.307 | 0.831 |
| 100 | Today (1-in-N sampling) | 0.609 | 0.274 | 0.378 | 0.222 | 0.515 |
| 100 | Ours, 49 B record | 0.760 | 0.577 | 0.656 | 0.077 | 0.706 |
| 100 | Ours, 18 B record | 0.850 | 0.569 | 0.682 | 0.089 | 0.802 |
| 1000 | Today (1-in-N sampling) | 0.350 | 0.418 | 0.381 | 0.067 | 0.341 |
| 1000 | Ours, 49 B record | 0.575 | 0.544 | 0.559 | 0.066 | 0.639 |
| 1000 | Ours, 18 B record | 0.624 | 0.537 | 0.577 | 0.074 | 0.636 |

## Table 4. Attack connections: vanished (never seen) and caught (Random Forest)

| N | Method | Bot vanished | Bot caught | PortScan vanished | PortScan caught | DDoS vanished | DDoS caught |
|---|---|---|---|---|---|---|---|
| 1 | Today (1-in-N sampling) | 0.0% | 89.5% | 0.0% | 100.0% | 0.0% | 100.0% |
| 1 | Ours, 49 B record | 0.0% | 96.6% | 0.0% | 99.4% | 0.0% | 99.8% |
| 1 | Ours, 18 B record | 0.0% | 98.9% | 0.0% | 99.8% | 0.0% | 99.9% |
| 10 | Today (1-in-N sampling) | 40.8% | 49.3% | 80.9% | 19.0% | 20.7% | 77.7% |
| 10 | Ours, 49 B record | 0.0% | 83.9% | 0.0% | 99.2% | 0.0% | 99.5% |
| 10 | Ours, 18 B record | 0.0% | 93.8% | 0.0% | 99.5% | 0.0% | 99.7% |
| 100 | Today (1-in-N sampling) | 88.7% | 10.8% | 97.9% | 2.1% | 80.6% | 18.4% |
| 100 | Ours, 49 B record | 0.0% | 58.6% | 0.0% | 99.1% | 0.0% | 99.3% |
| 100 | Ours, 18 B record | 0.0% | 70.0% | 0.0% | 99.0% | 0.0% | 99.5% |
| 1000 | Today (1-in-N sampling) | 99.4% | 0.6% | 99.8% | 0.2% | 98.1% | 1.9% |
| 1000 | Ours, 49 B record | 0.0% | 33.7% | 0.0% | 99.3% | 0.0% | 99.2% |
| 1000 | Ours, 18 B record | 0.0% | 39.1% | 0.0% | 99.5% | 0.0% | 97.8% |

## Table 5. AUPRC for all 3 detectors (they tell the same story)

| Level | Detector | N=1 today | N=1 ours 49 B | N=10 today | N=10 ours 49 B | N=100 today | N=100 ours 49 B | N=1000 today | N=1000 ours 49 B |
|---|---|---|---|---|---|---|---|---|---|
| connection | Random Forest | 0.997 | 0.955 | 0.613 | 0.935 | 0.510 | 0.952 | 0.495 | 0.959 |
| connection | Gradient Boosting | 0.999 | 0.977 | 0.615 | 0.969 | 0.510 | 0.955 | 0.495 | 0.923 |
| connection | Neural network | 0.994 | 0.975 | 0.606 | 0.971 | 0.507 | 0.870 | 0.495 | 0.958 |
| window | Random Forest | 0.817 | 0.832 | 0.503 | 0.847 | 0.515 | 0.706 | 0.341 | 0.639 |
| window | Gradient Boosting | 0.951 | 0.871 | 0.547 | 0.853 | 0.526 | 0.783 | 0.339 | 0.658 |
| window | Neural network | 0.933 | 0.760 | 0.589 | 0.787 | 0.511 | 0.740 | 0.316 | 0.650 |

## Table 6. Same false alarms: our alarm bar raised until ours = today's, then who catches more? (Random Forest; bar read off the test data)

| N | Method | False alarms (conn, today = ours) | Bot caught: today -> ours | PortScan caught: today -> ours | DDoS caught: today -> ours | Attack windows flagged (same window false alarms): today -> ours |
|---|---|---|---|---|---|---|
| 1 | Ours, 49 B record | 2.1% | 89.5% -> 0.0% | 100.0% -> 0.0% | 100.0% -> 0.0% | 92.4% -> 94.0% |
| 1 | Ours, 18 B record | 2.1% | 89.5% -> 52.1% | 100.0% -> 45.2% | 100.0% -> 64.9% | 92.4% -> 96.6% |
| 10 | Ours, 49 B record | 13.4% | 49.3% -> 87.0% | 19.0% -> 99.7% | 77.7% -> 99.8% | 87.1% -> 99.4% |
| 10 | Ours, 18 B record | 13.4% | 49.3% -> 94.1% | 19.0% -> 99.6% | 77.7% -> 99.8% | 87.1% -> 98.2% |
| 100 | Ours, 49 B record | 3.4% | 10.8% -> 27.2% | 2.1% -> 86.1% | 18.4% -> 27.8% | 60.9% -> 91.0% |
| 100 | Ours, 18 B record | 3.4% | 10.8% -> 0.0% | 2.1% -> 0.0% | 18.4% -> 0.0% | 60.9% -> 92.9% |
| 1000 | Ours, 49 B record | 0.8% | 0.6% -> 0.0% | 0.2% -> 0.0% | 1.9% -> 0.0% | 35.0% -> 56.8% |
| 1000 | Ours, 18 B record | 0.8% | 0.6% -> 0.0% | 0.2% -> 0.0% | 1.9% -> 0.0% | 35.0% -> 62.9% |
