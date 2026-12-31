// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import "./PayoffMeasure.t.sol";
import {realizedVarianceOnPath} from "@test/utils/VarianceMap.sol";
import {BeliefParams, BeliefTicks, defaultBeliefs, scaled, beliefTicks, sumSquares} from "@test/utils/BeliefPathGenerator.sol";

uint24 constant OUTCOME_TICK_SPACING = 60;
uint24 constant OUTCOME_PREMIUM_RATE = 3000;
/// @dev ln(1.0001) with 18 decimals
uint256 constant LN_TICK_BASE = 99_995_000_333_308;
/// @dev sqrt(2 / pi) with 18 decimals: the mean size of a Gaussian move, over its volatility
uint256 constant MEAN_GAUSSIAN_MOVE = 797_884_560_802_865_355;

enum PoolKind { X_CASH, Y_CASH, X_OVER_Y }

struct Posted {
    address pool;
    address owner;
    uint256[] ids;
    uint128 liquidity;
}

struct Totals {
    uint256 premia;
    uint256 protocolVariance;
    // of the path, in ticks^2
    uint256 squares;
    uint256 moves;
    uint256 clamped;
}

/// @dev Volatility of the log-price per step, with 18 decimals, if the moves were Gaussian.
/// A step of size |x| pays 2 sinh(|x| / 4), close to |x| / 2, per unit of liquidity * sqrt(price).
function volatilityFromPremium(uint256 premiaPerStep, uint128 liquidity, uint24 rate) pure returns (uint256) {
    (uint256 num, uint256 den) = premiaRate(rate);
    uint256 meanMove = 2 * FullMath.mulDiv(FullMath.mulDiv(premiaPerStep, den, num), 1e18, liquidity);
    return FullMath.mulDiv(meanMove, 1e18, MEAN_GAUSSIAN_MOVE);
}

/// @dev Root mean square of the moves of the path, as a log-return with 18 decimals
function volatilityOfPath(Totals memory t) pure returns (uint256) {
    return FixedPointMathLib.sqrt(t.squares * 1e18 / t.moves) * LN_TICK_BASE / 1e9;
}

