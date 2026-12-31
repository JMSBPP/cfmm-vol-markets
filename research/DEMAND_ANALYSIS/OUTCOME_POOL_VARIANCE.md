# Variance claims on a pool of two outcome tokens

_Snapshot of Seer listings on 2026-12-31. Liquidity is ignored on purpose. Nothing here has been run on-chain._

**Idea.** Take an AI outcome token `X` and a labor outcome token `Y`, open a pool `X/Y`, and write variance claims on its price.

**Result.** One pool gives a claim on *relative* uncertainty between AI and labor. **Three pools give a covariance claim: does AI progress move together with unemployment?** That is the closest thing found so far to the risk in `ROOT.md`.

## What the price means
A scalar token's price is the market's expected payout, between 0 and 1. With `X` = Epoch index UP and `Y` = US unemployment High (same cash token, ignoring interest and risk premiums):

\[
    \begin{aligned}
        X_t \, = \, \mathbb{E}_t \Big [ \frac{A_T - 130}{170} \Big ], \qquad Y_t \, = \, \mathbb{E}_t \Big [ \frac{u_T - 2}{13} \Big ], \qquad P_t = \frac{X_t}{Y_t}
    \end{aligned}
\]

The price moves only when *expectations* change. So its variance measures how much news arrives about AI and unemployment, not how much they fluctuate.

## The covariance identity
For log prices, in any window:

\[
    \begin{aligned}
        \sigma^{2}_{X/Y} \, = \, \sigma^{2}_{X} + \sigma^{2}_{Y} - 2 \, \text{Cov}(X, Y) \quad \implies \quad \text{Cov}(X,Y) \, = \, \tfrac{1}{2} \Big ( \sigma^{2}_{X} + \sigma^{2}_{Y} - \sigma^{2}_{X/Y} \Big )
    \end{aligned}
\]

This is the formula in `EXAMPLE_AI_JOB_MARKET.md`. It is exact. It holds for squared returns (checked by simulation, error about 1e-15) and also for this protocol's own measure, the spread of the tick around its window mean, if all three pools use the same times.

## Claims this enables
| Claim | Built from | Pays when | Who might want it |
|---|---|---|---|
| AI uncertainty | `X`/cash | Expectations about AI swing | AI investors, compute buyers |
| Labor uncertainty | `Y`/cash | Expectations about unemployment swing | Workers, lenders |
| Relative uncertainty | `X/Y` | The two move apart | Someone exposed to the gap |
| **Covariance** | Long `X`/cash and `Y`/cash, short `X/Y` | AI progress and unemployment expectations rise or fall *together* | Workers in exposed jobs |
| Correlation | Covariance scaled by the two variances | As above, less dependent on size | Needs rebalancing; not a fixed portfolio |
| Term structure | Two months of the same AI market | News concentrates in one period | Timing of AI progress |
| AI against AI | H100/Epoch | Compute cost and capability move apart | Compute sellers |
| Conditional | A child token against its *parent* token | Expectations shift inside one scenario | Policy or election risk |

**Direction.** Use Epoch **UP** or H100 **DOWN** (cheap AI) with unemployment **High**. Positive covariance then means "more AI, more unemployment".

## Listed combinations
Same target month, all on Gnosis. "Plain" means neither market is conditional, and both use the same cash token (sDAI).

| Each of the 3 AI markets, against | All pairs | Plain pairs | Months in 2027 |
|---|---|---|---|
| **US unemployment** | 4 | **1** | October |
| France unemployment | 3 | 0 | April |
| Spain unemployment | 1 | 0 | June |
| GDP | 38 | 3 | March, June, September, December |
| Inflation | 13 | 1 | April, June, September, October |
| Stock indexes | 7 | 0 | December |

The three AI markets are H100 rental price, Epoch capability index and Artificial Analysis index, each monthly for 2027. That makes **15 plain AI/macro pairs** (198 with conditional ones) and 36 AI/AI pairs. Each pair has four UP/DOWN and High/Low versions, and their variances differ.

**Ready today, all for October 2027:**

| Token | Market | UP or High token |
|---|---|---|
| US unemployment | `0x1ab27aa4e5b72c13ddb17450c61eab83bcfb477f` | `0x49c9132d61c529978d346263a71869afdc95363a` |
| Epoch index | `0xc0f82b876905fdf6c4a030798fa45fbfe8ffd211` | `0x40050572d089c61f2dfc8255b2c5201ad3264742` |
| Artificial Analysis index | `0xbf7fa9a65dd9374418f02205454b63935cc5c0df` | `0x2d4696cc14ab6ccb5c7edcbd3175b526b39e6925` |
| H100 rental (use DOWN) | `0x4abd7b2bc7f412d569919f26cf3b328cb254112e` | DOWN: `0xd370a55448b7d9b21c462062fd2e1df1e0c93959` |

Anything missing can be created, since the factory has no permission check: monthly US unemployment, payrolls, wages or a shared set of dates.

Avoid pairing a conditional token directly with a plain one: its price also contains the chance of the election result, which would dominate the variance.

## Problems to solve
1. **No trades, no variance.** If nobody trades the pool, measured variance is zero whatever the news. This is why liquidity cannot be ignored for long. Thin pools can also be pushed, as in the Bittensor work.
2. **Low prices blow up log variance.** A 1-cent move adds 0.0004 at a price of 0.50 but 0.16 at 0.02. Cap the payout, or stop when either token is below about 0.10.
3. **The pool expires.** Tokens settle at resolution, so claims must end before then. Near the end, uncertainty disappears or jumps.
4. **Two definitions of variance.** `ROOT.md` now uses the sum of squared changes; `RealizedVariance.md` uses the spread around the window mean. A steady trend counts in the second but barely in the first. One must be chosen.
5. **Early answers.** Reality.eth already accepts answers on these 2027 questions (from 2026-12-06 and 2026-12-10 for Epoch and H100; no start date for US unemployment), with minimum bonds of 5 to 10. A wrong early answer that goes unchallenged could settle a market. New markets should set the opening date after the target date.
6. **Venue.** This repo targets Uniswap V4 with Panoptic. The listed tokens are on Gnosis, where Seer pools use Swapr (Algebra). No Uniswap V4 deployment on Gnosis was found, and the repo's Panoptic key derivation rejects Algebra. Either create the markets on Ethereum, Optimism or Base, where both exist, or settle from the pool's own price history without Panoptic.
7. **Replication.** The variance could only be hedged with options on the same pools, which do not exist. A seller would hold the risk.

## A useful property
Ignoring interest and risk premiums, the expected sum of squared *price* changes until resolution equals the variance of the final payout:

\[
    \begin{aligned}
        \mathbb{E}_{t_0} \Big [ \sum_i (\Delta X_{t_i})^2 \Big ] \, = \, \text{Var}_{t_0} (X_T)
    \end{aligned}
\]

So a claim on plain price changes, held to resolution, prices **how uncertain the market is about the final number**. This is the original definition in `ROOT.md`, `E[(X_T − E[X_T])²]`, made payable. For a yes/no token it is always `p(1 − p)`, so it adds nothing new; for a scalar token it does.

## Suggested first build
1. On a local fork, create an aligned pair: Epoch index and US unemployment for the same month, with correct opening dates.
2. Open three pools: `X`/cash, `Y`/cash, `X/Y`.
3. Replay a simulated price path and check that the three variance readings reproduce the covariance.
