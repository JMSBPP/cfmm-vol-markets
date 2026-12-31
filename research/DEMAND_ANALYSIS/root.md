# Demand analysis: why on-chain variance is missing

_As of 2026-12-31. Context: [`research/ROOT.md`](../ROOT.md)._

_Summaries: [state of the art](STATE_OF_THE_ART.md) and [data and statistics](DATA_AND_STATISTICS.md). This note keeps the full seller analysis._

The market has converged on hiding options behind simple bets and yield products, while true variance contracts are almost absent on-chain. Eric Falkenstein's critique of Squeeth (Opyn's ETH² perpetual, shut down in November 2024) explains part of this, but **his "no demand" claim applies to Squeeth's daily-reset contract, not to variance swaps in general**.

## Current state
- **Options are small and concentrated:** about [$1.44B in 30-day notional](https://blockscholes.com/research/the-renaissance-of-onchain-options) as of July 2026. Derive has 79% of it, helped by incentives.
- **Builders agree on hiding the options:** Derive's Sean says that starting with Greeks and strikes means ["the audience is already narrow"](https://castlelabs.io/research/the-builders-view-on-onchain-options).
- **Easy access to volatility wasn't enough:** Block Scholes says Polymarket's volatility markets "failed to attract much volume".
- **Realized variance with a fixed strike:** no live protocol found, only theory such as [perpetual variance swaps](https://arxiv.org/abs/2609.19102).

## What Falkenstein says
1. **It isn't a variance swap.** Squeeth is ["a sequence of forward-starting one-day variance swaps"](https://falkenblog.blogspot.com/2024/05/guillaume-lamberts-panoptic.html). If volatility looks cheap today, tomorrow's price resets.
2. **It is therefore a different exposure.** Held for more than a day, it is ["a position on gamma, but neutral on volatility"](https://efalken.substack.com/p/squeeths-a-really-bad-idea).
3. **Nobody wants that exposure.** He notes it isn't seen off-chain "because no one wants it". He gives no volume data.
4. **It is a poor LP hedge.** By his estimate, hedging with it takes about five times the LP's initial capital.

## Is he right?
**On structure, mostly yes.** Ignoring interest rates and jumps, the payoffs are (own derivation, not from a source):

- Delta-hedged Squeeth: `∫ N·S² · (σ²_realized − f_t) dt`, where the strike `f_t` floats
- Variance swap: `N · (σ²_realized − K)`, where `K` is fixed

Suppose volatility jumps from 60% to 100% and stays there. A swap struck at 60% earns on the full gap, 1.00 − 0.36 = 0.64 in annualized variance. Squeeth earns it only until funding catches up. Its exposure also scales with `S²`, so it isn't pure variance.

He overstates one point: realized volatility still matters *relative to funding*. Squeeth's roughly 17.5-day funding period also leaves some volatility exposure.

**On demand, only partly:**
- **Against a broad reading:** a [CFTC study](https://www.cftc.gov/sites/default/files/idc/groups/public/@economicanalysis/documents/file/oce_volderivatives.pdf) found over $2B of gross vega in index variance swaps in 2014. Asset managers were net long and dealers net short.
- **Squeeth had some use:** one [informal source](https://www.nikarora.com/posts/squeeth-perpetual-options-trading) claims 18,000+ users and $1.8B in volume. Early on, though, Opyn-linked addresses supplied [over 90% of its main pool's liquidity](https://fuerte.substack.com/p/a-first-look-at-squeeeeeeth-data).

## Why the market looks like this
This ranking is a judgment, not a sourced result:
1. **No natural short side.** In equities, dealers sell variance and hedge with listed options. On-chain, that dealer layer is thin.
2. **Short variance has unbounded losses.** Dealers took [heavy losses in 2008](https://www.risk.net/node/1518182), even with caps on single-stock swaps. On-chain, that means heavy collateral.
3. **Fixed terms split liquidity; perpetuals lose the fixed strike.** Squeeth pooled liquidity by giving up what makes a variance swap useful.
4. **Retail wants direction or yield.** Binaries and covered calls provide that; long variance usually costs money while you wait.

## What this means for `ROOT.md`
- The proposed contract fixes both `σ_K` and `T`, so it avoids Falkenstein's structural critique. It does inherit the short-side and split-liquidity problems.
- Replicating variance with options needs a traded underlying and a strip of options on it. [`EXAMPLE_AI_JOB_MARKET.md`](../EXAMPLE_AI_JOB_MARKET.md) proposes a traded proxy, `s ≈ A/L`, but its link to the AI/labor variable is marked "to be proved", and no options on that ratio were identified.
- So "abstracting away replication" works for ETH. For the AI/labor rate, someone must hold the risk until options on the proxy exist.

`ROOT.md` names firms as the natural sellers and workers as the buyers. That would solve problem 1, but it is **the least tested assumption**. See the seller analysis below.

**Not verified:** Opyn's own shutdown post was blocked, so its stated reasons for closing Squeeth are unknown. No good data was found on who was long or short.

## Which variance is it?
**It is the variance of a substitution rate, not of an elasticity.** Three quantities are being called by one name:

| Quantity | Where | Can its variance be traded? |
|---|---|---|
| `η = Δln L / Δln K_AI`, a point elasticity | `ROOT.md`, `EXAMPLE_AI_JOB_MARKET.md` | Poorly. It is a ratio of growth rates, so it explodes when `Δln K_AI` is near 0, and it can be negative, so log returns may not exist |
| `σ_sub = 1/(1−ρ)`, the elasticity of substitution | CES parameter in `runner/mrs.py` | No. It is a constant there (0.5), so its variance is zero |
| `s = MRS(j,a)`, the substitution rate | All experiments | Yes. It is positive and behaves like a relative price |

In the CES case, `ln s = const + (1/σ_sub)·ln(a/j)`, so:

`RV(s) = RV(a/j) / σ_sub²`

The elasticity sets the *scale* of the variance: at 0.5, `RV(s)` is 4 times `RV(a/j)`. A wrong elasticity therefore misprices the contract even if `a` and `j` are measured perfectly.

Suggested wording: **"realized variance of the labor/AI substitution rate `s`"**, with `RV = Σ(Δln s)²`. `ROOT.md`'s `E[(X_T − E[X_T])²]` is an expectation, so a contract cannot settle on it.

RV also differs from the variance of the *level* of `s`. A slow one-way shift moves the level a lot but gives low RV. In `jensen_gap_v4`, RV explains 29–70% of the firm's convexity gain and level variance 97–100% (the latter is mechanical).

## Would firms sell it?
The seller's P&L is `N·(K − RV)`. Selling makes at least one of these statements:

1. **View:** "I expect RV to end below `K`." This is speculation.
2. **Hedge:** "I earn more when `s` moves because I can switch between labor and AI. I'll trade that uncertain gain for a fixed `K`."
3. **Insurance:** "I can absorb turbulent periods better than you can, so pay me a premium."

Only the hedge makes a firm a natural seller. It also assumes the firm adjusts quickly and that its gains arrive as cash when the payout is due.

With `m` as each side's value of money in each state:

- `K_min(firm) = E[RV] + Cov(m_F, RV)/E[m_F]`
- `K_max(worker) = E[RV] + Cov(m_W, RV)/E[m_W]`

A trade needs `K_min < K_max`.

**The sign is inconsistent in the repo:**
- `ROOT.md` says firm profit is concave, then that firms gain from variance. By Jensen's inequality, concave means they lose. It also makes wages convex, which would make workers the sellers.
- The experiments define firm profit as a maximum of straight lines, so it is convex by construction. They do not test whether real firms are convex.
- Worker income is convex there too. Without enough worker risk aversion, there is no natural buyer.

## Which firms could be concave?
**Ordinary price-taking firms cannot be, on production alone.** Suppose `Π(s) = max_x {A(x) + s·B(x)}`. The firm can always keep the inputs it would choose at the average `s`, and those earn exactly `Π(E[s])` on average. Hence `E[Π(s)] ≥ Π(E[s])`. Even a firm that cannot adjust is neutral, not concave. This holds for `s` as a price; profit as a function of an elasticity can have a different sign.

Concavity therefore needs something extra. A simulation using the repo's profit function (200,000 paths, 12 monthly steps, constant average `s`; penalty sizes are illustrative) gives:

| Firm type | Slope of profit on RV | Role |
|---|---|---|
| Flexible | +0.14 | Natural seller |
| Fixed inputs | 0.00 | Neutral |
| Flexible, but shortfalls are costly | +0.05 | Weaker seller |
| Fixed inputs, and shortfalls are costly | −0.13 | Natural buyer |
| Sold its flexibility to customers | −0.14 | Natural buyer |
| Forced to track `s`, paying for each change | −0.50 | Natural buyer |

Only the signs are meaningful, not the sizes.

**Candidates, strongest case first** (the ranking is a judgment):

1. **Outsourcers with committed prices and flexible client volumes.** The client holds the option to leave or shrink, so the provider is short it. IBEX's FY2026 [10-K](https://www.sec.gov/Archives/edgar/data/0001720420/000172042026000025/ibex-20260630.htm) reportedly describes committed pricing with limited inflation sharing, termination for convenience and mostly no minimum volumes. *This comes from an automated summary; check the filing before citing it.* A fixed price alone is only linear exposure: the client's option creates the concavity.
2. **Cash-constrained, labor-heavy firms.** Hedging has value when [external finance costs more than internal funds](https://ideas.repec.org/a/bla/jfinan/v48y1993i5p1629-58.html). [Large, inflexible labor costs amplify existing risk](https://econpapers.repec.org/RePEc:eee:jfinec:v:132:y:2019:i:2:p:497-518).
3. **Sellers of flat-rate AI plans.** Revenue is capped while usage cost is not. The exposure is to usage and compute cost, so it matches `s` only partly. Evidence so far is mostly [industry blogs](https://lyceum.technology/magazine/inference-cost-per-user-how-to-model-ai-feature-unit-economics/).
4. **Firms with convex tax bills.** Taxes are convex on average, though [concave in about 25% of cases](https://ideas.repec.org/a/bla/jfinan/v54y1999i6p2241-2262.html). This applies to all profit risk, not specifically to `s`.

**Not automatically concave:** firms with high firing costs. Being unable to adjust removes the gain from variance but does not create a loss. The loss appears only if they are *forced* to adjust or run short of cash.

**Consequence for the market:** firms may sit on both sides, with flexible adopters selling and constrained outsourcers buying. That does not depend on workers being the buyers.

**How to test it:** regress firm profit on RV of `s`, controlling for its level and trend, separately for (a) flexible and rigid firms and (b) constrained and unconstrained firms. Do not impose convexity. Expect a positive slope for flexible firms and a negative one for constrained, rigid firms. With 12 monthly observations, RV has a sampling error of about ±40%, so pool across firms and countries.

## Open questions
- Do flexible firms' profits really rise with RV, and are those gains available as cash?
- Can `s ≈ A/L` be shown to track the substitution rate, and could options on it exist?
- Should the contract settle on RV or on level variance?

## References for the seller analysis
- Caballero (1991), [On the Sign of the Investment-Uncertainty Relationship](https://economics.mit.edu/sites/default/files/publications/On%20the%20Sign%20of%20the%20Investment%20Uncertainty%20Relation.pdf). Opening pages read. Reviews Hartman (1972) and Abel (1983): price uncertainty raises a competitive firm's investment when profit is convex in prices, while the irreversibility literature finds the opposite. These results concern *investment*, not profit.
- Froot, Scharfstein and Stein (1993), [Risk Management: Coordinating Corporate Investment and Financing Policies](https://ideas.repec.org/a/bla/jfinan/v48y1993i5p1629-58.html). Abstract only.
- Donangelo, Gourio, Kehrig and Palacios (2019), [The Cross-Section of Labor Leverage and Equity Returns](https://econpapers.repec.org/RePEc:eee:jfinec:v:132:y:2019:i:2:p:497-518). Abstract only.
- Graham and Smith (1999), [Tax Incentives to Hedge](https://ideas.repec.org/a/bla/jfinan/v54y1999i6p2241-2262.html). Abstract only.
- Bartram (2006), [The Use of Options in Corporate Risk Management](https://www.emeraldinsight.com/insight/content/doi/10.1108/03074350610641929/full/html). Search excerpt only: about 15–25% of non-financial firms use options.
- HFS Research via [Analytics India Magazine](https://analyticsindiamag.com/it-services/bpos-are-ripe-for-ai-disruptiontheir-contracts-arent) (2026): headcount-based outsourcing models expected to fall from 42% to 28% in three years, and outcome or shared-revenue models to rise from 20% to 39%.
