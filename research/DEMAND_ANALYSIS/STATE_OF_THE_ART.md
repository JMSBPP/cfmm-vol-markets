# State of the art: volatility protocols and their critiques

_As of 2026-12-31. The statistics we ran are in [`DATA_AND_STATISTICS.md`](DATA_AND_STATISTICS.md). The seller theory is in [`root.md`](root.md)._

**Summary.** Protocols increasingly hide options behind simple bets, yield products and vaults. We found **no live protocol that settles realized variance against a fixed strike on-chain**. This rests on a limited search, so it is a lead, not proof.

## Who is doing what
| Protocol | What the user sees | What is hidden | Status |
|---|---|---|---|
| [Panoptic vaults](https://panoptic.xyz/blog/panoptic-new-vault-UI) | A deposit into a named strategy | Option trades and hedging. `volUSDC` buys options and hedges ETH | V2 paused after an exploit |
| [Panoptic covered calls](https://panoptic.xyz/blog/panoptic-new-pccs) | A selling range and possible earnings | Strike and expiry | Launched 2026-11-24; V2 paused |
| [Volmex](https://volmex.finance/venues) | A perpetual on a volatility index | The options surface, as one number | Live on gTrade, Orderly/Raydium, Bitfinex |
| [Polymarket on Volmex](https://finance.yahoo.com/news/polymarket-makes-bitcoin-ether-volatility-113715386.html) | Yes/no: will volatility reach a level? | Same | Launched January 2026 |
| [GammaSwap V2](https://gammaswap.com/blog/transitiontov2) | "80c Up": win 20c or lose 80c | Greeks | Launch not confirmed |
| [Euphoria](https://www.blocmates.com/articles/euphoria-speculation-simplified-to-a-single-tap) | Tap a price square | Strike, expiry, Greeks | [Reported live in 2026](https://www.rootdata.com/projects/detail/euphoria%20finance?k=MTU4NzY%3D) |
| [Rysk V12](https://www.blocmates.com/articles/how-to-sell-better-rysk-edition) | Target price, date, upfront premium | Pricing, by market makers | Live; [about $41M deposited](https://defillama.com/protocol/rysk-v12) |
| Squeeth (Opyn) | ETH² perpetual | Options | [Shut down November 2024](https://medium.com/opyn/squeeth-has-shutdown-a8a3c2869eaa) |

- **Volmex uses implied volatility from an index**, not realized variance. Its Hyperliquid listing is disputed: [CoinDesk's report](https://cryptonews.net/news/market/33470826/) says it launched on 2026-09-21, while Volmex's page says "coming soon".
- **Variational's "swaps"** [track total return](https://www.kucoin.com/news/flash/variational-launches-swap-products-to-address-rwa-trading-pain-points), not variance.
- **Closest precedent:** [Feldmex](https://blog.chain.link/how-to-calculate-price-volatility-for-defi-variance-swaps/), a 2020 hackathon variance swap with a capped payout.

## Market size
- On-chain options traded [about $1.44B in 30-day notional](https://blockscholes.com/research/the-renaissance-of-onchain-options) in mid-2026. Derive had 79% of it, helped by incentives.
- Block Scholes says Polymarket's volatility markets "failed to attract much volume".

## Critiques
**Squeeth, by Eric Falkenstein**
- It is ["a sequence of forward-starting one-day variance swaps"](https://falkenblog.blogspot.com/2024/05/guillaume-lamberts-panoptic.html), not a variance swap: if volatility looks cheap today, tomorrow's price resets.
- Held for longer than a day, it is ["a position on gamma, but neutral on volatility"](https://efalken.substack.com/p/squeeths-a-really-bad-idea).
- That exposure is not seen off-chain "because no one wants it". He gives no volume data.
- As a hedge for liquidity providers, he estimates it takes about five times their initial capital.

*Our reading:* right on structure. Ignoring interest and jumps, delta-hedged Squeeth earns `∫ N·S²·(σ²_realized − f_t) dt` with a floating strike `f_t`; a variance swap earns `N·(σ²_realized − K)` with a fixed one. His "no demand" applies to the daily-reset contract, not to variance swaps in general.

**Panoptic**
- *Falkenstein:* a seller of an out-of-the-money put earns nothing unless the price comes near the strike, which he doubts retail sellers will like.
- *Security:* V2 was exploited on 2026-12-18 for about $438,000 through [three chained premium-accounting bugs](https://panoptic.xyz/blog/december-18-exploit-post-mortem). The post-mortem describes only the Uniswap V3 pools as affected.

**AMM-based volatility.** GammaSwap moved its focus from this to binary bets, [citing](https://gammaswap.com/blog/transitiontov2) slow price discovery, inefficient capital and complexity.

**Options as a product.** Derive's Sean says starting with Greeks, expiries and strikes means ["the audience is already narrow"](https://castlelabs.io/research/the-builders-view-on-onchain-options).

## Is there demand for variance at all?
- **In equities, yes.** A [CFTC study](https://www.cftc.gov/sites/default/files/idc/groups/public/@economicanalysis/documents/file/oce_volderivatives.pdf) found over $2B of gross vega in index variance swaps in 2014. Asset managers were net long and dealers net short.
- **Selling it is dangerous.** Dealers took [heavy losses in late 2008](https://www.risk.net/node/1518182), mainly on single stocks.

## Why the market looks like this
Our judgment, in order:
1. On-chain, few parties are natural sellers of variance.
2. Short variance has unbounded losses, so it needs heavy collateral or caps.
3. Fixed terms split liquidity; perpetuals lose the fixed strike.
4. Retail users want direction or yield, while holding long variance usually costs money.

## Possible gap
A fixed strike against realized variance, settled on-chain and reusable in other contracts. **It has no proven buyer or seller yet.**

## How far the sources were checked
- **Read directly:** Falkenstein's two posts, the Panoptic, GammaSwap and Volmex pages, Castle Labs, the start of Block Scholes, and parts of the CFTC study.
- **Second-hand or partial:** Euphoria, Rysk, Feldmex, the risk.net article.
- **Blocked:** Opyn's shutdown post, so its own reasons are unknown.
- **Not established:** the current status of Smilee, Infinity Pools and Opyn Markets.
