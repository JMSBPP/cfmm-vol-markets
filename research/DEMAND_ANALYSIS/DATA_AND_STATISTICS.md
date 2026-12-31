# Data and statistics run so far

_As of 2026-12-31. Protocol research is in [`STATE_OF_THE_ART.md`](STATE_OF_THE_ART.md). Bittensor is tracked separately, in [PR #211](https://github.com/JMSBPP/cfmm-vol-markets/pull/211)._

**Summary.** No natural buyer or seller of an AI variance contract has been shown. The firm test found nothing significant. The worker test was stopped because the survey is too noisy to answer the question. Neither proves there is no effect.

| Question | Data | Result |
|---|---|---|
| Do some firms gain or lose from AI variance? | SEC filings, share prices | Not shown for any of five groups |
| Do AI-exposed workers lose from it? | US monthly survey (simulated only) | Cannot be answered with this survey |
| Does variance track the *modelled* firm convexity? | Earlier Colombian data | Partly, but convexity was assumed |

## 1. The variance being tested
`s` is the labor/AI **substitution rate**, not an elasticity. In practice the AI side is BOTZ, a robotics and AI stock fund: a stand-in, not a measured `s`. The contract is meant to cover AI-specific turbulence, so market moves (SPY) are removed.

| Measure, 2016-2026 | BOTZ as it is | BOTZ without market moves |
|---|---|---|
| Correlation of 12-month variance with the market's | 0.92 | 0.52 |
| Share of daily variance kept | 100% | 27% |
| Share from the three largest months | 19% | 8% |

A second fund, AIQ, gives a similar AI-only series (monthly correlation 0.79). These figures were computed ad hoc; no script was saved.

## 2. Which firms could lose from variance: simulation
Uses the repo's profit function, 200,000 paths. Only the signs matter, because the penalty sizes were chosen by us.

| Firm type | Slope of profit on variance |
|---|---|
| Flexible | +0.14 |
| Fixed inputs | 0.00 |
| Fixed inputs, costly shortfalls | −0.13 |
| Sold its flexibility to clients | −0.14 |
| Forced to keep adjusting | −0.50 |

A price-taking firm can always keep its inputs, so it is never worse off on average from production alone. Losses need an extra cause, such as a cash shortage or commitments to clients.

## 3. Firm test on real data
**Data:** SEC quarterly filings, industry codes, Yahoo prices, Fama-French factors, 2016-10 to 2026-10. **Rules:** [`candidate_test/DESIGN.md`](candidate_test/DESIGN.md), fixed before any result and amended once, also before any result.

Effects are per one standard deviation of AI-only variance:

| Rank | Group | Monthly share return (t) | Operating margin (t) | Verdict |
|---|---|---|---|---|
| 1 | Cash-constrained, labor-heavy | −0.02% (−0.06) | −0.29 pts (−1.70) | Not shown |
| 2 | Convex tax bill | −0.05% (−0.18) | −0.18 (−0.97) | Not shown |
| 3 | Flat-rate AI sellers | +1.92% (+1.45) | −1.05 (−1.77) | Not shown |
| 4 | Outsourcers | +0.73% (+0.86) | −0.34 (−1.05) | Not shown |
| 5 | Flexible labor (seller case) | +0.69% (+0.74) | −0.17 (−0.85) | Not shown |
| | Utilities (placebo) | +0.49% (+0.87) | −1.01 (−1.00) | |

- The smallest p-value after correcting for five groups is 0.72. The ranking orders weak evidence.
- Margins lean negative in every group, *including the placebo*, so the lean is not specific to the candidates.
- **Low power:** only monthly return effects of about 0.8% to 3.7% could be detected.
- With AIQ instead of BOTZ, some results are stronger, but these are secondary checks and do not change a verdict.
- Yahoo omits delisted firms, and some outsourcers and flexible-labor firms had no matching data.

Full results: [`candidate_test/RESULTS.md`](candidate_test/RESULTS.md).

## 4. Worker test: stopped before running
**What published work shows** ([`worker_test/SOURCES.md`](worker_test/SOURCES.md)): the [Cleveland Fed](https://www.clevelandfed.org/publications/economic-commentary/2026/ec-202626-job-finding-and-unemployment-in-the-age-of-ai) finds unemployment up about 1 point more in the most AI-exposed jobs. Exposed workers take longer to find work; there is no robust evidence that they lose jobs faster. None of the studies we found looks at AI *variance*.

**Feasibility:** linking September 2023 to September 2024 matched 73% of workers (5,032 of 6,915).

**Power** ([`worker_test/power.py`](worker_test/power.py)), simulated, against a target of 0.10 points per standard deviation:

| Outcome, three-month change | Smallest detectable effect |
|---|---|
| Most minus least exposed fifth | 0.19 points |
| Top minus bottom half | 0.19 |
| All workers, by degree of exposure | 0.16 |

The whole gap has widened about 0.50 points since 2022 (0.07 to 0.91), so 0.16 per quarter is not realistic. The survey was therefore not downloaded. Payroll or unemployment-insurance records would be needed.

**Colombia:** not run. With 57 usable months, a lag behind the US would probably not be measurable either.

## 5. Earlier Colombian tests in this repo
From [`jensen_gap_v4`](../PERFECT_WORLD_SCENARIO_TASK_ONE/z_convex_in_s_with_controls/jensen_gap_v4/table.md):
- **Firms:** variance explains 29% to 70% of the modelled convexity gain.
- **Workers:** 18% to 19% for wages. For unemployment, 35% to 40%, but with the sign wrong for a buyer and not significant.
- **Limit:** both profit and income were *defined* as convex, so these tests cannot show that real firms or workers gain from variance.

## 6. What would change the picture
1. A better measure of `s` than a stock fund.
2. Payroll or unemployment-insurance data for workers.
3. Firm-level data that separates flexible firms from constrained ones, with more history.

## Methods used throughout
- Rules written before results, with changes logged.
- P-values: the larger of Newey-West and block permutation, corrected for testing five groups.
- Placebo groups, and smallest detectable effects reported.
- The worker design was checked by two independent reviewers. The firm design was not, but the worker review led to its amendment.
