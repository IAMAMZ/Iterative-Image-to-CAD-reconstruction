# Depth-box judge: old sizes (2 % trim) vs fixed sizes (no trim), and with the true shape added

The depth-box judge with the fixed depth sizes (no 2 % trim; results/depth_box/tune.md) on the pair benchmark, and with each part's TRUE shape added as a program (aln = 1), so the judge must also rank the truth above every program - the case the live loop hit (near-perfect one-shots of thin plates were judged worse than thinner edits; results/dbjudge/README.md).

Pair accuracy as in README.md (decisive pairs, |aln gap| > 0.02, mean over parts).

| parts | programs | old sizes | fixed sizes | old, + true shape | fixed, + true shape |
|---|---|---|---|---|---|
| 8 loop parts | 365 | 76.1% (7293 pairs) | 81.4% (7293 pairs) | 75.6% (7658 pairs) | 81.2% (7658 pairs) |
| 42 one-shot-only parts | 164 | 50.8% (196 pairs) | 71.6% (196 pairs) | 43.4% (355 pairs) | 69.4% (355 pairs) |

## Is the true shape ranked first? (share of the part's programs it beats; 100% = ranked first)

| part | programs | true shape beats (old) | (fixed) | true shape's score old / fixed | best program's score old / fixed |
|---|---|---|---|---|---|
| 00015400 | 53 | 43% | 85% | 0.708 / 0.892 | 0.994 / 0.919 |
| 00016307 | 44 | 57% | 64% | 0.484 / 0.785 | 0.947 / 0.963 |
| 00017284 | 51 | 84% | 84% | 0.922 / 0.938 | 0.994 / 0.979 |
| 00020942 | 43 | 100% | 98% | 0.872 / 0.838 | 0.852 / 0.930 |
| 00050635 | 42 | 74% | 93% | 0.661 / 0.976 | 0.979 / 0.986 |
| 00051954 | 43 | 33% | 74% | 0.855 / 0.928 | 0.960 / 0.960 |
| 00094071 | 40 | 48% | 38% | 0.899 / 0.905 | 0.956 / 0.981 |
| 00103629 | 49 | 84% | 90% | 0.959 / 0.981 | 0.980 / 0.982 |
| **mean, 8 loop parts** | | 65% | 78% | | |
| **mean, all 50 parts** | | 44% | 72% | | |
