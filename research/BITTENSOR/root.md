# Bittensor: summary of work so far

_As of 2026-12-31. Details: [`DESIGN.md`](DESIGN.md), [`REVERSAL.md`](REVERSAL.md)._

**Question.** Can subnets be treated as firms, so that a variance contract on a subnet's alpha token has a real economic basis?

**Where it stands.** A contract on a single subnet fails our size test: it can be manipulated unless it is very small. The user has chosen to stay with individual subnets, so contracts must be small, and other traders must push manipulated prices back. That is being recorded now. **The firm idea itself has not been tested yet.**

## Theory
From Cochrane, [*Financial Markets and the Real Economy*](https://www.johnhcochrane.com/s/financial_and_real_proofs_aug_07-fhtw.pdf), section 5.1:
- With constant returns to scale, a firm's investment return should equal its stock return. For a subnet, the "stock" is its alpha token.
- He cites Kogan (2004), who finds that investment also forecasts the *variance* of stock returns. This is the link to a variance contract. No sign is given.
- He says these models "do not achieve the goal" of pricing assets without assumptions about preferences, because firms cannot shift output between good and bad states. His later paper, [*Rethinking Production under Uncertainty*](https://www.johnhcochrane.com/s/Rethinking_production_RAPS_prepub.pdf), proposes a fix.

**Main trap.** Staking, buybacks, registrations and miner sales can all trade through the subnet's pool, so they move the price by arithmetic. "Investment tracks returns" would then hold even if the subnet produced nothing. Tests must use investment measured *before* the outcome.

## Earlier local work
- **Volatility depends on price.** The June 2026 paper *Demand Elasticity in dTAO Subnet Tokens* estimates the exponent at 0.65 (0.55 to 0.70). This rejects constant volatility, but the estimate is unstable over time.
- **Demand elasticity is not identified.** Net staking flow cancels out, leaving only a bound.
- **E8 study** (abrigo-analytics): design and data exist; no recorded result was found.
- **Conflict to fix:** in `cfmm-refs`, the `options` version of `BITTENSOR.md` still uses price-weighted emissions. The `applications` version corrects this to flow-based.

## Data
| Source | Covers | Status |
|---|---|---|
| Saved Taostats prices | 128 subnets, 2025-08-01 to 2026-05-19 | Complete. The old Taostats endpoints are retired |
| Archive node (pool balances) | Daily, 2026-03-06 to 2026-12-30 (300 days, no gaps) | Partial: 30 of 69 parts, newest first. Stopped by a network failure; earlier days, back to 2025-02-13, are missing |
| Live node | All subnets, once a minute, 24 hours | Recording since about 09:05 on 2026-12-31 |
| [Bittensor Revenue Index](https://bittensorrevenueindex.com/methodology) | Revenue, registrations and miner sales, from January 2026 | Pages saved for subnets 1-128; newer subnets missing |

Four subnets checked on 2026-02-17 matched the saved prices to within 1%. Price formulas changed over time (plain ratio, square-root price, weighted ratio); `fetch.py` stores what each needs.

## What the saved prices show
Descriptive only: 128 subnets, August 2025 to May 2026.

| Finding | Value | Meaning |
|---|---|---|
| Average daily correlation between subnets | 0.02 to 0.06 | Risk is mostly subnet-specific |
| Median annualized volatility, alpha in TAO | 120% | About 6% a day |
| Rank correlation of variance with next month | 0.58 | Volatile subnets tend to stay volatile |
| Worst day's share of a month's variance | about a third | Sellers need payout caps |
| Slots that changed subnet | 34 | Prices must be split at each change |

## Can a contract be settled safely?
Largest safe payout in TAO, with a 20% daily cap and a one-hour average price (`safe_size.py`):

| Share of a push others reverse | 50% | 60% | 80% | 100% |
|---|---|---|---|---|
| Deepest subnet (193,565 TAO in pool) | 300 | 1,300 | 1,517 | 1,821 |
| 20th subnet (19,571 TAO) | 30 | 131 | 153 | 184 |
| Basket of the top 20 | not computed | 11,753 | 13,715 | 16,461 |

- **One price reading a day** is weaker still: about 140 to 290 TAO in the deepest pool.
- **The bar** was 1,000 TAO on at least 20 subnets (a judgment). Single subnets fail it even if every push is reversed. At a 40% cap, up to 14 subnets reach it under normal daily price moves.
- **Below about 50% reversal, almost nothing is safe**, basket or not.
- **A basket's cost:** it averages away most subnet-specific risk, so it cannot protect one subnet's owner or miners.
- These are model estimates: a constant-product pool with a 0.05% fee, others trading back evenly.

## Status of the three gates
| Gate | Question | Status |
|---|---|---|
| 1 | Does investment predict later variance? | Not run. Revenue data covers only 2026 |
| 2 | Can a strike be forecast? | Not run. Needs the price history |
| 3 | Can it be settled safely? | Failed at 1,000 TAO on 20 subnets. At the new bar of 100 TAO on 20 subnets: waiting for the recording |

## Corrections made along the way
- An earlier safe payout of about 2,700 TAO for the 20th subnet was wrong. It assumed the attacker sells all at once and that prices are otherwise still.
- Investment was first measured in dollars, which partly measured the price itself. It is now in tokens.
- The reversal rules were rewritten after recording began, but before any recorded price was opened.

## Decision (user, 2026-12-31): individual subnets, not a basket
Contracts are on individual subnets. This keeps the subnet-as-firm idea, and it sets the size:
- With one-hour average prices and a 20% cap, the limit is about 1,300 to 1,800 TAO on the deepest subnet and 130 to 180 on the 20th, *if* others reverse at least 60% of a push.
- The 1,000 TAO on 20 subnets bar was failed and stays failed. **New bar (user, 2026-12-31, set before the recording was opened): a maximum payout of 100 TAO on at least 20 subnets.**
- Basket figures above are kept for reference only.
