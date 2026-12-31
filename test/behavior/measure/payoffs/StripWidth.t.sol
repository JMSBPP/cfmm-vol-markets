// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import "./HedgedStrip.t.sol";

/*
Can a strip whose width comes from possible outcomes pay for Panoptic's opening fee and interest?  (issue #208, P5)

WHAT A WIDTH MEANS HERE. The price is a ratio of two expected payouts: X = (AI index - 130) / 170 and
Y = (unemployment% - 2) / 13. A range of ticks is a range of X / Y. It does not pin down X and Y separately: the same
ratio is reached by more AI or by less unemployment. "Unemployment 3% to 8%" therefore assumes that X stays at 0.35.

RANGES, fixed on 2026-12-31 before the first run (pool ticks are of X / Y or its inverse; start: X = 0.35, Y = 2/13)
  Unemployment   unemployment 3% to 8%, X fixed           ratio 0.76 to 4.55   ticks  -2766 to 15152
  Box            unemployment 3% to 10%, index 150 to 270 ratio 0.19 to 10.7   ticks -16546 to 23709
  Steps30        2 standard deviations over 30 steps at 2.69% per step         start +-  2951
  Steps90        the same over 90 steps                                        start +-  5112
  Steps270       the same over 270 steps                                       start +-  8854
  Maximum        what the protocol asks for today, as reference                start +-122820
The strip needs an even number of spacings of 60 and its middle on a spacing, so ranges are rounded to that.

PATHS: 4 paths of 270 steps of news, at the two volatilities of HedgedStrip.t.sol. 1% pool fee.
MEASURED on the contracts: opening and closing fees, interest, strip, premium, hedge trade (as in HedgedStrip.t.sol).
COMPUTED: the cost of hedging outside the pool, 0.3% of the measured hedge trade. No such venue exists on chain.

PASS MARKS, fixed before the first run
  W1  a step inside all four legs pays the exact formula within 0.1%: gain, premium and hedge trade, both sides
  W2  a step outside all four legs pays less than 0.1% of what the formula would pay, for the same three
  W3  the opening fee is 0.03% of the notional, and for ranges centred on the start the notional is within 5% of
      2 sinh(w / 2) per unit of liquidity * sqrt(price), w being the half-width in log ratio
REPORTED AS A FINDING, not asserted: whether each side covers the opening fee, the closing fee and interest.
*/

uint256 constant PATHS = 4;
uint256 constant PATH_STEPS = 270;
uint256 constant CHUNK = 15;

struct Totals2 {
    // inside, outside, partly inside
    uint256[3] steps;
    // [long, short] sums over all steps, and what the formula gives if the strip had no edges
    Sums[2] measured;
    Sums[2] formula;
}

struct State {
    Reading l;
    Reading s;
    uint256 sqrtPrice;
}

interface IWithdraw {
    function withdraw(uint256, address, address, uint256[] calldata, bool) external returns (uint256);
    function getPoolData() external view returns (uint256 depositedAssets, uint256 insideAMM, uint256 creditedShares, uint256 utilization);
}

