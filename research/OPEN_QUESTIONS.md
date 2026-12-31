# Open questions: who needs an AI / unemployment variance claim, and can it settle?

_Tracked in #208. Tick a question here and there when it is settled._

The mechanics work in tests. These questions are what is still unproven. Each says what is known and what would settle it.

## What already holds
- On a pool of two outcome tokens (AI index up / US unemployment high), every price move is charged correctly on Panoptic, to 0.001%.
- The premium reads as volatility per step, within 1.5%, on simulated Gaussian paths with one move per step.
- Three pools recover the correlation put into the path: −0.61, +0.01, +0.56 for −0.6, 0, +0.6.
- The premium cannot tell a trend from noise, and it depends on trading frequency and jumps.
- Seer's own outcome tokens trade in the pool, stay fully backed, and redeem after resolution.

These come from the tests on this branch (`test/behavior/measure/payoffs/OutcomePoolPremium.t.sol`). Price paths are simulated. See [`OUTCOME_POOL_PREMIUM.md`](OUTCOME_POOL_PREMIUM.md) and [`VARIANCE_PAYOFFS.md`](VARIANCE_PAYOFFS.md).

## Demand
- [ ] **D1. Does anyone want to buy or sell this variance?** A test of five firm groups found nothing significant, and had low power. *Settles it:* a pre-registered test that can detect a plausible effect, or real quotes from both sides.
- [ ] **D2. Are workers natural buyers?** The monthly US survey can detect about 0.16 points per standard deviation; 0.10 is needed. *Settles it:* larger records, such as payroll or unemployment-insurance data.
- [ ] **D3. Does AI variance harm workers at all?** Published work finds that exposed workers take longer to find jobs. None of the studies found looks at *variance*.
- [ ] **D4. Is there a better measure of the labor/AI substitution rate `s = W / r` than an AI stock fund?** Candidate for `r`: a GPU rental index.
- [ ] **D5. Who sells unemployment protection?** Labor markets on prediction platforms are thin, and Seer's have no liquidity.

## Payoff
- [ ] **P1. Where does the strike `σ_K` come from?** No options trade on these pools. Candidates: an auction, the strip's floating break-even adjusted for trading, or the variance of the final payout.
- [ ] **P2. Which variance settles the claim?** Squared changes, or the spread around a rolling mean. On a trend against noise with equal squared changes, the second differs 11 times.
- [x] **P3. Does a hedged long earn `r²/4` less the premium on the contracts?** Yes, on simulated paths, for the long and the short, before Panoptic's opening fee and interest (`HedgedStrip.t.sol`). The cost of an outside hedge is computed, since no such venue exists.
- [ ] **P5. Can the strip pay for Panoptic's opening fee and interest?** At a width set by outcomes, such as unemployment 3% to 8%, the opening fee falls 500 times and the buyer repays it in about 8 steps (`StripWidth.t.sol`). The seller's interest is still 25 a day (76 with busy collateral), against a gain of about 1.6 per step. *Settles it:* a way for the seller to avoid or earn back that interest.
- [ ] **P4. Can a joint claim be built on Seer?** Unemployment conditional on GPU rental falling. The router code allows it; it has not been tried.

## Protocol
- [ ] **S1. How does the protocol settle with ordinary ERC-20 tokens?** `sys` calls `notifyDebt` on the token, which real tokens lack. The test bridges it.
- [ ] **S2. Which chain?** The AI and labor markets found on Seer are on Gnosis, where no Uniswap V4 deployment was found. Ethereum, Optimism and Base have both.
- [ ] **S3. Does the premium reading survive real trading?** Many trades per step, jumps, and pools read at different times are untested or known to distort it.

## Order
**D1 first.** If nobody wants either side, the rest does not matter. P1 and S1 are needed before any live market.
