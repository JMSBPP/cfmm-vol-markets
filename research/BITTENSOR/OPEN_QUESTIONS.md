# Open questions: variance claims on individual Bittensor subnets

_Tracked in #210. Tick a question here and there when it is settled._

Can a subnet be treated as a firm, so that a variance claim on its alpha token has a real economic basis? Scope: **individual subnets, not a basket.** None of the main tests has run yet.

## What already holds
- Subnets barely move together: average daily correlation 0.02 to 0.06 (128 subnets, August 2025 to May 2026).
- More volatile subnets tend to stay so: rank correlation 0.58 with the next month.
- 34 slots changed subnet in that window, so prices must be split at each change.
- In a constant-product model with a 0.05% fee, a claim settled on one price a day can be manipulated profitably unless it is very small.
- With a one-hour average price and a 20% daily cap, the safe payout on the 20th-deepest pool is about 130 TAO if other traders reverse 60% of a push, and about 30 if they reverse 50%. The earlier target of 1,000 TAO on 20 subnets fails.

## Settlement
- [ ] **B1. Do other traders push prices back?** Everything else depends on this. A 24-hour recording of all pools, once a minute, is running. The rules were written before any recorded price was opened. *Passes if* the hour-average reversal is above 30%, with at least 30 events in 10 subnets.
- [ ] **B2. Can 100 TAO of maximum payout be supported on at least 20 subnets?** This is the current bar. It follows from B1.
- [ ] **B3. Do small moves say anything about a large push?** The events are 1% moves; the risk is a 20% push.

## Subnets as firms
From Cochrane, *Financial Markets and the Real Economy*, section 5.1.
- [ ] **B4. Does investment predict a subnet's later variance**, beyond its price, depth and past variance?
- [ ] **B5. What counts as real investment?** Staking, buybacks and registrations can trade through the pool and move the price by arithmetic. Miner token sales are a proxy: they may be rewards cashed out, not chosen spending.
- [ ] **B6. Does investment predict later returns?** The theory expects lower returns after high investment.
- [ ] **B7. Is there enough history?** Revenue and miner sales cover only 2026, about 14 weeks for out-of-sample forecasts.

## Pricing
- [ ] **B8. Can a strike be forecast** better than by using last month's variance?
- [ ] **B9. Who would buy or sell it?** Subnet owners and miners are candidates. Not studied.

## Data
- [ ] **B10. Complete the daily price history.** The public archive node limits historical reads. Pool balances are saved for 2026-03-06 to 2026-12-30, which overlaps the saved prices (2025-08-01 to 2026-05-19); the overlap has not been compared in full, and days before 2025-08 are missing. Prices need three formulas: plain ratio, square-root price, then weighted ratio.

## Order
**B1, then B2.** If prices are not pushed back, a claim on a single subnet is not safe, whatever B4 shows.
