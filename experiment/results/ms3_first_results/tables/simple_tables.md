# Simple results: attacks caught out of 100

Out of 100 = caught / total x 100 (like an exam mark). The average gives Bot, PortScan and DDoS an equal vote. Detector: Random Forest.

## Table A. The result

| Report size (both methods) | Today's method: how | Today's method: attacks caught (out of 100) | Our method: how | Our method: attacks caught (out of 100) |
|---|---|---|---|---|
| 2,378 bytes per 5 s | keeps 1 packet in 10 -> 53 record(s) | 49 | uses ALL packets -> 49 shared summaries | 94 |
| 372 bytes per 5 s | keeps 1 packet in 100 -> 8 record(s) | 10 | uses ALL packets -> 8 shared summaries | 86 |
| 46 bytes per 5 s | keeps 1 packet in 1000 -> 1 record(s) | 1 | uses ALL packets -> 1 shared summary | 77 |

## Table B. How each number is calculated

| Report size | Method | How | Bot: caught of total -> out of 100 | PortScan: caught of total -> out of 100 | DDoS: caught of total -> out of 100 | Average of the 3 (out of 100) |
|---|---|---|---|---|---|---|
| 2,378 bytes per 5 s | Today's method | keeps 1 packet in 10 | 174 of 353 -> 49 | 9,054 of 47,534 -> 19 | 6,517 of 8,387 -> 78 | 49 |
| 2,378 bytes per 5 s | Our method | all packets, 49 shared summaries | 296 of 353 -> 84 | 47,176 of 47,534 -> 99 | 8,346 of 8,387 -> 100 | 94 |
| 372 bytes per 5 s | Today's method | keeps 1 packet in 100 | 38 of 353 -> 11 | 1,005 of 47,534 -> 2 | 1,547 of 8,387 -> 18 | 10 |
| 372 bytes per 5 s | Our method | all packets, 8 shared summaries | 207 of 353 -> 59 | 47,084 of 47,534 -> 99 | 8,326 of 8,387 -> 99 | 86 |
| 46 bytes per 5 s | Today's method | keeps 1 packet in 1000 | 2 of 353 -> 1 | 92 of 47,534 -> 0 | 163 of 8,387 -> 2 | 1 |
| 46 bytes per 5 s | Our method | all packets, 1 shared summary | 119 of 353 -> 34 | 47,187 of 47,534 -> 99 | 8,320 of 8,387 -> 99 | 77 |

## Table C. Precision: when it says 'attack', how often is it right?

Correct out of 100 alarms = real attacks among the alarms / all alarms x 100.

| Report size | Method | How | Alarms raised (said 'attack') | Of these, real attacks | Of these, normal (wrong) | Correct out of 100 alarms |
|---|---|---|---|---|---|---|
| 2,378 bytes per 5 s | Today's method | keeps 1 packet in 10 | 23,458 | 15,745 | 7,713 | 67 |
| 2,378 bytes per 5 s | Our method | all packets, 49 shared summaries | 62,479 | 55,818 | 6,661 | 89 |
| 372 bytes per 5 s | Today's method | keeps 1 packet in 100 | 4,523 | 2,590 | 1,933 | 57 |
| 372 bytes per 5 s | Our method | all packets, 8 shared summaries | 63,155 | 55,617 | 7,538 | 88 |
| 46 bytes per 5 s | Today's method | keeps 1 packet in 1000 | 693 | 257 | 436 | 37 |
| 46 bytes per 5 s | Our method | all packets, 1 shared summary | 73,929 | 55,626 | 18,303 | 75 |

## Table D. All 5 MS2 metrics (out of 100), all 3 detectors

Recall and AUPRC: average of Bot, PortScan, DDoS. Precision: correct alarms out of 100. F1 = 2 x P x R / (P + R). False alarms: normal connections flagged, out of 100 (lower is better).

| Detector | Method | How | Report size | Recall | Precision | F1 | False alarms | AUPRC |
|---|---|---|---|---|---|---|---|---|
| Random Forest | Today's method | keeps 1 packet in 10 | 2,378 bytes | 49 | 67 | 56 | 13 | 40 |
| Random Forest | Today's method | keeps 1 packet in 100 | 372 bytes | 10 | 57 | 18 | 3 | 23 |
| Random Forest | Today's method | keeps 1 packet in 1000 | 46 bytes | 1 | 37 | 2 | 1 | 20 |
| Random Forest | Our method | all packets, 49 shared summaries | 2,401 bytes | 94 | 89 | 92 | 12 | 55 |
| Random Forest | Our method | all packets, 8 shared summaries | 392 bytes | 86 | 88 | 87 | 13 | 52 |
| Random Forest | Our method | all packets, 1 shared summary | 49 bytes | 77 | 75 | 76 | 32 | 50 |
| Gradient Boosting | Today's method | keeps 1 packet in 10 | 2,378 bytes | 52 | 64 | 57 | 16 | 38 |
| Gradient Boosting | Today's method | keeps 1 packet in 100 | 372 bytes | 10 | 56 | 18 | 4 | 23 |
| Gradient Boosting | Today's method | keeps 1 packet in 1000 | 46 bytes | 1 | 37 | 2 | 1 | 20 |
| Gradient Boosting | Our method | all packets, 49 shared summaries | 2,401 bytes | 98 | 83 | 90 | 20 | 55 |
| Gradient Boosting | Our method | all packets, 8 shared summaries | 392 bytes | 93 | 71 | 80 | 40 | 54 |
| Gradient Boosting | Our method | all packets, 1 shared summary | 49 bytes | 77 | 75 | 76 | 33 | 51 |
| Neural network | Today's method | keeps 1 packet in 10 | 2,378 bytes | 52 | 58 | 55 | 20 | 37 |
| Neural network | Today's method | keeps 1 packet in 100 | 372 bytes | 10 | 47 | 16 | 5 | 23 |
| Neural network | Today's method | keeps 1 packet in 1000 | 46 bytes | 1 | 28 | 2 | 1 | 20 |
| Neural network | Our method | all packets, 49 shared summaries | 2,401 bytes | 99 | 76 | 86 | 31 | 54 |
| Neural network | Our method | all packets, 8 shared summaries | 392 bytes | 97 | 62 | 75 | 61 | 54 |
| Neural network | Our method | all packets, 1 shared summary | 49 bytes | 89 | 59 | 71 | 67 | 50 |
