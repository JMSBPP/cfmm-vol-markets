# Homomorphism between Algebra tick-variance and Premia implied-volatility

**Question.** Is there a *pure, stateless* function mapping between the Algebra Integral
volatility-oracle plugin's `TickVarianceValue` (variance over ticks) and the Premia Labs
`VolatilityOracle.getVolatility` return (parametric, over prices, `UD60x18`) that works for
*all* values without touching state?

**Verdict (short).**
- A pure **unit-scaling homomorphism** (tick² ↔ log-price² variance, then ↔ `UD60x18`) **exists** and is total/exact.
- A pure **semantics-preserving bijection** between the two *objects* **does not exist**. Three independent obstructions (below), with a concrete counterexample.
- A pure **model-conditioned embedding** (Algebra realized → Premia ATM *total implied variance*) exists only under explicit assumptions (Brownian bridge, ATM, flat smile, zero variance-risk-premium). It is not invertible and not pathwise exact.

No repo code was modified. Numeric checks ran only in `/tmp/research-vol-homomorphism/`.

---

## 1. Primary sources

| Side | File |
|---|---|
| Premia interface | `.tmp/v3-contracts/contracts/oracle/IVolatilityOracle.sol` |
| Premia impl | `.tmp/v3-contracts/contracts/oracle/VolatilityOracle.sol` |
| Premia storage/params | `.tmp/v3-contracts/contracts/oracle/VolatilityOracleStorage.sol` |
| Premia tests | `.tmp/v3-contracts/test/oracle/VolatilityOracle.t.sol` |
| Algebra plugin oracle | `node_modules/@cryptoalgebra/volatility-oracle-plugin/contracts/libraries/VolatilityOracle.sol` |
| Algebra plugin iface | `node_modules/@cryptoalgebra/volatility-oracle-plugin/contracts/interfaces/IVolatilityOracle.sol` |
| Algebra vendored copy | `src/solidity/vendored/volatility-oracle-plugin/AlgebraVolatilityOracleLib.sol` |
| Algebra tick math | `node_modules/@cryptoalgebra/integral-core/contracts/libraries/TickMath.sol` |
| Repo Plank mirror | `src/Variance/{TickVariance,RealizedVariance,ImpliedVariance,InputVariance}.plk` |
| Repo Premia consumer | `src/utils/protocol_integrations/PremiaLabsConsumer.plk` |

---

## 2. Premia `getVolatility` — exact type & semantics

Signature (`IVolatilityOracle.sol:61-66`):
```solidity
function getVolatility(address token, UD60x18 spot, UD60x18 strike, UD60x18 timeToMaturity)
    external view returns (UD60x18);
```
It is **not a scalar statistic**. It evaluates an **SVI (Stochastic Volatility Inspired)
implied-volatility surface** (`VolatilityOracle.sol:152-225`):

- Log-moneyness `k = ln(strike/spot)` (`:176`).
- Per-token stored SVI raw params `tau, theta, psi, rho` (slices), interpolated/extrapolated in `T` (`:182-216`).
- `phi = psi/theta`; total implied variance
  `w(k,T) = theta/2 · (1 + rho·phi·k + sqrt((phi·k + rho)² + (1 − rho²)))` (`:218-223`).
- **Returns annualized implied volatility** `sigma = sqrt(w / T)` as `UD60x18` (`:225`).

Key consequences:
- Output depends on `(spot, strike, T)` **and** stored fitted params → a pure function of the
  returned value alone cannot recover the inputs or the smile.
- **At-the-money** (`k = 0`): the sqrt term `= sqrt(rho² + 1 − rho²) = 1`, so `w(0,T) = theta(T)`
  exactly (verified numerically for ρ ∈ {−0.9, 0, 0.5}). ATM total implied variance = the `theta` slice.
- It is **implied** (forward-looking, fitted), not realized.

---

## 3. Algebra `TickVarianceValue` — exact type & semantics

- Underlying accumulator: `uint88 volatilityCumulative` (`VolatilityOracle.sol:23`).
  Repo mirror: `const TickVarianceValue = u88` (`src/Variance/TickVariance.plk:6`).
