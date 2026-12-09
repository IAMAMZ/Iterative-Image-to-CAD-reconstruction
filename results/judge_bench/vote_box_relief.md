# Judges box, relief vote, weighted by their reliability at their own score level

User's idea: all 4 judges vote, each weighted by how reliable it is at its OWN score level. Per judge k: the pair's lower k-score falls in one of 5 bins (quantiles of k's scores over all programs; no GT); from the training parts, acc_k[bin] = share of pairs k orders right there; vote = sign(k difference) x log(acc / (1 - acc)) (a judge worse than chance in a bin votes against itself). Sum of votes decides. Leave-one-part-out on the 8 loop parts (bin accuracies learned on the other 7). Variants:   own      each judge binned by its own score (the idea)   boxbin   every judge binned by the pair's lower BOX score (how far the proportions are)   own+gap  as own, and the vote also scaled by the judge's difference within the pair (within-part z units)     python results/judge_bench/vote.py   -> vote.md

Leave-one-part-out, share of decisive pairs right on the held-out part:

| part | box only | own | boxbin | own+gap |
|---|---|---|---|---|
| 00015400 | 88% | 86% | 82% | 82% |
| 00016307 | 72% | 73% | 72% | 77% |
| 00017284 | 87% | 86% | 87% | 81% |
| 00020942 | 95% | 95% | 95% | 95% |
| 00050635 | 97% | 95% | 97% | 93% |
| 00051954 | 79% | 75% | 71% | 74% |
| 00094071 | 49% | 50% | 50% | 52% |
| 00103629 | 84% | 82% | 85% | 82% |
| **mean** | **81.4%** | **80.3%** | **79.9%** | **79.6%** |

Vote weights learned on all 8 parts, `own` (log-odds; 0 = coin flip, negative = votes the wrong way), bins = quintiles of that judge's score:

| judge | bin edges | low | 2 | 3 | 4 | high |
|---|---|---|---|---|---|---|
| box | 0.575, 0.729, 0.849, 0.919 | +2.80 | +2.19 | +1.12 | +0.54 | +0.29 |
| relief | -0.198, -0.150, -0.122, -0.077 | -0.11 | +1.09 | +0.66 | +0.51 | +0.01 |