/// @notice What the premium says about a pool of two outcome tokens: X, an AI index going up, and Y, unemployment
/// being high. Its price X / Y rises when the market expects more of AI than of unemployment.
contract OutcomePoolPremiumTest is BaseTest {
    address panopticInstrumentHarness = makeAddr("cfmm-vol-markets.panopticInstrumentHarness");
    address bandwidthHarness = makeAddr("cfmm-vol-markets.bandwidthHarness");

    function setUp() public override {
	super.setUp();
	bytes memory settledToken = address(new SettledToken(address(manager))).code;
	vm.etch(underlying, settledToken);
	vm.etch(numeraire, settledToken);
	deployCodeTo(bandwidthHarness, compilePlank("test/harness/Instrument/BandwidthHarness.plk"));
	deployCodeTo(panopticInstrumentHarness, compilePlank("test/harness/Instrument/InstrumentHarness.plk"));

	FuzzInputsCommon memory args = emptyArgs();
	args.windowLen = LOCKED_WINDOW_LEN;
	setMarketFixedTickSpacing(args, OUTCOME_TICK_SPACING);
	IPremiumRateSetter(main).setPremiumRate(OUTCOME_PREMIUM_RATE);
	IEnv(main).setPair(underlying, numeraire, true);
	IEnv(main).setPoolManager(globalContext.poolManager);
	IEnv(main).setPositionManager(globalContext.positionManager);
	// The pool starts on the first `set_tick`, and its variance with it: each test chooses where.
    }

    // ============================= The pool on the protocol ==========================================

    /// @dev Uniswap sorts tokens by address. X is `underlying`: when it sorts last, the pool quotes Y / X.
    function poolTicks(int24[] memory ticks) internal view returns (int24[] memory signed) {
	signed = new int24[](ticks.length);
	for (uint256 i = 0; i < ticks.length; i++) signed[i] = numeraire < underlying ? -ticks[i] : ticks[i];
    }

    function postOutcomePool(int24 startTick) internal returns (Posted memory posted) {
	ITick(main).set_tick(startTick);
	IEnv(panopticInstrumentHarness).setIO(main);
	uint24 bandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS, OUTCOME_TICK_SPACING);
	uint256 instrumentId = IInstrumentHarness(panopticInstrumentHarness)
	    .independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(bandwidth, OUTCOME_TICK_SPACING, ITick(main).read_tick());
	IApp(panopticInstrumentHarness).setSys(globalContext.controlContext.sys);
	uint256 tokenId;
	(posted.pool, posted.owner, tokenId) = IInstrumentExecutionHarness(panopticInstrumentHarness).postInstrument(instrumentId);
	posted.ids = new uint256[](1);
	posted.ids[0] = tokenId;
	(,, uint256[] memory balances,,) = IPanopticPoolPremia(posted.pool).getFullPositionsData(posted.owner, true, posted.ids);
	posted.liquidity = strikeStripLiquidity(tokenId, uint128(balances[0]));
	assertGt(posted.liquidity, 0);
    }

    /// @dev What the long owes: short minus long is negative. token0: right slot, token1: left slot
    function owed(Posted memory posted) internal view returns (uint256, uint256) {
	(,,,, int256[] memory net) = IPanopticPoolPremia(posted.pool).getFullPositionsData(posted.owner, true, posted.ids);
	return (uint256(-int256(int128(net[0]))), uint256(-int256(int128(net[0] >> 128))));
    }

    /// @dev Moves the pool along the path, and checks that every move is charged exactly.
    /// External, so that every path frees its memory.
    function runPath(Posted memory posted, int24[] memory path) external returns (uint256 premia, uint88 protocolVariance) {
	assertEq(ITick(main).read_tick(), path[0]);
	(uint256 owed0, uint256 owed1) = owed(posted);
	for (uint256 step = 1; step < path.length; step++) {
	    uint256 swapTime = vm.getBlockTimestamp();
	    (bool synced,) = globalContext.controlContext.sys.call(abi.encodePacked(
		WINDOW_TIMESTAMP_PACK_SELECTOR,
		abi.encode(address(this), swapTime, uint256(0), swapTime, path.length, step)
	    ));
	    assertTrue(synced);
	    vm.warp(swapTime + SECONDS_PER_STEP);
	    ITick(main).set_tick(path[step]);

	    (uint256 newOwed0, uint256 newOwed1) = owed(posted);
	    TickDisturbance memory move = TickDisturbance(path[step - 1], path[step]);
	    (uint256 expected0, uint256 expected1) = premiaOnDisturbance(move, posted.liquidity, OUTCOME_PREMIUM_RATE);
	    assertApproxEqRel(newOwed0 - owed0, expected0, PREMIA_TOLERANCE, "premium in token0");
	    assertApproxEqRel(newOwed1 - owed1, expected1, PREMIA_TOLERANCE, "premium in token1");
	    premia += premiaOverSqrtPrice(move, newOwed0 - owed0, newOwed1 - owed1);
	    (owed0, owed1) = (newOwed0, newOwed1);
	}
	protocolVariance = IObserver(globalContext.controlContext.observer).readTickRealizedVariance();
    }

    // ============================= Many windows ==========================================

    /// @dev The same news for every kind of pool
    function beliefPath(BeliefParams memory params, PoolKind kind, uint256 window)
	external view returns (int24[] memory path, uint256 clamped)
    {
	BeliefTicks memory t = beliefTicks(
	    uint256(keccak256(abi.encode(INIT_SEED, window))), params, STEPS, int24(OUTCOME_TICK_SPACING)
	);
	path = poolTicks(kind == PoolKind.X_CASH ? t.x : kind == PoolKind.Y_CASH ? t.y : t.xy);
	clamped = t.clamped;
    }

    /// @dev Posts the pool where the beliefs start, and replays it from there for every window
    function runWindows(BeliefParams memory params, PoolKind kind) internal returns (Totals memory total, uint128 liquidity) {
	(int24[] memory first,) = this.beliefPath(params, kind, 0);
	Posted memory posted = postOutcomePool(first[0]);
	liquidity = posted.liquidity;
	uint256 minted = vm.snapshotState();
	for (uint256 window = 0; window < WINDOWS; window++) {
	    (int24[] memory path, uint256 clamped) = this.beliefPath(params, kind, window);
	    (uint256 premia, uint88 protocolVariance) = this.runPath(posted, path);
	    total.premia += premia;
	    total.protocolVariance += protocolVariance;
	    total.squares += sumSquares(path);
	    total.moves += STEPS;
	    total.clamped += clamped;
	    vm.revertToState(minted);
	}
    }

    // ============================= What the premium says ==========================================

    function test__unit__XRisingMovesThePoolTheRightWay() external {
	int24[] memory ticks = new int24[](2);
	(ticks[0], ticks[1]) = (2580, 2880);
	int24[] memory path = poolTicks(ticks);
	Posted memory posted = postOutcomePool(path[0]);
	(uint256 before0, uint256 before1) = owed(posted);
	this.runPath(posted, path);
	(uint256 after0, uint256 after1) = owed(posted);
	// ln(X / Y) went up 300 ticks. The pool quotes token1 per token0, so X is the token whose price rose:
	// buyers took X out and paid in the other token, which is where the premium is.
	bool xIsToken0 = underlying < numeraire;
	assertEq(ITick(main).read_tick() - path[0], xIsToken0 ? int24(300) : int24(-300));
	assertEq(xIsToken0 ? after0 - before0 : after1 - before1, 0, "no premium in X");
	assertGt(xIsToken0 ? after1 - before1 : after0 - before0, 0, "premium in Y");
    }

    /// @dev `runPath` checks each move. This also proves that there were moves to check.
    function test__unit__EveryMoveIsChargedExactly() external noGasMetering {
	(Totals memory total,) = runWindows(defaultBeliefs(FloatLib.ZERO), PoolKind.X_OVER_Y);
	assertEq(total.moves, WINDOWS * STEPS);
	assertGt(total.premia, 0);
	assertEq(total.clamped, 0);
    }

    function test__unit__PremiumReadsAsVolatilityPerStep() external noGasMetering {
	Float[3] memory factors = [FloatLib.HALF, FloatLib.ONE, FloatLib.TWO];
	uint256 unposted = vm.snapshotState();
	for (uint256 i = 0; i < 3; i++) {
	    (Totals memory total, uint128 liquidity) = runWindows(scaled(defaultBeliefs(FloatLib.ZERO), factors[i]), PoolKind.X_OVER_Y);
	    uint256 fromPremium = volatilityFromPremium(total.premia / total.moves, liquidity, OUTCOME_PREMIUM_RATE);
	    emit log_named_decimal_uint("volatility per step, from the premium", fromPremium, 18);
	    emit log_named_decimal_uint("volatility per step, of the path     ", volatilityOfPath(total), 18);
	    assertApproxEqRel(fromPremium, volatilityOfPath(total), 0.05e18);
	    vm.revertToState(unposted);
	}
    }

    function test__unit__PremiumAgreesWithProtocolVariance() external noGasMetering {
	(Totals memory total, uint128 liquidity) = runWindows(defaultBeliefs(FloatLib.ZERO), PoolKind.X_OVER_Y);
	Context memory ctx = globalContext;
	ctx.args.premiumRate = OUTCOME_PREMIUM_RATE;
	ctx.processTag = StochasticProcessType.GBM;
	ctx.localVariance[uint8(StochasticProcessType.GBM)] = fromIntToFloat(int256(total.squares / total.moves));
	uint256 fromVariance = expectedPremia(ctx, uint88(total.protocolVariance / WINDOWS), STEPS, liquidity);
	emit log_named_uint("premium per window                      ", total.premia / WINDOWS);
	emit log_named_uint("premium that protocol variance predicts ", fromVariance);
	assertApproxEqRel(total.premia / WINDOWS, fromVariance, VOLATILITY_TOLERANCE);
    }

    function test__unit__NoNewsNoPremium() external {
	int24[] memory quiet = new int24[](STEPS + 1);
	for (uint256 i = 0; i <= STEPS; i++) quiet[i] = 2580;
	int24[] memory outAndBack = new int24[](3);
	(outAndBack[0], outAndBack[1], outAndBack[2]) = (2580, 2880, 2580);
	Posted memory posted = postOutcomePool(poolTicks(quiet)[0]);
	(uint256 premia, uint88 protocolVariance) = this.runPath(posted, poolTicks(quiet));
	assertEq(premia, 0);
	assertEq(protocolVariance, 0);
	(premia,) = this.runPath(posted, poolTicks(outAndBack));
	assertGt(premia, 0);
    }

    // ============================= What the premium does not say ==========================================

    /// @dev The variance that Algebra measures on a path alone
    function varianceOf(int24[] memory path) internal pure returns (uint256) {
	int256[] memory wide = new int256[](path.length);
	for (uint256 i = 0; i < path.length; i++) wide[i] = path[i];
	return realizedVarianceOnPath(wide);
    }

    /// @dev Moves of one size, up and down in turns
    function backAndForth(uint256 moves, int24 size) internal pure returns (int24[] memory ticks) {
	ticks = new int24[](moves + 1);
	for (uint256 i = 0; i <= moves; i++) ticks[i] = i % 2 == 0 ? int24(2580) : 2580 + size;
    }

    function oneWay(uint256 moves, int24 size) internal pure returns (int24[] memory ticks) {
	ticks = new int24[](moves + 1);
	for (uint256 i = 0; i <= moves; i++) ticks[i] = 2580 + int24(int256(i)) * size;
    }

    /// @dev On a pool of its own: everything is undone afterwards
    function premiaOf(int24[] memory ticks) internal returns (uint256 premia) {
	uint256 unposted = vm.snapshotState();
	int24[] memory path = poolTicks(ticks);
	(premia,) = this.runPath(postOutcomePool(path[0]), path);
	vm.revertToState(unposted);
    }

    function test__unit__PremiumDependsOnTradingFrequency() external {
	// the same squared moves: 1 x 1200^2 = 4 x 600^2 = 16 x 300^2
	uint256 once = premiaOf(backAndForth(1, 1200));
	uint256 fourTimes = premiaOf(backAndForth(4, 600));
	uint256 sixteenTimes = premiaOf(backAndForth(16, 300));
	assertApproxEqRel(fourTimes, 2 * once, 0.01e18);
	assertApproxEqRel(sixteenTimes, 4 * once, 0.01e18);
    }

    function test__unit__JumpsCostLessThanSteadyMoves() external {
	// close to the same squared moves: 720^2 is 96% of 6 x 300^2
	uint256 jump = premiaOf(backAndForth(1, 720));
	uint256 steady = premiaOf(backAndForth(6, 300));
	assertApproxEqRel(jump, steady * 40 / 100, 0.01e18);
    }

    function test__unit__TrendAndChopCostTheSame() external {
	int24[] memory chop = poolTicks(backAndForth(6, 300));
	int24[] memory trend = poolTicks(oneWay(6, 300));
	Posted memory posted = postOutcomePool(chop[0]);
	uint256 minted = vm.snapshotState();
	(uint256 chopPremia, uint88 chopVariance) = this.runPath(posted, chop);
	vm.revertToState(minted);
	(uint256 trendPremia, uint88 trendVariance) = this.runPath(posted, trend);
	emit log_named_uint("protocol variance, back and forth", chopVariance);
	emit log_named_uint("protocol variance, one way       ", trendVariance);
	assertApproxEqRel(trendPremia, chopPremia, PREMIA_TOLERANCE);
	assertGt(trendVariance, 5 * uint256(chopVariance));
	assertApproxEqRel(uint256(trendVariance) * 1e18 / chopVariance, varianceOf(trend) * 1e18 / varianceOf(chop), 0.05e18);
    }

    // ============================= Three pools together ==========================================

    /// @dev 4 standard errors of 128 windows, from simulations of this estimate
    int256 constant CORRELATION_TOLERANCE = 0.17e18;

    function test__unit__CorrelationNegative() external noGasMetering { checkCorrelation(-0.6e18); }
    function test__unit__CorrelationZero() external noGasMetering { checkCorrelation(0); }
    function test__unit__CorrelationPositive() external noGasMetering { checkCorrelation(0.6e18); }

    /// @dev \(\rho = (\sigma_X^2 + \sigma_Y^2 - \sigma_{X/Y}^2) / (2 \sigma_X \sigma_Y)\), with 18 decimals
    function correlationFrom(uint256[3] memory volatility) internal pure returns (int256) {
	uint256 x = volatility[uint8(PoolKind.X_CASH)];
	uint256 y = volatility[uint8(PoolKind.Y_CASH)];
	uint256 xy = volatility[uint8(PoolKind.X_OVER_Y)];
	return (int256(x * x + y * y) - int256(xy * xy)) * 1e18 / int256(2 * x * y);
    }

    /// @dev Three pools on the same news, one after the other. Premiums are volatilities: they are squared here.
    function correlations(BeliefParams memory params) internal returns (int256 fromPremia, int256 ofPaths) {
	uint256[3] memory premium;
	uint256[3] memory path;
	uint256 unposted = vm.snapshotState();
	for (uint8 kind = 0; kind < 3; kind++) {
	    (Totals memory total, uint128 liquidity) = runWindows(params, PoolKind(kind));
	    premium[kind] = volatilityFromPremium(total.premia / total.moves, liquidity, OUTCOME_PREMIUM_RATE);
	    path[kind] = volatilityOfPath(total);
	    vm.revertToState(unposted);
	}
	return (correlationFrom(premium), correlationFrom(path));
    }

    function checkCorrelation(int256 rho) internal {
	(int256 fromPremia, int256 ofPaths) = correlations(defaultBeliefs(FloatLib.normalize(rho, -18)));
	emit log_named_decimal_int("correlation put in         ", rho, 18);
	emit log_named_decimal_int("correlation of the paths   ", ofPaths, 18);
	emit log_named_decimal_int("correlation from 3 premiums", fromPremia, 18);
	assertApproxEqAbs(fromPremia, rho, uint256(CORRELATION_TOLERANCE));
    }
}
