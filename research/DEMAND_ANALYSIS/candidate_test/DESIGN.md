# Candidate test: design (fixed before any regression was run, 2026-12-31)

**Question.** Which firm types lose (natural buyers) or gain (natural sellers) when the realized variance of the labor/AI substitution rate `s` is high?

**Variance.** `ln s = const + 2·ln(A/W)` (repo CES, elasticity 0.5). `A` = BOTZ, daily. `W` = US hourly earnings, which moves too slowly to affect daily variance, so `RV_s = 4·Σ(Δln A)²`. BOTZ is a robotics/AI equity ETF: a proxy, not a measured substitution rate.

| Group | Predicted sign | Membership |
|---|---|---|
| G1 outsourcers | − | IBEX CNXC TTEC TASK EXLS G CNDT TEP.PA |
| G2 cash-constrained, labor-heavy | − | Rule: labor-heavy SIC; prior-year (cash − long-term debt)/assets in bottom half of those firms |
| G3 flat-rate AI sellers | − | MSFT GOOGL CRM ADBE NOW WDAY INTU HUBS TEAM ZM DUOL FRSH; from 2023-01 only |
| G4 convex tax bill | − | Rule: prior-year operating income/assets within ±2%; seeded random sample of 200 for returns |
| G5 flexible labor (seller hypothesis) | + | UPWK FVRR MAN RHI KFRC KELYA ASGN TBI |
| Placebo: utilities | 0 | NEE DUK SO D AEP EXC XEL ED WEC ES |

Labor-heavy SIC: 5812, 7340-7349, 7360-7363, 7380-7389, 8000-8099, 8200-8299, 8300-8399, 8700-8744. G1 and G5 names are excluded from G2.

**Test A, market value (primary).** Monthly equal-weight group return less risk-free, on five Fama-French factors, `Δln A`, `RV_s` and market RV. Newey-West, 3 lags.

**Test B, profits.** Quarterly group median operating margin minus the median of all other firms, 4-quarter change, on 4-quarter changes in `RV_s`, market RV and `ln A`. Newey-West, 4 lags.

**Coefficients** are per one standard deviation of `RV_s`. Holm correction across the 5 hypotheses within each test, two-sided, 5%.

**Robustness (reported, never promoted to primary):** drop 2020-02 to 2021-06; use AIQ instead of BOTZ; use only the part of BOTZ's daily return not explained by the market.

**Verdict per candidate.** SUPPORTED: predicted sign and Holm p<0.05 in A, and predicted sign in B. CONTRADICTED: opposite sign and Holm p<0.05 in A or B. Otherwise NOT SHOWN. Report the minimum detectable effect (2.8 × s.e.).

**Ranking.** By verdict, then by the average of the A and B t-statistics in the predicted direction.

**Known limits.** Yahoo omits delisted firms (survivorship). Share prices react to expected, not realized, profits. Volatility and returns are mechanically linked, hence the market RV control and placebo.

## Amendment 1 (2026-12-31, before prices were downloaded or any regression run)
An independent audit of the related worker design found that 12-month RVs of BOTZ and SPY correlate 0.92, and that Newey-West p-values rejected a true null about 30% of the time there. The same weaknesses could apply here. Changes:
1. **Primary RV** is now the variance of BOTZ's daily return *not explained by SPY* (previously a robustness check). The original total RV is still reported, as `total_rv`.
2. **P-values:** the larger of the Newey-West p-value and a block-permutation p-value (2,000 draws; blocks of 3 months in A, 4 quarters in B). The permutation shuffles only the part of RV not explained by the controls. Holm uses this larger value.
3. The share of RV not explained by the controls is reported for every test.
Groups, predicted signs, controls, verdict rules and ranking are unchanged. The `t` used in the ranking is still the Newey-West one.
