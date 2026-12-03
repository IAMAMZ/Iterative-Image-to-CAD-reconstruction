# Box first, relief once the box is high? (offline, pair benchmark)

(fixed depth sizes, rebox.csv; relief from programs.csv, lightest search). 1) by bucket of the pair's LOWER box score: how often box and relief each order the pair right;

## 1. Who is right, by the pair's lower box score

| lower box score of the pair | pairs (8 loop parts) | box right | relief right | pairs (42 other parts) | box right | relief right |
|---|---|---|---|---|---|---|
| 0.00-0.60 | 2832 | 93% | 68% | 32 | 77% | 59% |
| 0.60-0.70 | 1275 | 89% | 59% | 37 | 70% | 59% |
| 0.70-0.80 | 1188 | 81% | 54% | 51 | 68% | 59% |
| 0.80-0.85 | 593 | 81% | 49% | 36 | 75% | 81% |
| 0.85-0.90 | 714 | 63% | 64% | 21 | 67% | 57% |
| 0.90-0.95 | 609 | 54% | 58% | 17 | 71% | 41% |
| 0.95-1.00 | 82 | 65% | 62% | 2 | 50% | 50% |

## 2. The threshold rule, pair accuracy (mean over parts); T = 2 means box only

| T | margin 0 (8 loop) | margin 0 (42 other) | margin 0.03 (8 loop) | margin 0.03 (42 other) |
|---|---|---|---|---|
| 0.7 | 76.2% | 63.2% | 76.8% | 62.4% |
| 0.75 | 79.4% | 63.9% | 79.8% | 61.9% |
| 0.8 | 80.5% | 66.9% | 80.7% | 64.5% |
| 0.85 | 82.6% | 67.5% | 82.7% | 65.1% |
| 0.9 | 81.9% | 68.8% | 82.1% | 66.1% |
| 0.95 | 81.5% | 72.4% | 82.0% | 67.0% |
| 2 | 81.5% | 72.4% | 82.0% | 67.0% |

Leave-one-part-out on the 8 loop parts (T, margin chosen on the other 7):

| held-out part | chosen T | margin | rule | box only (+relief within 0.03, the live judge) |
|---|---|---|---|---|
| 00015400 | 0.85 | 0.03 | 85% | 86% |
| 00016307 | 0.85 | 0 | 73% | 75% |
| 00017284 | 0.85 | 0 | 86% | 88% |
| 00020942 | 0.85 | 0.03 | 96% | 96% |
| 00050635 | 0.85 | 0.03 | 96% | 97% |
| 00051954 | 0.85 | 0.03 | 70% | 78% |
| 00094071 | 0.95 | 0.03 | 53% | 53% |
| 00103629 | 0.85 | 0.03 | 84% | 84% |
| **mean** | | | **80.2%** | **82.0%** |
