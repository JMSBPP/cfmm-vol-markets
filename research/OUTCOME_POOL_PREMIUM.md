# What the premium says about an AI / unemployment pool

_2026-12-31. Test: `test/behavior/measure/payoffs/OutcomePoolPremium.t.sol`. Payoffs built on this: [`VARIANCE_PAYOFFS.md`](VARIANCE_PAYOFFS.md)._

**Setup.** A pool of two outcome tokens on our protocol: `X` = AI index UP (0.35), `Y` = US unemployment High (0.27), quoted as `X/Y`. The four-leg strip is minted on Panoptic, and price paths of correlated news run through it. Tokens are stand-ins, so this is about price behavior, not real markets. The volatilities (about 2.5% per token per step) and `Y = 0.27` are assumptions, not estimates.

**Answer.** The premium reads as **how far the price moved per step**. It is a volatility, not a variance. Squared and combined across three pools, it recovers how AI and unemployment expectations move together. **This holds only if** moves are close to Gaussian, there is one price move per step and no other trading, and all pools are read at the same times. It must not be read as variance on its own.

| | Question | Measured | Pass mark | Verdict |
|---|---|---|---|---|
| Q1 | Every move charged exactly? | all 768 moves | 0.001% | Pass |
| Q2 | Reads as volatility per step? | 1.84% / 3.69% / 7.37% against 1.86% / 3.72% / 7.44% | 5% | Pass (within 1.4%) |
| Q3 | Agrees with the protocol's variance? | 2.2% apart | 15% | Pass |
| Q4 | Three pools recover the correlation? | −0.62, −0.00, +0.57 for −0.6, 0, +0.6 | 0.17 | Pass |
| Q5 | Same squared moves in 1, 4, 16 trades | cost 1 : 2 : 4 | 1% | Limit confirmed |
| Q6 | One jump against six steady moves | costs 0.40 | 1% | Limit confirmed |
| Q7 | Trend against back-and-forth | same premium; protocol variance 11 times apart | 5 times | Limit confirmed |

**In words.** The path was built to move about 3.7% per step, and the premium reads that back.

**How not to read it**
- Not as a forecast. It is charged on moves that already happened.
- Not across pools with different trading. More trades raise it, even for the same variance.
- Not as risk of a jump. Jumps cost less than steady moves of the same variance.
- Not as disagreement in one direction. AI and unemployment drifting apart costs the same as noise.
- Not unsquared. Adding premiums directly gives a correlation of about +0.10 where the true one is −0.60.

**Limits.** One start point, Gaussian news, six steps per window, one tick spacing and fee. Back-and-forth trading *within* a step was not tested; it would pay fees and raise the reading. The "step" has no fixed length in real time.
