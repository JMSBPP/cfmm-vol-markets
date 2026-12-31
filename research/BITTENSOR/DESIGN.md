# Bittensor subnets as firms: calibration design (version 2)

2026-12-31. Two reviewers found version 1 not ready; this version answers them and has not been re-reviewed. No relation between investment, returns and variance has been computed. The settlement limits in Gate 3 were computed from pool sizes and fees only.

**Question.** Is a variance contract on a subnet's alpha price meaningful when subnets are treated as firms, following Cochrane, *Financial Markets and the Real Economy*, section 5.1?

## Theory used
- Investment-to-capital ratios predict returns (Cochrane 1991, as summarized there).
- Investment also forecasts return *variance* (Kogan 2004, as cited there). No sign is given, so the test is two-sided.
- **Not used:** same-period equality of investment and stock returns. Staking, buybacks, registrations and miner sales trade through the pool and move the price by arithmetic.
- **Limit:** miner sales are rewards being sold, not spending a firm chose. A positive result supports a proxy, not the full firm story.

## Data
- **Price:** (weight of alpha / weight of TAO) × TAO / alpha in the balancer period, square-root price squared in the V3 period, plain ratio before. The storage item present on the day decides which. Daily.
- **Sources:** saved Taostats prices 2025-08 to 2026-05; archive node for the rest, newest days first, because it limits historical reads. The overlap is used as a check.
- **Investment `I`:** alpha *tokens* sold by miners plus registrations, over alpha emitted to miners. Bittensor Revenue Index, daily from 2026-01-01. Its rule for "sold" is not published in detail; a sample must be checked against chain events. The USD version is a check only.
- **Capital `K`:** depreciated sum of past token `I`, 5% a week, starting value varied.
- **Unit:** tenures, split at `NetworkRegisteredAt`, dead ones kept. 26 usable weeks after discards. All 146 subnets.
- **Regimes:** dummies by on-chain runtime version, not release date: V3, flow emissions, halving, price-based emissions, balancer, chain buys, gamma, pool tax.

## Gate 1: the Cochrane link (one confirmatory test)
Log RV over weeks 2-5 ahead on `I/K` this week (week 1 is skipped). Controls: log RV and return over the last 1 and 4 weeks, log price, log pool depth, net flow, emissions, regimes; tenure and week effects. Driscoll-Kraay errors, size checked by simulation, with non-overlapping windows as a check. The smallest detectable effect is reported **before** the estimate. Return prediction is secondary.

## Gate 2: can a strike be calibrated?
On 2025-2026 prices, out of sample: (a) last month's RV against (b) RV history plus price and depth. Weekly mean QLIKE losses, fixed-b critical values, a pre-set RV floor, and a test for forecast bias. Pass: (b) beats (a) and is unbiased. Adding `I/K` is **descriptive only**: about 14 forecast weeks exist.

## Gate 3: can it be settled safely?
Pool with TAO reserve `y`, fee `f` = 33/65535 (read on chain), daily cap `c`, `N` TAO per unit of variance, 28 days.
- **One price reading a day:** pushing the price by `g` and reversing it costs about `f·y·g` and gains `2N·g²`. Safe size `N ≤ f·y/(2c)`, half that in the worst case. At `c` = 20%, the largest payout is about 140-290 TAO in the deepest pool (193,565 TAO) and 15-29 in the 20th (19,571). **Fails** the 1,000 TAO on 20 subnets bar. Settled.
- **Time-averaged price.** The earlier figure of about 2,700 TAO for the 20th pool was wrong: it assumed the attacker dumps everything at once and that prices are otherwise still. `safe_size.py` redoes it with a gradual exit and normal daily price gaps. The attacker's gain has a part proportional to the push, while the cost beyond fees grows with its square, so small pushes pay whenever the price is already moving. See the results table in `REVERSAL.md`.
- **Single subnet: fails** the 1,000 TAO on 20 subnets bar at a 20% cap, *even if others reverse every push*. Settled.
- **Basket of subnets (dropped by the user on 2026-12-31; contracts stay on individual subnets):** moving it means moving many pools at once, and its normal daily moves are smaller, which removes most of the attacker's advantage.

## Verdict
| Gate 1 | Gate 2 | Gate 3 | Conclusion |
|---|---|---|---|
| Pass | Pass | Pass | Meaningful, with firm-style support by proxy |
| Precise null | Pass | Pass | Volatility market only; no support for subnets as firms |
| Cannot tell | Pass | Pass | Volatility market; firm story open |
| any | Fail | Pass | No reliable strike; not ready |
| any | any | Fail | Not safe in the version tested |

Gate 3 has already failed for single subnets. The rows above apply to small single-subnet contracts, at the new bar: 100 TAO maximum payout on at least 20 subnets (set by the user on 2026-12-31, before the recording was opened). A basket averages away subnet-specific risk, so it cannot hedge one subnet's own variance.

"Precise null" means the interval excludes a 10% change in RV per standard deviation of `I/K` (a judgment).
