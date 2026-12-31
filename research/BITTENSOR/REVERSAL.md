# Do other traders push subnet prices back? (version 2)

Rules written 2026-12-31. Version 1 was fixed before recording began; this version replaces it **after recording began but before any recorded price was opened**. File times are the only proof, since neither version was committed.

## Why it matters
Largest safe payout in TAO, one-hour average price, 20% daily cap (`safe_size.py`; constant-product pool, attacker exits gradually, others trade back evenly over the hour):

| Share others reverse | 50% | 60% | 80% | 100% |
|---|---|---|---|---|
| Deepest subnet, normal daily gap 6% | 300 | 1,300 | 1,517 | 1,821 |
| 20th subnet, 6% | 30 | 131 | 153 | 184 |
| Basket of 20, equal weights | - | 11,753 | 13,715 | 16,461 |

Below about 50% nothing is safe. Above it, a single subnet still fails the 1,000 TAO on 20 subnets bar, but a basket clears it. **The user has since chosen individual subnets, so the test decides whether *small* single-subnet contracts can work.** The bar is 100 TAO on at least 20 subnets, set before any recorded price was opened. The 20th pool clears it at 60% reversal (about 131 TAO) but not at 50% (about 30), so the decision rule below is unchanged.

## Data
Pool TAO, alpha and weight for every subnet, once a minute, public node, first run 24 hours. Subnets without a stored weight are excluded. If the result is "cannot tell", record longer.

## Event and measure
- **Event:** a log price move of at least 1% between two *consecutive* minutes (55-75 seconds apart), in one of the 40 deepest pools at the start, with a complete following hour. Later moves in that subnet are ignored for 60 minutes.
- **Primary, `ρ̄`:** the share undone *on average over the hour*, computed as total signed reversal divided by total event size, not as a mean of ratios. The share undone at minute 60 is reported too.
- **Comparison:** the same signed 60-minute drift at matched quiet times in the same subnet, in units of the event size, is subtracted.

## Decision
90% interval, resampling subnets and hours. The hour-average that corresponds to 60% reversed by the end is 30%.
- **Not rejected:** the whole interval is above 30%, with at least 30 events in 10 subnets.
- **Rejected:** the whole interval is below 25%, which corresponds to 50%.
- **Cannot tell:** anything else.

"Not rejected" is not "safe". One-percent moves say little about a 20% push; real moves may carry news; and the same trader unwinding counts as reversal, so the measure can be too high.
