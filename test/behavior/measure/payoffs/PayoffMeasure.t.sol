// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";

import {IInstrumentHarness,IBandwidthHarness} from "@test/typecheck/Instrument/Instrument.t.sol";
import {SwapMath} from "v4-core/libraries/SwapMath.sol";
import {ERC20} from "solmate/src/tokens/ERC20.sol";
import {SqrtPriceMath} from "v4-core/libraries/SqrtPriceMath.sol";
import {LiquidityAmounts} from "v4-core-test/utils/LiquidityAmounts.sol";
import {TokenId} from "panoptic-types/TokenId.sol";
import {stepFromRealizedVariance, premiaFromStepVariance, admissibleGBMVolatility} from "@test/utils/VarianceMap.sol";
import {fromIntToFloat} from "@test/utils/RandomPathGenerator.sol";
// TODO: This test has a more generic name

/// @dev Keeps balances, as Panoptic collateral needs. `notifyDebt` pays the debt of a `sys` swap to the pool manager.
contract SettledToken is ERC20("", "", 18) {
    address immutable poolManager;
    constructor(address _poolManager) { poolManager = _poolManager; }
    function mint(address to, uint256 amount) external { _mint(to, amount); }
    function notifyDebt(uint256 debt) external { if (debt > 0) _mint(poolManager, debt); }
}

interface IPremiumRateSetter {
    function setPremiumRate(uint24) external;
}

interface IInstrumentExecutionHarness {
    function postInstrument(uint256) external returns (address panopticPool, address owner, uint256 tokenId);
}

// cast sig "windowTimestampPack(uint256,uint256,uint256)"
bytes4 constant WINDOW_TIMESTAMP_PACK_SELECTOR = 0x5b619996;

interface IPanopticPoolPremia {
    /// @return shortPremium, longPremium, positionBalances, collateralRequirements, netPremiaPerPosition
    function getFullPositionsData(address user, bool includePendingPremium, uint256[] calldata positionIdList)
	external view returns (uint256, uint256, uint256[] memory, uint256[] memory, int256[] memory);
}

/// @dev 0.001% (1e18 is 100%). Uniswap and Panoptic round down on every swap and leg, so equality is not exact.
uint256 constant PREMIA_TOLERANCE = 1e13;

/// @dev Liquidity of the four legs. All of it is in range while the price stays inside the strip.
function strikeStripLiquidity(uint256 tokenId, uint128 positionSize) pure returns (uint128 liquidity) {
    for (uint256 leg = 0; leg < ENSEMBLER_NUMBER_ACTUATORS; leg++) {
	(int24 tickLower, int24 tickUpper) = TokenId.wrap(tokenId).asTicks(leg);
	liquidity += LiquidityAmounts.getLiquidityForAmount0(
	    TickMath.getSqrtPriceAtTick(tickLower),
	    TickMath.getSqrtPriceAtTick(tickUpper),
	    uint256(positionSize) * TokenId.wrap(tokenId).optionRatio(leg)
	);
    }
}

/// @dev Steps on each window, and windows averaged. One window alone is too noisy: the realized variance
/// measures the distance to the average tick, and the premia the size of each move.
uint256 constant STEPS = LOCKED_WINDOW_LEN + 1;
uint256 constant WINDOWS = 128;
uint256 constant SECONDS_PER_STEP = 600;
/// @dev 4 standard errors of 128 windows. `PremiaVolatility.t.sol` checks the same relationship to 4%, without a pool.
uint256 constant VOLATILITY_TOLERANCE = 0.15e18;

/// @dev Panoptic charges the long 1 + removed / (vegoid * net). The buyer removes 1/4 of the seller's liquidity.
uint256 constant NET_OVER_REMOVED = 3;

/// @dev Premia of the long per unit of swapped liquidity: fee / (1 - fee), times the Panoptic spread.
function premiaRate(uint24 premiumRate) pure returns (uint256 num, uint256 den) {
    num = uint256(premiumRate) * (NET_OVER_REMOVED * uint256(VEGOID_DEFAULT) + 1);
    den = uint256(SwapMath.MAX_SWAP_FEE - premiumRate) * NET_OVER_REMOVED * uint256(VEGOID_DEFAULT);
}

