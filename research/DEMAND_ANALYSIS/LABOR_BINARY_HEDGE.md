# Hedging unemployment with binary labor claims

_As of 2026-12-31. Market data is a snapshot and will date quickly._

\[
    \begin{aligned}
        s_{L/K_{\text{AI}}} \, &\equiv \, \frac{W}{r_{K_{\text{AI}}}}
    \end{aligned}
\]

**Claim tested.** The effect on unemployment of changes in `s` can be hedged with a portfolio of binary claims on labor outcomes.

**Verdict.** Binary claims can hedge **unemployment itself**, exactly in principle. They cannot isolate the part **caused by `s`**. Today's markets are too thin to build it at useful size.

## Corrections to the formulas
**1. A payoff replicates a change, not a slope.** `Δ(L/N)/Δs` is a sensitivity; a portfolio pays an amount. With `u = 1 − L/N`:

\[
    \begin{aligned}
        u_T \, = \, K_0 \, + \, \delta \sum_{i=1}^{n} \mathbb{I} \, \{ u_T \geq K_i \}, \quad K_i = K_0 + i \, \delta
    \end{aligned}
\]

US unemployment is published in steps of 0.1 points, so with `δ = 0.1` this is **exact** between the lowest and highest strike. Above the top strike the hedge stops growing.

**2. The weights are an income loss.** Average pay per member of the labor force is `(1 − u)·W`. For small changes, the loss per point of unemployment is

\[
    \begin{aligned}
        w_i \, = \, \delta \, \Big ( W \, + \, (1-u) \, \Big | \frac{d W}{d u} \Big | \Big )
    \end{aligned}
\]

**3. The wage sign is reversed, if `L/N` is the employment rate.** Wages tend to be *higher* when employment is higher:

\[
    \begin{aligned}
        \frac{\Delta W}{\Delta (L/N)} \, > \, 0
    \end{aligned}
\]

The "wage curve" literature puts the elasticity of pay to *unemployment* at [about −0.1](https://www.nber.org/papers/w11338.pdf); its US version is disputed. The negative sign holds for `u`, or along a fixed labor demand curve when wages are pushed up. The split `W = slope × (L/N) + others` is a local approximation, not an identity.

**4. `s` and employment move each other.** `s` contains `W`, and `W` depends on `L/N`. In a simple log model (labor demand elasticity 0.5; pay elasticity to employment 1, illustrative):

| Cause | Employment | Wage | `s` | Employment change / `s` change |
|---|---|---|---|---|
| AI gets 10% cheaper | −3.3% | −3.3% | +6.7% | −0.5 |
| Wages pushed up 10% | −3.3% | +6.7% | +6.7% | −0.5 |
| Demand slump | −3.3% | −3.3% | **−3.3%** | **+1.0** |

Employment falls equally in all three, yet `s` rises or falls depending on the cause. So `Δ(L/N)/Δs` is not one number. The AI driver to use is the cost of AI, `r`, not `s`.

## Corrected claim

\[
    \begin{aligned}
        \text{Loss}_T \, \approx \, \sum_i w_i \, \mathbb{I} \, \{ u_T \geq K_i \}, \qquad \Delta u_T \, = \, \beta_{r} \, \Delta \ln r_{K_{\text{AI}}} \, + \, \epsilon_T
    \end{aligned}
\]

- The portfolio covers all of `Δu`, including recessions (`ε`). That may suit workers, but it is an **unemployment hedge, not an AI hedge**.
- To cover only the AI part, a claim must also depend on AI, for example "unemployment above 5% *and* AI cost down 30%". None is listed, but one could be built on Seer from its GPU-rental and unemployment markets: see [`SEER.md`](SEER.md).
- `β_r` is not estimated. Our survey power check suggests it would be hard to detect.
- National unemployment is not one worker's risk. An AI-exposed worker can lose a job while `u` is flat.
- This hedges the *level* of unemployment, not its variance. Variance would need claims on the path.

## What trades today
| Market (Polymarket) | Strikes | Liquidity shown | Volume |
|---|---|---|---|
| December US unemployment rate | ≤3.8 to ≥4.2%, every 0.1 | $66,443 | $15,164 |
| How high will US unemployment go in 2026? | 5.0, 5.5, 6, 7, 10% | $27,723 | $615,002 |
| Jobs added in December | seven ranges | $31,203 | $17,708 |
| Tech layoffs up or down in 2026 | one | $359 | $26,123 |

- **Shown liquidity overstates what can be bought.** On the jobs market, $0 to $99 per range could be bought within 3 cents of the middle price. The unemployment books could not be read.
- **Short horizon.** The exact ladder covers one month's report and stops at 4.2%. The long-dated one has wide gaps.
- **Seer:** has US unemployment markets for October 2027, all with **zero** liquidity.
- **Kalshi:** could not be reached.
- **Opinion** (BNB Chain): [described](https://www.assymetrix.com/learn/polymarket-alternative-platforms-6) as focused on macro, jobs included. No figures checked.

## Which protocol is easiest to build on?
| Protocol | Chain | Can a contract hold and trade it? | Labor liquidity |
|---|---|---|---|
| **Seer** | Gnosis, Ethereum, Optimism, Base | **Best fit.** Outcomes are [wrapped as ERC-20 tokens](https://seer-3.gitbook.io/seer-documentation) and trade on an AMM. Also has *scalar* markets, which pay in proportion to the rate | None |
| **Polymarket** | Polygon | Good. Its [exchange code](https://github.com/Polymarket/ctf-exchange-v2) accepts orders signed by contracts (EIP-1271), "smart contract wallets or vaults". Matching needs Polymarket's operator, so a contract cannot trade in one transaction | Most found, still thin |
| **Opinion** | BNB Chain | Partial. A Safe holds funds; orders are signed by a key and matched off-chain | Unverified |
| **Limitless** | Base | Partial. Only key-signed orders are documented | None found |

- Polymarket moved new markets to a "Protocol V2" with a [separate position contract](https://docs.polymarket.com/migrate/polymarket-v2/api-integrations). The docs page could not be opened directly, so check that contract-signed orders still work there.
- No protocol was found that already packages a portfolio of prediction-market claims the way Panoptic packages option legs.
- **A scalar claim may replace the whole ladder.** One Seer market on the unemployment rate pays linearly between two bounds.

## Suggested design
1. A vault takes a deposit and a target loss, and computes the weights `w_i`.
2. An adapter per venue: Seer first (one transaction, ERC-20), Polymarket second (signed orders).
3. Liquidity has to be supplied, since none exists on Seer. **Who sells unemployment protection is still the open question.**
