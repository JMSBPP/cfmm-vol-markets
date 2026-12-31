# Variance payoffs: what each one claims, and who takes the other side

_2026-12-31. On the pool `X/Y`: AI progress against US unemployment. The break-even numbers combine the measured premium with arithmetic; the convexity gain itself was not measured on the contracts._

**What the coordinate is.** The price `X/Y` moves when people change their minds about AI relative to unemployment. Variance measures *how much minds are changed*, whichever way. So every payoff below is a claim about **the arrival of news**, not about AI or unemployment going up or down.

## Two corrections to "the payoff is proportional to realized variance"
1. **The premium is proportional to the size of moves, not to variance.** It also grows with the number of trades.
2. **The long pays the premium; it does not receive it.** What the long receives is the gain from convexity.

## The strip is already a spread
Per unit of liquidity times the square root of price, for a price move `r` and a long that hedges direction:

\[
    \begin{aligned}
        \pi^{\text{long}} \, = \, \underbrace{\frac{r^2}{4}}_{\text{realized variance}} \, - \, \underbrace{\text{premium}}_{\text{streamed cost}} \, = \, \frac{1}{4} \Big ( r^2 \, - \, \sigma_K^2 \Big ), \qquad \sigma_K^2 \equiv 4 \cdot \text{premium}
    \end{aligned}
\]

So the pool **has** an implied variance: four times the premium per step. In the experiment, per step:

| | Volatility |
|---|---|
| Realized | 3.72% |
| Implied by the premium | 1.36% |
| Break-even, for one Gaussian move per step | 0.50% |

Realized variance was 7.5 times the implied one, so a hedged buyer would have gained. That reflects the path and the 0.3% fee we chose. It is not a market price.

**This implied variance floats.** It rises with every trade. A variance swap differs in one way: it **fixes** `σ_K` at the start.

## The payoffs
| Payoff | What you pay | The claim you are making | Buyer | Seller |
|---|---|---|---|---|
| **Realized variance alone** `N·σ²_RV` | A price up front | "There will be news" | Hurt by upheaval | Paid now to bear it |
| **Hedged strip** (today) | A cost that grows with trading | "Moves will be large, not merely frequent" | Expects jumps | Liquidity provider: expects many small moves |
| **Variance swap** `N·(σ²_RV − σ²_K)` | Nothing up front; fixed `σ²_K` | "More news than the market expects" | Thinks the market is complacent | Thinks it is too nervous, or wants the premium |
| **Implied variance, sold before expiry** `N·(σ²_K' − σ²_K)` | The change in the strike | "The market will become more worried" | Expects fear to rise | Expects fear to fade |
| **Volatility swap** `N·(σ_RV − σ_K)` | Fixed `σ_K` | As the swap, but extreme news counts less | Wants a steadier payoff | Fears extreme losses |
| **Covariance** `½(σ²_X + σ²_Y − σ²_XY)` less a strike | Fixed strike | "AI news and job news will come *together*" | A worker whose job is exposed to AI | Someone who thinks the two are unrelated |

**The stock comparison.** Realized variance alone is like buying the stock: you pay its price today. The swap is like a forward on it: no payment now, a price agreed for later. The strike `σ²_K` is that forward price, and the difference between the two is only when you pay.

## Who moves what
| Who trades | What moves | What it means |
|---|---|---|
| Traders of `X/Y` | The pool price | New views on AI or jobs. They *produce* realized variance |
| Variance buyers | `σ_K` up | More demand for protection from news |
| Variance sellers | `σ_K` down | More willingness to bear it |

Buyers and sellers of a cash-settled swap do not move the pool price. **In the strip they do affect it:** a buyer removes liquidity and a seller adds it. Less liquidity means the same trade moves the price further, so buying variance can create some of it.

## What a long and a short are really saying
- **Long, `σ_RV > σ_K`:** "People will change their minds about AI and jobs more than is priced." It wins whether AI surges or stalls.
- **Short, `σ_RV < σ_K`:** "The story is mostly known." The loss is unbounded without a cap.
- **Neither** says unemployment will rise. That claim is the token `Y` itself. "AI progress *and* unemployment rise together" is the **covariance** claim.

A worker's need is therefore closest to `Y` for the level, and to covariance for the AI link. Plain variance protects against surprise, not against losing a job.

## What must be decided
1. **Where `σ_K` comes from.** There are no options on this pool, so no market supplies one. The candidates are the strip's floating implied variance (after adjusting for trading), an auction, or the variance of the final payout if both tokens are held to resolution.
2. **Which variance.** Fixing `σ_K` in squared changes and settling on the protocol's spread around a rolling mean would mix two measures. In the test they rank a trend 11 times above noise that has the same squared changes.
3. **A cap** on the short side.