contract StripWidthTest is HedgedStripSetup {
    // inside all legs: [innerLow, innerHigh]. Outside all legs: beyond [outerLow, outerHigh]
    int24 innerLow; int24 innerHigh; int24 outerLow; int24 outerHigh;
    int256[2] opening;
    int256 notional;

    // ============================= A strip on a chosen range ==========================================

    function start() internal view returns (int24[] memory ticks) {
	ticks = path(FloatLib.ONE, 0);
    }

    function path(Float factor, uint256 seed) internal view returns (int24[] memory) {
	BeliefTicks memory t = beliefTicks(
	    uint256(keccak256(abi.encode(INIT_SEED, "width", seed))), scaled(defaultBeliefs(FloatLib.ZERO), factor), PATH_STEPS, int24(OUTCOME_TICK_SPACING)
	);
	return poolTicks(PoolKind.X_OVER_Y, t.xy);
    }

    /// @dev `low` and `high` are ticks of X / Y. The setup is told this width and middle instead of the maximum.
    function openOn(int24 low, int24 high) internal {
	int24 spacing = int24(OUTCOME_TICK_SPACING);
	int24[] memory ends = new int24[](2);
	(ends[0], ends[1]) = (low, high);
	ends = poolTicks(PoolKind.X_OVER_Y, ends);
	int24 middle = normTickVal((ends[0] + ends[1]) / 2, OUTCOME_TICK_SPACING);
	uint24 width = uint24((high - low + spacing) / (2 * spacing)) * 2;
	uint256 id = IInstrumentHarness(panopticInstrumentHarness)
	    .independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(width, OUTCOME_TICK_SPACING, middle);
	vm.mockCall(
	    panopticInstrumentHarness,
	    abi.encodeWithSelector(IInstrumentHarness.independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip.selector),
	    abi.encode(id)
	);
	openAt();
    }

    function openAt() internal {
	vm.recordLogs();
	open(ONE_PERCENT, start()[0], 0);
	Vm.Log[] memory logs = vm.getRecordedLogs();
	uint256 sqrtPrice = sqrtPriceNow();
	opening = [paidBy(logs, long_.owner, sqrtPrice, long_.liquidity), paidBy(logs, short_.owner, sqrtPrice, short_.liquidity)];
	(innerLow, innerHigh, outerLow, outerHigh) = (TickMath.MIN_TICK, TickMath.MAX_TICK, TickMath.MAX_TICK, TickMath.MIN_TICK);
	TokenId id = TokenId.wrap(long_.ids[0]);
	int256 notional0;
	int256 notional1;
	for (uint256 leg = 0; leg < ENSEMBLER_NUMBER_ACTUATORS; leg++) {
	    (int24 low, int24 high) = id.asTicks(leg);
	    if (low > innerLow) innerLow = low;
	    if (high < innerHigh) innerHigh = high;
	    if (low < outerLow) outerLow = low;
	    if (high > outerHigh) outerHigh = high;
	    uint256 size = BUYER_SIZE * id.optionRatio(leg);
	    (uint160 a, uint160 b) = (TickMath.getSqrtPriceAtTick(low), TickMath.getSqrtPriceAtTick(high));
	    if (id.tokenType(leg) == 0) notional0 += int256(size);
	    else notional1 += int256(SqrtPriceMath.getAmount1Delta(a, b, LiquidityAmounts.getLiquidityForAmount0(a, b, size), false));
	}
	notional = perUnit(notional0, notional1, sqrtPrice, long_.liquidity);
	for (uint256 i = 0; i < 2; i++) assertApproxEqRel(opening[i], notional * 3 / 10000, STEP_TOLERANCE, "W3 opening fee");
    }

    function paidBy(Vm.Log[] memory logs, address owner, uint256 sqrtPrice, uint256 liquidity) internal view returns (int256) {
	int256[2] memory fees;
	for (uint256 i = 0; i < logs.length; i++) {
	    if (logs[i].topics.length < 2 || logs[i].topics[0] != COMMISSION_PAID) continue;
	    if (address(uint160(uint256(logs[i].topics[1]))) != owner) continue;
	    (uint128 paid,) = abi.decode(logs[i].data, (uint128, uint128));
	    fees[logs[i].emitter == address(collateral[0]) ? 0 : 1] += int256(uint256(paid));
	}
	return perUnit(fees[0], fees[1], sqrtPrice, liquidity);
    }

    // ============================= Steps ==========================================

    /// @dev 0: inside all legs, 1: outside all legs, 2: neither
    function placeOf(int24 a, int24 b) internal view returns (uint256) {
	(int24 low, int24 high) = a < b ? (a, b) : (b, a);
	if (low >= innerLow && high <= innerHigh) return 0;
	if (high <= outerLow || low >= outerHigh) return 1;
	return 2;
    }

    function step(Totals2 memory t, bool isLong, Reading memory a, Reading memory b, uint256[2] memory sqrtPrice, uint256 place) internal view {
	uint256 liquidity = isLong ? long_.liquidity : short_.liquidity;
	int256 sign = isLong ? int256(1) : int256(-1);
	int256 gain = sign * perUnit(b.strip0 - a.strip0, b.strip1 - a.strip1, sqrtPrice[1], liquidity);
	int256 premium = -sign * perUnit(b.premium0 - a.premium0, b.premium1 - a.premium1, sqrtPrice[1], liquidity);
	int256 hedge = perUnit(b.strip0 - a.strip0, 0, sqrtPrice[1], liquidity);
	if (hedge < 0) hedge = -hedge;

	uint256 q = sqrtPrice[1] * 1e18 / sqrtPrice[0];
	uint256 d = q > 1e18 ? q - 1e18 : 1e18 - q;
	Sums memory f = Sums(
	    int256(d * d / q),
	    int256((q > 1e18 ? d * 1e18 / q : d) * chargeOf(isLong, uint256(fee) * 1e18 / (1e6 - fee)) / 1e18),
	    int256(d)
	);
	if (place == 0) {
	    assertApproxEqRel(gain, f.gain, STEP_TOLERANCE, "W1 gain");
	    assertApproxEqRel(premium, f.premium, STEP_TOLERANCE, "W1 premium");
	    assertApproxEqRel(hedge, f.hedge, STEP_TOLERANCE, "W1 hedge trade");
	} else if (place == 1) {
	    assertApproxEqAbs(gain, 0, uint256(f.gain) / 1000, "W2 gain");
	    assertApproxEqAbs(premium, 0, uint256(f.premium) / 1000, "W2 premium");
	    assertApproxEqAbs(hedge, 0, uint256(f.hedge) / 1000, "W2 hedge trade");
	}
	uint256 i = isLong ? 0 : 1;
	add(t.measured[i], Sums(gain, premium, hedge));
	add(t.formula[i], f);
    }

    /// @dev External, so that every chunk frees its memory
    function runChunk(int24[] memory ticks, State memory last) external returns (Totals2 memory t, State memory) {
	for (uint256 k = 1; k < ticks.length; k++) {
	    uint256 place = placeOf(ticks[k - 1], ticks[k]);
	    t.steps[place]++;
	    if (ticks[k] == ticks[k - 1]) continue;
	    ITick(main).set_tick(ticks[k]);
	    uint256[2] memory sqrtPrice = [last.sqrtPrice, sqrtPriceNow()];
	    (Reading memory l, Reading memory s) = read();
	    step(t, true, last.l, l, sqrtPrice, place);
	    step(t, false, last.s, s, sqrtPrice, place);
	    last = State(l, s, sqrtPrice[1]);
	}
	return (t, last);
    }

    function runPaths(Float factor) internal returns (Totals2 memory total, int256[2] memory closing) {
	uint256 opened = vm.snapshotState();
	for (uint256 p = 0; p < PATHS; p++) {
	    int24[] memory ticks = path(factor, p);
	    State memory last;
	    (last.l, last.s) = read();
	    last.sqrtPrice = sqrtPriceNow();
	    for (uint256 from = 0; from < PATH_STEPS; from += CHUNK) {
		int24[] memory part = new int24[](CHUNK + 1);
		for (uint256 k = 0; k <= CHUNK; k++) part[k] = ticks[from + k];
		Totals2 memory t;
		(t, last) = this.runChunk(part, last);
		for (uint256 i = 0; i < 3; i++) total.steps[i] += t.steps[i];
		for (uint256 i = 0; i < 2; i++) { add(total.measured[i], t.measured[i]); add(total.formula[i], t.formula[i]); }
	    }
	    closing[0] += perUnit(last.l.fee0, last.l.fee1, last.sqrtPrice, long_.liquidity) / int256(PATHS);
	    closing[1] += perUnit(last.s.fee0, last.s.fee1, last.sqrtPrice, short_.liquidity) / int256(PATHS);
	    vm.revertToState(opened);
	}
    }

    // ============================= Interest ==========================================

    function perDay() internal returns (int256 l, int256 s) {
	uint256 before = vm.snapshotState();
	uint256 sqrtPrice = sqrtPriceNow();
	(Reading memory l0, Reading memory s0) = read();
	vm.warp(block.timestamp + 1 days);
	(Reading memory l1, Reading memory s1) = read();
	l = perUnit(l1.strip0 - l0.strip0, l1.strip1 - l0.strip1, sqrtPrice, long_.liquidity);
	s = perUnit(s1.strip0 - s0.strip0, s1.strip1 - s0.strip1, sqrtPrice, short_.liquidity);
	vm.revertToState(before);
    }

    // ============================= Report ==========================================

    function out(string memory name, int256 value) internal { emit log_named_decimal_int(name, value, 12); }

    function report(string memory what, Float factor) internal {
	(Totals2 memory t, int256[2] memory closing) = runPaths(factor);
	int256 moves = int256(PATHS * PATH_STEPS);
	emit log(what);
	emit log_named_uint("  % of steps outside all legs", t.steps[1] * 100 / uint256(moves));
	emit log_named_uint("  % of steps on an edge      ", t.steps[2] * 100 / uint256(moves));
	for (uint256 i = 0; i < 2; i++) {
	    Sums memory m = t.measured[i];
	    emit log(i == 0 ? "  LONG, per step in 1e-6" : "  SHORT, per step in 1e-6");
	    out("    strip gain ", m.gain / moves);
	    out("    premium    ", m.premium / moves);
	    out("    hedge trade", m.hedge / moves);
	    out("    net, computed hedge at 0.3%", net(m, i == 0, OUTSIDE_HEDGE) / moves);
	    out("    net without edges, formula ", net(t.formula[i], i == 0, OUTSIDE_HEDGE) / moves);
	    out("    closing fee, per step      ", closing[i] / int256(PATH_STEPS));
	    emit log_named_int("    % of gain kept   ", m.gain * 100 / t.formula[i].gain);
	    emit log_named_int("    % of premium kept", m.premium * 100 / t.formula[i].premium);
	}
    }

    function reportAll(bool centred) internal {
	emit log_named_int("inner low tick ", innerLow);
	emit log_named_int("inner high tick", innerHigh);
	out("notional / (liquidity * sqrt(price)), in 1e-6", notional);
	uint256 root = TickMath.getSqrtPriceAtTick(int24((innerHigh - innerLow + outerHigh - outerLow) / 4));
	int256 estimate = int256(root * 1e18 / Q96) - int256(Q96 * 1e18 / root);
	out("2 sinh(w / 2), in 1e-6", estimate);
	if (centred) assertApproxEqRel(notional, estimate, 0.05e18, "W3 notional");
	out("opening fee, long, in 1e-6 ", opening[0]);
	out("opening fee, short, in 1e-6", opening[1]);
	(int256 l, int256 s) = perDay();
	out("interest per day, long, in 1e-6 ", l);
	out("interest per day, short, in 1e-6", s);
	report("LOUD", loud());
	report("QUIET", quiet());
    }

    function around(int24 half) internal { int24 s = 8220; openOn(s - half, s + half); reportAll(true); }

    function test__unit__Unemployment3To8() external noGasMetering { openOn(-2766, 15152); reportAll(false); }
    function test__unit__Box() external noGasMetering { openOn(-16546, 23709); reportAll(false); }
    function test__unit__TwoDeviationsOf30Steps() external noGasMetering { around(2951); }
    function test__unit__TwoDeviationsOf90Steps() external noGasMetering { around(5112); }
    function test__unit__TwoDeviationsOf270Steps() external noGasMetering { around(8854); }
    function test__unit__Maximum() external noGasMetering { openAt(); reportAll(true); }

    /// @dev Written after the first results: interest when nearly half of the collateral is in use, instead of almost none
    function test__unit__InterestWhenCollateralIsBusy() external {
	openOn(-2766, 15152);
	(, int256 idle) = perDay();
	for (uint256 i = 0; i < 2; i++) {
	    (, uint256 used,,) = IWithdraw(address(collateral[i])).getPoolData();
	    keepOnly(i, long_, used * 6 / 10);
	    keepOnly(i, short_, used * 14 / 10);
	    (,,, uint256 utilization) = IWithdraw(address(collateral[i])).getPoolData();
	    emit log_named_uint("collateral in use, in 1e-4", utilization);
	    assertGt(utilization, 4000);
	}
	(int256 l, int256 s) = perDay();
	out("interest per day, short, almost idle, in 1e-6", idle);
	out("interest per day, short, busy, in 1e-6  ", s);
	out("interest per day, long, busy, in 1e-6   ", l);
	assertLt(s, idle);
    }

    function keepOnly(uint256 i, Side memory side, uint256 amount) internal {
	uint256 assets = FullMath.mulDiv(collateral[i].balanceOf(side.owner), collateral[i].totalAssets(), collateral[i].totalSupply());
	vm.prank(side.owner);
	IWithdraw(address(collateral[i])).withdraw(assets - amount, side.owner, side.owner, side.ids, false);
    }
}