/// @dev \(\sigma_{rv} \mapsto \sigma_{step} \mapsto\) mean premia of a window, in units of sqrt(price).
/// `tickRealizedVariance` is an average over windows: on one window it only predicts the premia roughly.
function expectedPremia(Context memory ctx, uint88 tickRealizedVariance, uint256 windowLen, uint128 liquidity)
    pure returns (uint256)
{
    Float premiaPerLiquidity = FloatLib.times(
	premiaFromStepVariance(stepFromRealizedVariance(ctx, tickRealizedVariance, windowLen)),
	fromIntToFloat(int256(windowLen))
    );
    (uint256 num, uint256 den) = premiaRate(ctx.args.premiumRate);
    uint256 swapped = FloatLib.toUInt(FloatLib.times(premiaPerLiquidity, fromIntToFloat(int256(uint256(liquidity)))), 0);
    return FullMath.mulDiv(swapped, num, den);
}

/// @dev Both tokens on the price halfway of the move, over sqrt(price)
function premiaOverSqrtPrice(TickDisturbance memory shock, uint256 premia0, uint256 premia1) pure returns (uint256) {
    uint256 sqrtPrice = TickMath.getSqrtPriceAtTick((shock.prevTick + shock.newTick) / 2);
    return FullMath.mulDiv(premia0, sqrtPrice, Q96) + FullMath.mulDiv(premia1, Q96, sqrtPrice);
}

/// @dev Exact premia of a single disturbance, whatever the process behind it.
/// Paid in token1 when the price goes up, and in token0 when it goes down.
function premiaOnDisturbance(TickDisturbance memory shock, uint128 liquidity, uint24 premiumRate)
    pure returns (uint256 premia0, uint256 premia1)
{
    uint160 prevSqrtPrice = TickMath.getSqrtPriceAtTick(shock.prevTick);
    uint160 newSqrtPrice = TickMath.getSqrtPriceAtTick(shock.newTick);
    (uint256 num, uint256 den) = premiaRate(premiumRate);
    if (shock.newTick > shock.prevTick) {
	premia1 = FullMath.mulDiv(SqrtPriceMath.getAmount1Delta(prevSqrtPrice, newSqrtPrice, liquidity, true), num, den);
    } else if (shock.newTick < shock.prevTick) {
	premia0 = FullMath.mulDiv(SqrtPriceMath.getAmount0Delta(newSqrtPrice, prevSqrtPrice, liquidity, true), num, den);
    }
}

