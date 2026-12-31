# Variance payoffs: what each one claims, and who takes the other side

_2026-12-31. On the pool `X/Y`: AI progress against US unemployment. The break-even numbers combine the measured premium with arithmetic; the convexity gain was later measured on the contracts and matches, but Panoptic's opening fee and interest are not included here: see P3 and P5 in [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md)._

**What the coordinate is.** The price `X/Y` moves when people change their minds about AI relative to unemployment. Variance measures *how much minds are changed*, whichever way. So every payoff below is a claim about **the arrival of news**, not about AI or unemployment going up or down.

## Two corrections to "the payoff is proportional to realized variance"
1. **The premium is proportional to the size of moves, not to variance.** It also grows with the number of trades.
2. **The long pays the premium; it does not receive it.** What the long receives is the gain from convexity.

## The strip is already a spread
Per unit of liquidity times the square root of price, for a price move `r` and a long that hedges direction:

\[
    \begin{aligned}
        \pi^{\text{long}} \, = \, \underbrace{\frac{r^2}{4}}_{\text{realized variance}} \, - \, \underbrace{\text{premium}}_{\text{streamed cost}} \, = \, \frac{1}{4} \Big ( r^2 \, - \, \sigma_K^2 \Big ), \qquad \sigma_K^2 \equiv 4 \cdot \text{premium} \quad \text{(before hedging costs)}
    \end{aligned}
\]

So the premium sets a **break-even variance**: four times the premium per step. It is *not* a market forecast: it is a fee on moves that already happened, so it rises with realized volatility. In the experiment, per step:

| | Volatility |
|---|---|
| Realized | 4.04% |
| Break-even variance actually paid, as a volatility | 1.42% |
| Volatility at which gain equals premium, for one Gaussian move per step | 0.50% |
| The same, if hedging each step also costs 0.3% | 0.98% |

Realized variance was 8.1 times the break-even, or about 4.2 times after paying the same fee to hedge each step. That follows from the volatility and the 0.3% fee we assumed. It says nothing about real prices.

**This break-even floats.** It rises with every trade. A variance swap **fixes** `σ_K` at the start. It also needs no hedging, and its size does not depend on the price or on staying inside the strip's range.

## The payoffs
| Payoff | What you pay | The claim you are making | Buyer | Seller |
|---|---|---|---|---|
| **Realized variance alone** `N·σ²_RV` | A price up front | "There will be news" | Hurt by upheaval | Paid now to bear it |
| **Hedged strip** (today) | A cost that grows with trading | "Moves will be large, not merely frequent" | Expects jumps | Liquidity provider: expects many small moves |
| **Variance swap** `N·(σ²_RV − σ²_K)` | Nothing up front; fixed `σ²_K` | "More news than the market expects" | Thinks the market is complacent | Thinks it is too nervous, or wants the premium |
| **Swap, sold before expiry**: news so far, plus the new strike for the time left, less the old strike | Fixed `σ²_K` | "The market will become more worried" | Expects fear to rise | Expects fear to fade |
| **Volatility swap** `N·(σ_RV − σ_K)` | Fixed `σ_K` | As the swap, but extreme news counts less | Wants a steadier payoff | Fears extreme losses |
| **Covariance** `½(σ²_X + σ²_Y − σ²_XY)` less a strike | Fixed strike | "AI and unemployment expectations will move *the same way*", both up **or both down** | Someone exposed to the link itself | Someone who thinks the two are unrelated |

**The stock comparison.** Realized variance alone is like buying the stock: you pay its price today. The swap is like a forward on it: no payment now, a price agreed for later. The strike `σ²_K` is that forward price, and the difference between the two is only when you pay.

## Who moves what
| Who trades | What moves | What it means |
|---|---|---|
| Traders of `X/Y` | The pool price | New views on AI or jobs. They *produce* realized variance |
| Variance buyers | `σ_K` up | More demand for protection from news |
| Variance sellers | `σ_K` down | More willingness to bear it |

Buyers and sellers of a cash-settled swap do not move the pool price. **In the strip they do affect it:** a buyer removes liquidity and a seller adds it. Less liquidity means the same trade moves the price further, so buying variance can create some of it.

## What a long and a short are really saying
- **Long, `σ_RV > σ_K`:** "People will change their minds about AI and jobs more than is priced." It wins on large surprises in either direction, and loses if little changes, including a quiet stall.
- **Short, `σ_RV < σ_K`:** "The story is mostly known." The loss is unbounded without a cap.
- **Neither** says unemployment will rise. That claim is the token `Y` itself. "AI progress *and* unemployment both end high" is a **joint-outcome** token (a conditional market). Covariance also pays when both fall.

A worker's need is therefore closest to `Y` for the level, and to the joint-outcome token for the AI link. Variance and covariance protect against surprise, not against losing a job.

## What must be decided
1. **Where `σ_K` comes from.** There are no options on this pool, so no market supplies one. The candidates are the strip's floating break-even (after adjusting for trading; it is not a forecast), an auction, or the variance of the final payout if both tokens are held to resolution.
2. **Which variance.** Fixing `σ_K` in squared changes and settling on the protocol's spread around a rolling mean would mix two measures. In the test they rank a trend 11 times above noise that has the same squared changes.
3. **A cap** on the short side.
