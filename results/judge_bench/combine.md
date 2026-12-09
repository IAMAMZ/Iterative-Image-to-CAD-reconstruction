# Depth box + other judges: leave-one-part-out

The 8 parts with loop runs (all their programs, as in README "By kind of part"). Each judge's score is standardised within its part (z-score over that part's programs; uses no ground truth), then     combo = z(depthbox) + w1 * z(other1) [+ w2 * z(other2)] For each held-out part the weights are chosen on the other 7 (best mean pair accuracy; ties -> smaller weights), then the held-out part is scored with them. The held-out accuracies are averaged.

365 programs, 8 parts. Weight grid: [0, 0.1, 0.25, 0.5, 1.0, 2.0].

## Held-out accuracy per part (share of decisive pairs ordered right)

| part | sil_any | sil_face | relief | depthbox | depthbox + sil_face | depthbox + sil_any | depthbox + relief | depthbox + sil_face + relief | depthbox + sil_any + relief |
|---|---|---|---|---|---|---|---|---|---|
| 00015400 | 45% | 46% | 54% | 84% | 83% | 83% | 83% | 83% | 83% |
| 00016307 | 36% | 44% | 61% | 63% | 61% | 61% | 64% | 64% | 64% |
| 00017284 | 46% | 43% | 70% | 87% | 85% | 85% | 86% | 86% | 86% |
| 00020942 | 63% | 60% | 39% | 96% | 96% | 96% | 96% | 96% | 96% |
| 00050635 | 53% | 54% | 75% | 85% | 85% | 85% | 85% | 85% | 85% |
| 00051954 | 38% | 53% | 47% | 62% | 62% | 62% | 63% | 63% | 63% |
| 00094071 | 66% | 68% | 69% | 48% | 48% | 48% | 53% | 53% | 53% |
| 00103629 | 80% | 81% | 74% | 84% | 84% | 84% | 85% | 85% | 85% |
| **mean** | **53.4%** | **56.0%** | **61.0%** | **76.1%** | **75.4%** | **75.5%** | **76.9%** | **76.9%** | **76.9%** |

## Weights chosen on the other 7 parts (per held-out part)

| combination | 00015400 | 00016307 | 00017284 | 00020942 | 00050635 | 00051954 | 00094071 | 00103629 | best fixed weight on all 8 (in-sample) |
|---|---|---|---|---|---|---|---|---|---|
| depthbox + sil_face | 0.1 | 0.1 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 -> 76.1% |
| depthbox + sil_any | 0.1 | 0.1 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 -> 76.1% |
| depthbox + relief | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 -> 76.9% |
| depthbox + sil_face + relief | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 -> 76.9% |
| depthbox + sil_any + relief | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 | 0/0.1 -> 76.9% |