contract PayoffsMeasureTest is BaseTest {
    address panopticInstrumentHarness = makeAddr("cfmm-vol-markets.panopticInstrumentHarness");
    address bandwidthHarness = makeAddr("cfmm-vol-markets.bandwidthHarness");
    function setUp() public override {
	super.setUp();
	bytes memory settledToken = address(new SettledToken(address(manager))).code;
	vm.etch(underlying, settledToken);
	vm.etch(numeraire, settledToken);
	deployCodeTo(bandwidthHarness, compilePlank("test/harness/Instrument/BandwidthHarness.plk"));
       deployCodeTo(panopticInstrumentHarness, compilePlank("test/harness/Instrument/InstrumentHarness.plk"));
    }
    // TODO: This name needs to change to a custom name; variance related
    function PayoffIndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip
	(Context memory ctx) external FullContext(ctx) InitializedMarket(ctx) GBM(ctx) {
	ctx = globalContext;
	IEnv(panopticInstrumentHarness).setIO(ctx.io);
	(IInstrumentHarness.PanopticInstrumentCfgRes memory resInstrumentCfgOnPanoptic,uint256 InstrumentCfgdId) = IInstrumentHarness(panopticInstrumentHarness).InstrumentCfgOnPanoptic();

        uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	uint24 uniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS, tickSpacing);
	uint256 resInstrumentId = IInstrumentHarness(panopticInstrumentHarness).independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(uniformBandwidth, tickSpacing, ITick(ctx.io).read_tick());
	// TODO: In charge of deploying the factory and calling everything to mint the position. It must return whatever needed to ask for the premia with those args
	IApp(panopticInstrumentHarness).setSys(ctx.controlContext.sys);
	(address panopticPool, address owner, uint256 tokenId) = IInstrumentExecutionHarness(panopticInstrumentHarness).postInstrument(resInstrumentId);
	uint256[] memory positionIdList = new uint256[](1);
	positionIdList[0] = tokenId;
	(,, uint256[] memory positionBalances,,) = IPanopticPoolPremia(panopticPool).getFullPositionsData(owner, true, positionIdList);
	assertGt(uint128(positionBalances[0]), 0);
	uint128 liquidity = strikeStripLiquidity(tokenId, uint128(positionBalances[0]));
	uint256 premia;
	uint256 realizedVariance;
	// every window starts from here: position minted, tick 0, and nothing observed yet
	uint256 minted = vm.snapshotState();
	for (uint256 windowIdx = 0; windowIdx < WINDOWS; windowIdx++) {
	    (uint256 windowPremia, uint88 tickRealizedVariance) = premiaOnWindow(ctx, panopticPool, owner, positionIdList, liquidity, windowIdx);
	    premia += windowPremia;
	    realizedVariance += tickRealizedVariance;
	    vm.revertToState(minted);
	}
	assertApproxEqRel(
	    premia / WINDOWS,
	    expectedPremia(ctx, uint88(realizedVariance / WINDOWS), STEPS, liquidity),
	    VOLATILITY_TOLERANCE
	);
    }

    /// @dev What the long owes: short minus long is negative. token0: right slot, token1: left slot
    function premiaOwed(address panopticPool, address owner, uint256[] memory positionIdList) internal view returns (uint256, uint256) {
	(,,,, int256[] memory netPremia) = IPanopticPoolPremia(panopticPool).getFullPositionsData(owner, true, positionIdList);
	return (uint256(-int256(int128(netPremia[0]))), uint256(-int256(int128(netPremia[0] >> 128))));
    }

    /// @dev A new path, and the \(\sigma_{rv}\) that the observer tracks on it.
    function premiaOnWindow(Context memory ctx, address panopticPool, address owner, uint256[] memory positionIdList, uint128 liquidity, uint256 windowIdx)
	internal returns (uint256 premia, uint88 tickRealizedVariance)
    {
	tickPath = newTickPath(uint256(keccak256(abi.encode(INIT_SEED, ctx.args, windowIdx))), 0);
	IObserver observer = IObserver(ctx.controlContext.observer);
	(uint256 owed0, uint256 owed1) = premiaOwed(panopticPool, owner, positionIdList);
	for (uint256 step = 0; step < STEPS; step++) {
	    ctx = shock(ctx);
	    // what the socket reports to sys on every swap: sys then syncs the observer
	    uint256 swapTime = vm.getBlockTimestamp();
	    // (reactive id, last timestamp, difference, current timestamp, window length, window index)
	    (bool synced,) = ctx.controlContext.sys.call(abi.encodePacked(
		WINDOW_TIMESTAMP_PACK_SELECTOR,
		abi.encode(address(this), swapTime, uint256(0), swapTime, STEPS + 1, step + 1)
	    ));
	    assertTrue(synced);
	    vm.warp(swapTime + SECONDS_PER_STEP);
	    ITick(ctx.io).set_tick(ctx.shock.newTick);

	    (uint256 newOwed0, uint256 newOwed1) = premiaOwed(panopticPool, owner, positionIdList);
	    (uint256 expected0, uint256 expected1) = premiaOnDisturbance(ctx.shock, liquidity, ctx.args.premiumRate);
	    assertApproxEqRel(newOwed0 - owed0, expected0, PREMIA_TOLERANCE);
	    assertApproxEqRel(newOwed1 - owed1, expected1, PREMIA_TOLERANCE);

	    premia += premiaOverSqrtPrice(ctx.shock, newOwed0 - owed0, newOwed1 - owed1);
	    (owed0, owed1) = (newOwed0, newOwed1);
	}
	tickRealizedVariance = observer.readTickRealizedVariance();
    }

    function test__fuzz__PayoffIndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip(FuzzInputsCommon memory args, uint256 volatilitySeed) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 // a zero fee accrues no premia
	 ctx.args.premiumRate = uint24(bound(args.premiumRate, 1, SwapMath.MAX_SWAP_FEE - 1));
	 IPremiumRateSetter(ctx.io).setPremiumRate(ctx.args.premiumRate);
	 ctx.gbmVolatility = admissibleGBMVolatility(volatilitySeed, ctx.args.tickSpacing);
	 test(
	      this.PayoffIndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip,
	      ctx
	 );
    }
}
