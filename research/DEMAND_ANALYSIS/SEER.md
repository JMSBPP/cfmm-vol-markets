# Seer: what claims are available

_Snapshot of 2026-12-31 from Seer's own market search (3,198 markets returned; it reports 3,477). Payouts read from the [contract source](https://github.com/seer-pm/demo/tree/HEAD/contracts/src), not tested on-chain._

**Summary.** Seer has the right *types* of claim, including listed markets on US unemployment and on GPU rental cost, but almost no money in them. No listed market links the two. Its conditional markets make that link possible to build.

## Claim types and payouts
Every market also has an **Invalid** token, which takes the whole payout if the question cannot be answered.

| Type | What one unit pays |
|---|---|
| Categorical | 1 to the winning outcome, 0 to the rest |
| Multi-categorical | Split equally among all outcomes that occurred |
| Scalar | High: `(x − low)/(high − low)`. Low: the rest. Capped at the bounds |
| Multi-scalar | Each outcome's share of the total |
| Conditional | Pays in the *parent* market's outcome token, so it is worth 0 if that outcome fails |
| Futarchy | Used for DAO decisions; payouts not reviewed |

Results come from Reality.eth, with Kleros for disputes. In the source, anyone or any contract can create a market: the create functions have no permission check. Trading needs liquidity, which the creator usually has to supply.

## Relevant markets
| Topic | Markets | Range | Dates | Liquidity |
|---|---|---|---|---|
| US unemployment (BLS) | 4 scalar: 1 plain, 3 conditional on the 2026 House result | 2% to 15%; one conditional market uses 2.5% to 8% | October 2027 | $0 |
| France, Spain unemployment | 9 scalar; those listed are conditional on elections | 5-12%, 7-13% | 2027-2028 | $0 |
| **GPU rental cost** (Silicon Data H100 index) | 12 scalar, one per month | $1 to $6 per hour | January to December 2027 | about $100 each |
| AI capability (Epoch index) | 12 or more scalar, monthly | 130 to 300 points | 2027 | about $100 each |

No market was found on layoffs, payrolls or jobless claims.

**Overall liquidity is tiny:** about $12,000 across roughly 2,400 unresolved markets. One market holds more than $1,000. Only 304 of the markets are marked verified.

## Why this matters for `s = W / r`
- The H100 markets track something close to **`r`, the cost of AI capital**, for each month of 2027. It is raw GPU rental, not the cost of a given AI task, and it can also fall because AI demand is weak.
- The unemployment market covers `u`. No wage market was found, so `s` itself is not covered.

## The joint claim can be built
Earlier we needed a claim that pays when AI gets cheap **and** unemployment is high. Create a US unemployment scalar market whose parent is the H100 market's DOWN outcome. With a range of 2.5% to 8%, which we would choose, its High token would pay

\[
    \begin{aligned}
        \pi \, = \, \frac{6 - r_T}{5} \, \times \, \frac{u_T - 2.5}{5.5}, \qquad 1 \leq r_T \leq 6, \quad 2.5 \leq u_T \leq 8
    \end{aligned}
\]

Example: with GPU rental at $2 and unemployment at 6%, it pays 0.8 × 0.64 = 0.51. At $5 and 6%, it pays 0.2 × 0.64 = 0.13.

- **Better than the plain ladder:** a recession with expensive AI pays little.
- **Still not causal:** it pays when both happen, whatever the reason.
- **Not variance:** it covers levels at a date. Realized variance needs prices along the path.
- **Contracts allow it on paper:** the router splits and redeems from any parent outcome and does not check the parent's type. Not yet tried on a fork or on-chain; no listed market combines the two.
- **Dates can be aligned:** both an H100 and a US unemployment market exist for October 2027. The unemployment figure is published later, so the child resolves after the parent.

## Open problems
1. Someone must supply liquidity and take the other side.
2. A narrower range would react more: one point of unemployment moves the payout by 0.18 on a range of 2.5% to 8%, and by only 0.08 on the live market's 2% to 15%.
3. The Silicon Data index must still be published at the resolution date, or the market may resolve Invalid.
