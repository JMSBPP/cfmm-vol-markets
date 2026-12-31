# What the premium says about an AI / unemployment pool

_2026-12-31. Test: `test/behavior/measure/payoffs/OutcomePoolPremium.t.sol`. Payoffs built on this: [`VARIANCE_PAYOFFS.md`](VARIANCE_PAYOFFS.md)._

**Setup.** A pool of two **Seer** outcome tokens on our protocol: `X` = AI index UP (0.35), `Y` = US unemployment High (0.154: 4% on the live market's range of 2% to 15%), quoted as `X/Y`. Seer's own contracts run locally, from `lib/seer`, with the questions and ranges of its live markets. The four-leg strip is minted on Panoptic, and price paths of correlated news run through it. The tokens are real, fully backed and redeemable; the *price paths* are simulated, so this is not evidence about real markets. The volatilities (about 2.5% per token per step) and `Y = 0.154` are assumptions, not estimates.

**Answer.** The premium reads as **how far the price moved per step**. It is a volatility, not a variance. Squared and combined across three pools, it recovers how AI and unemployment expectations move together. **This holds only if** moves are close to Gaussian, there is one price move per step and no other trading, and all pools are read at the same times. It must not be read as variance on its own.

| | Question | Measured | Pass mark | Verdict |
|---|---|---|---|---|
| Q1 | Every move charged exactly? | all 768 moves | 0.001% | Pass |
| Q2 | Reads as volatility per step? | 2.00% / 4.00% / 8.03% against 2.03% / 4.04% / 8.09% | 5% | Pass (within 1.5%) |
| Q3 | Agrees with the protocol's variance? | 2.5% apart | 15% | Pass |
| Q4 | Three pools recover the correlation? | −0.61, +0.01, +0.56 for −0.6, 0, +0.6 | 0.17 | Pass |
| Q5 | Same squared moves in 1, 4, 16 trades | cost 1 : 2 : 4 | 1% | Limit confirmed |
| Q6 | One jump against six steady moves | costs 0.40 | 1% | Limit confirmed |
| Q7 | Trend against back-and-forth | same premium; protocol variance 11 times apart | 5 times | Limit confirmed |

**With Seer's tokens** the first run gave the same readings as with stand-in tokens, as expected: the premium depends on price moves, not on the token. (Figures here are from the later run, with the corrected unemployment range.) What they add:
- Trading creates no tokens: supply stays equal to the collateral behind it.
- After trading, the AI question is answered (189.5 points) and `X` redeems for 0.35, as Seer's formula says.

**Found along the way**
1. **The protocol cannot yet pay a pool in ordinary ERC-20 tokens.** After a swap, `sys` calls `notifyDebt` on the token, which Seer tokens do not have. The specs leave settlement outside the protocol, so the test answers that call with real tokens from a treasury. A live deployment needs a real settlement step.
2. **Panoptic limits strike width by token supply** when the pool opens. With these prices and spacing, the tightest pool (`Y`/cash) needs fewer than about 38 billion units of cash in existence.
3. Seer's `ConditionalTokens` is built from its source with the same functions as on Gnosis, but not byte for byte. `Wrapped1155Factory` and Reality.eth match the live code, except for compiler metadata. Licences are listed in `.bytecode/seer/README.md`.

**In words.** The path was built to move about 4.0% per step, and the premium reads that back.

**How not to read it**
- Not as a forecast. It is charged on moves that already happened.
- Not across pools with different trading. More trades raise it, even for the same variance.
- Not as risk of a jump. Jumps cost less than steady moves of the same variance.
- Not as disagreement in one direction. AI and unemployment drifting apart costs the same as noise.
- Not unsquared. Adding premiums directly gives a correlation of about +0.12 where the true one is −0.60.

**Limits.** Mock sDAI as collateral, no arbitrator, and one market resolved after trading. One start point, Gaussian news, six steps per window, one tick spacing and fee. Back-and-forth trading *within* a step was not tested; it would pay fees and raise the reading. The "step" has no fixed length in real time.
