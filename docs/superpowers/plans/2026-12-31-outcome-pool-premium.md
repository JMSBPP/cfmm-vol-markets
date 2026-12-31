# Outcome Pool Premium Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Post a pool of two outcome tokens (AI capability / US unemployment) on our protocol, run a price path through it, and establish what the premium it charges tells us.

**Architecture:** Reuse the instrument test's setup and exact-premium functions. Replace its GBM path with a *belief* path: two correlated outcome-token prices that stay between 0 and 1. Convert premium back into volatility, then combine three pools into a correlation.

**Tech Stack:** Foundry, Solidity 0.8.26, Plank harness, Panoptic V2 and Uniswap V4 from `.bytecode`, CavalRe `FloatLib`.

**Spec:** the Design section below. Background: `research/DEMAND_ANALYSIS/OUTCOME_POOL_VARIANCE.md` on branch `research/perfect-world-scenario-impl`.

## Design
Reviewed by a Reality Checker and a Solidity engineer on 2026-12-31. This version answers their findings and has not been re-reviewed.

**Tokens.** `X` = Epoch AI index UP, `Y` = US unemployment High. Pool price `P = X/Y`. Start: `X = 0.35` (Seer quote, 2026-12-31), `Y = 0.27` (illustrative: 4.0% on Seer's 2.5-8% range).

**Path.** Prices are martingales inside (0, 1):

`X' = X + 0.038·X(1−X)·Z1`, `Y' = Y + 0.036·Y(1−Y)·(ρ·Z1 + sqrt(1−ρ²)·Z2)`, clamped to [0.02, 0.98]

The factors 0.038 and 0.036 are illustrative; each token moves about 2.5% per step. All results are **per step**. Calling a step "a day" is an assumption, since the test clock advances 600 seconds.

**What the premium should mean.** `Premium.md` states a goal of `G·(σ²_RV − σ²_K)`. The code charges a fee on every move that *happened*, so the premium grows with the size of moves: per step it is proportional to `E[2·sinh(|r|/4)] ≈ σ·sqrt(2/π)/2`. It reads as a **volatility per step**, not a variance and not a forecast. Volatilities must be squared before pools are combined:

`corr(X, Y) = (σ²_X + σ²_Y − σ²_XY) / (2·σ_X·σ_Y)`

**Questions**
| | Question | Pass |
|---|---|---|
| Q1 | Is each move charged exactly on this pool? | within 0.001% (`PREMIA_TOLERANCE`) |
| Q2 | Does the premium read as the path's volatility per step? | within 5%, at three volatility levels |
| Q3 | Does it agree with the protocol's own variance? | within 15% (`VOLATILITY_TOLERANCE`) |
| Q4 | Do three pools recover the correlation we put in? | within 0.17 (4 × 0.042) |
| Q5 | Blind spot: **trading frequency** | same squared moves in 1, 4 and 16 steps cost 1 : 2 : 4, within 1% |
| Q6 | Blind spot: **jumps** | one move of 720 ticks costs 0.40 of six moves of 300, within 1%, for about the same squared moves |
| Q7 | Blind spot: **direction** | trend and back-and-forth cost the same within 0.001%, while protocol variance differs at least 5 times |

Q5-Q7 are expected limits. Confirming them on the contracts shows how the premium must *not* be read.

**Not in scope:** real Seer tokens and resolution (next plan, on a Gnosis fork), liquidity, pricing `σ_K`, changing `src/`. Tokens are the test's `SettledToken`, so results concern price behavior only.

## Global Constraints
- Worktree `.worktrees/research-outcome-pool-premium`, branch `research/outcome-pool-premium`, from `origin/develop` at `d654344e`.
- No changes under `src/`, `lib/` or existing tests. Do not run `just plank-toolchain`: it repoints the shared compiler. `plank-target` is a local link; never commit it.
- Constants in the new test file: tick spacing 60, premium rate 3000. `STEPS` (6), `WINDOWS` (128), `SECONDS_PER_STEP` and tolerances are imported.
- Every forge command: `nice forge test --offline --fuzz-seed 4880 --gas-limit 20000000000`. The baseline used 451M gas per 128 windows; the default limit is 1,074M.
- Average over windows inside external calls (`this.f(...)`), as `PremiaVolatility.t.sol` does, so each call frees its memory.
- Tests are fixed cases, not fuzz tests: the baseline showed fuzz tests running once.
- Commit only if the user has authorized commits.

## Review Focus
- Token order: V4 sorts by address. `numeraire` sorts first, so the pool tick is `−ln(P)`. A wrong sign passes every symmetric test (Task 2).
- Initializing at tick 0 and then moving to the start puts a false jump in the variance history (Task 2).
- A second pool started without undoing the first shares its liquidity (Task 4).
- Totals kept in storage are erased by `revertToState` (Tasks 2, 4).
- A clamped token price understates volatility: count clamps and report them (Task 1).

---

### Task 0: Baseline — DONE 2026-12-31
Both instrument tests pass in this worktree (`~/.cache/outcome-pool/baseline.log`): 1 run each, 44 seconds with compilation.

### Task 1: Belief path
**Files:** Create `test/utils/BeliefPathGenerator.sol`; Test `test/utils/BeliefPathGenerator.t.sol`

**Consumes:** `fromLogPriceToTick`, `RandomLib.randomNormal`, `FloatLib.log`, `normTickVal`.
**Produces:**
- `struct BeliefParams { Float x0; Float y0; Float volX; Float volY; Float rho; }`, `defaultBeliefs(Float rho)`, `scaled(BeliefParams memory, Float factor)`
- `struct BeliefTicks { int24[] x; int24[] y; int24[] xy; uint256 clamped; }`: ticks of `ln X`, `ln Y`, `ln(X/Y)`, each of length `steps + 1`, from the *same* draws
- `beliefTicks(uint256 seed, BeliefParams memory p, uint256 steps, int24 tickSpacing) pure returns (BeliefTicks memory)`
- `sumSquares(int24[] memory ticks) pure returns (uint256)`

- [ ] **Step 1: Failing tests** (statistics over 1,000 windows, in external batches of 100)
```solidity
function test__unit__StartTicks() public pure;  // x -10498, y -13093, xy +2595, each within 60
function test__unit__RatioIsDifferenceOfLegs() public pure;  // |xy - (x - y)| <= 120 at every step
function test__unit__StepSize() public view;    // rms step of x in [230, 270], of y in [240, 290]
function test__unit__CorrelationIsTheInput() public view;  // rho -0.6, 0, 0.6: within 0.06
function test__unit__ClampIsCounted() public pure;  // volX = 5: clamped > 0; default: clamped == 0 over 100 windows
```
- [ ] **Step 2:** They fail to compile. **Step 3:** Implement. Seeds `keccak256(abi.encode(seed, step, uint8(0)))` for `Z1` and `uint8(1)` for `Z2`; keep prices as `Float` and round only the output ticks. **Step 4:** Tests pass. **Step 5:** Commit.

### Task 2: Post the pool and read the premium (Q1, Q2, Q3)
**Files:** Create `test/behavior/measure/payoffs/OutcomePoolPremium.t.sol`

**Consumes:** Task 1; from `PayoffMeasure.t.sol`: `SettledToken`, `IPremiumRateSetter`, `IInstrumentExecutionHarness`, `IPanopticPoolPremia`, `WINDOW_TIMESTAMP_PACK_SELECTOR`, `strikeStripLiquidity`, `premiaOnDisturbance`, `premiaOverSqrtPrice`, `premiaRate`, `expectedPremia` and the constants. Import them; do **not** inherit `PayoffsMeasureTest`, which would rerun its tests.
**Produces:** `contract OutcomePoolPremiumTest is BaseTest` with
- `struct Posted { address pool; address owner; uint256[] ids; uint128 liquidity; }`
- `postOutcomePool(int24 startTick) internal returns (Posted memory)`; takes *pool* ticks
- `poolTicks(int24[] memory ticks) internal view returns (int24[] memory)`: the only place that negates, when `numeraire < underlying`
- `runPath(Posted memory, int24[] memory poolTicks_) internal returns (uint256 premia, uint88 protocolVariance)`
- `volatilityFromPremium(uint256 premiaPerStep, uint128 liquidity, uint24 rate) pure returns (uint256 volX18)`: `premium · den/num / liquidity · 2 / sqrt(2/π)`

- [ ] **Step 1: Failing tests**
```solidity
function test__unit__XRisingMovesThePoolTheRightWay() external;  // X up 300 ticks: pool tick falls 300 and only currency0 is owed
function test__unit__EveryMoveIsChargedExactly() external;       // Q1, 128 windows
function test__unit__PremiumReadsAsVolatilityPerStep() external; // Q2, volatility scaled by 0.5, 1 and 2: assertApproxEqRel(..., 0.05e18)
function test__unit__PremiumAgreesWithProtocolVariance() external; // Q3: premia against expectedPremia(ctx, mean readTickRealizedVariance)
function test__unit__NoNewsNoPremium() external; // equal ticks: 0. Then +300, -300 in the same test: greater than 0
```
- [ ] **Step 2:** They fail to compile.
- [ ] **Step 3:** Implement in this order, because the pool and observer initialize on the first `set_tick`: tick spacing, premium rate, `setPair`, `setPoolManager`, `setPositionManager`, **outer snapshot**, `set_tick(startTick)`, harness `setIO`/`setSys`, `postInstrument`, **inner snapshot**. Do not use the `InitializedMarket` modifier; it hard-codes tick 0. For Q3 set `processTag = GBM` and `localVariance` from the path's own mean squared step. Each step: sync `sys`, warp, `set_tick`, read what is owed.
- [ ] **Step 4:** Tests pass. **Step 5:** Commit.

### Task 3: What the premium cannot see (Q5, Q6, Q7)
**Files:** Modify the same test. All paths are fixed tick arrays, alternating up and down unless stated.

- [ ] **Step 1: Failing tests**
```solidity
function test__unit__PremiumDependsOnTradingFrequency() external; // 1 x 1200, 4 x 600, 16 x 300: ratios 1 : 2 : 4 within 0.01e18
function test__unit__JumpsCostLessThanSteadyMoves() external;     // 1 x 720 against 6 x 300: 0.40 within 0.01e18
function test__unit__TrendAndChopCostTheSame() external;          // 6 x +300 against +,-,+,-,+,-: PREMIA_TOLERANCE; variance ratio > 5 and within 5% of realizedVarianceOnPath's ratio
```
- [ ] **Step 2:** Fail. **Step 3:** Implement with `runPath`, reverting to the inner snapshot between paths. **Step 4:** Pass. **Step 5:** Commit.

### Task 4: Correlation from three pools (Q4)
**Files:** Modify the same test.

- [ ] **Step 1: Failing tests**, one per input so each reports separately
```solidity
function test__unit__CorrelationNegative() external; // rho -0.6: assertApproxEqAbs(fromPremia, rho, 0.17e18)
function test__unit__CorrelationZero() external;     // rho 0
function test__unit__CorrelationPositive() external; // rho +0.6
```
- [ ] **Step 2:** Fail. **Step 3:** For `x`, `y`, `xy` in turn: revert to the *outer* snapshot, retake it, post at that pool's start tick, run the same 128 seeds. Keep totals in memory. Combine squared volatilities. **Step 4:** Pass. **Step 5:** Commit.

### Task 5: Results
**Files:** Create `research/OUTCOME_POOL_PREMIUM.md`

- [ ] **Step 1:** Run the whole contract in the background; log to `~/.cache/outcome-pool/run.log`.
- [ ] **Step 2:** One page: Q1-Q7 with the measured number, pass mark and verdict; what the premium means in plain words ("over this window the AI/unemployment price moved about S% per step"); how it must not be read; and that tokens were stand-ins. Report failures as failures.
- [ ] **Step 3:** Commit.