- Per-interval update `_volatilityOnRange` (`VolatilityOracle.sol:284-308`) accumulates
  `Σ_{t=1..dt} (tick(t) − avgTick(t))²`, linearly interpolating tick and its window-average,
  resampled to 1-second frequency.
- Getter `getAverageVolatility` (vendored `AlgebraVolatilityOracleLib.sol:195-233`):
  `(lastCumulative − cumulativeAtStart) / WINDOW`, with `WINDOW = 1 days = 86400` (`:16`).
- Repo formula (`src/Variance/RealizedVariance.plk`, comment):
  `σ_RV(W) = (1/W_len) · Σ (s(W_idx) − s_μ(W))²`.

**This is the variance of the tick LEVEL around its window mean — NOT the variance of tick
changes (squared log-returns).** Units: tick². It is a *realized* path statistic.

Tick↔price: `price = 1.0001^tick` (`integral-core/.../TickMath.sol:7`), so
`log-price = tick · ln(1.0001)` and `ln(1.0001)² ≈ 9.999e-9`.

---

## 4. What IS a pure homomorphism (units)

The deterministic unit chain is a genuine, total, structure-preserving (linear) map:
```
A_tick²  --× ln(1.0001)²-->  variance in log-price²  --×1e18-->  UD60x18
```
This is pure, stateless, exact up to integer rounding, and defined for every `u88`. It converts
**units**, not **meaning**. (Variance→volatility additionally needs `sqrt`; annualization needs a
time factor — both pure.)

---

## 5. What is NOT (three obstructions to a semantics-preserving bijection)

### 5.1 Level-variance ≠ increment-variance (path-dependent) — counterexample
Algebra stores `A = (1/T)Σ(s_t − s̄)²`. Premia's variance is of *increments*. Two paths with the
**same** `A` but **different** increment variance:
```
p1 = [0,6,6] : A = 8.0 , Σ(Δs)²/T = 18
p2 = [0,6,0] : A = 8.0 , Σ(Δs)²/T = 36
```
(verified in `/tmp/research-vol-homomorphism/check.py`). Hence **no function of `A` alone** can
recover return variance. A pointwise homomorphism is impossible.

They relate only **in expectation under a model**. For a driftless random walk / Brownian motion
with per-second increment variance σ²:
```
E[A] = σ² · (T² − 1) / (6T)   ≈ σ²·T/6      (Brownian bridge identity)
```
MC check: `E[A]/T = 0.16706` vs theory `(T²−1)/(6T²) = 0.16667` (T=2000, 3000 paths).

### 5.2 Realized ≠ implied
Even with increment variance, Premia returns *implied* vol from fitted SVI params, separated from
realized by the **variance risk premium**. No pure map realized→implied holds for all states.

### 5.3 Scalar ≠ surface
A single Algebra scalar cannot determine Premia's smile (`psi, rho`) or term structure (`tau, theta`).
The reverse direction (Premia→Algebra) is an *evaluation* requiring a choice of `(k, T)` and discarding
smile information — not invertible.

---

## 6. The implementable model-conditioned embedding

Under **Brownian bridge + ATM + flat smile + VRP = 0**, a pure formula maps Algebra's `A` to Premia's
ATM **total implied variance** over the same window:
```
w_ATM = σ²·T ≈ 6 · A · ln(1.0001)²          (T cancels; discrete correction (T²−1)/T²)
```
and to annualized volatility `sigma = sqrt(w_ATM · Y / T)` (`Y` = seconds/year). This is pure and
total, but **model-conditioned, not pathwise exact, and not invertible**. It is an *embedding*, not an
isomorphism.

The repo already has the interface bridge: `PremiaLabsConsumer.plk` converts tick→`UD60x18` price and
window→`T`; `ImpliedVariance.plk` evaluates at `{strike, expiration}`. The missing piece is precisely
this value-level bridge.

---

## 7. Open decisions (see grilling session)
1. Which mapping is the goal: unit homomorphism, model-conditioned ATM embedding, or (impossible) full bijection?
2. Meaning of "works for all": total on all `u88`, or valid oracle states only?
3. Accept Brownian factor 6, VRP=0, ATM/flat-smile assumptions?
4. Direction(s) and rounding/precision budget.