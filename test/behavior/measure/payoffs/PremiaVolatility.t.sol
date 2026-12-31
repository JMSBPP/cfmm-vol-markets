// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import "./PayoffMeasure.t.sol";
import {TickPath, GBMParams, newTickPath, nextGBM, tickOnPath, localVarianceFromGBM} from "@test/utils/RandomPathGenerator.sol";
import {realizedVarianceOnPath} from "@test/utils/VarianceMap.sol";

/// @dev The relationship between premia and realized variance, over many more windows than fit on a pool. Both ends
/// are checked on the contracts, path by path: the observer equals Algebra (TickRealizedVarianceTest), whose formula is
/// `realizedVarianceOnPath` (VarianceMapTest), and Panoptic charges `premiaOnDisturbance` (PayoffsMeasureTest).
contract PremiaVolatilityTest is Test {
    uint256 constant BATCHES = 20;
    uint256 constant BATCH = 100;
    uint128 constant LIQUIDITY = 1e24;
    /// @dev 4 standard errors of 2000 windows, plus 0.6% of rounding to the tick spacing
    uint256 constant TOLERANCE = 0.04e18;

    /// @dev External, so that every batch frees its memory
    function batch(Context memory ctx, uint256 seed) external pure returns (uint256 premia, uint256 realizedVariance) {
	GBMParams memory params = GBMParams({drift: FloatLib.ZERO, volatility: ctx.gbmVolatility});
	int256[] memory ticks = new int256[](STEPS + 1);
	TickDisturbance memory shock;
	for (uint256 w = 0; w < BATCH; w++) {
	    TickPath memory path = newTickPath(uint256(keccak256(abi.encode(seed, w))), 0);
	    for (uint256 t = 1; t <= STEPS; t++) {
		path = nextGBM(path, params);
		shock.prevTick = int24(ticks[t - 1]);
		shock.newTick = normTickVal(tickOnPath(path), ctx.args.tickSpacing);
		ticks[t] = shock.newTick;
		(uint256 premia0, uint256 premia1) = premiaOnDisturbance(shock, LIQUIDITY, ctx.args.premiumRate);
		premia += premiaOverSqrtPrice(shock, premia0, premia1);
	    }
	    realizedVariance += realizedVarianceOnPath(ticks);
	}
    }

    function test__fuzz__PremiaFollowRealizedVolatility(uint256 seed, uint24 tickSpacing, uint256 volatilitySeed) external view {
	Context memory ctx = empty();
	ctx.args.tickSpacing = uint24(bound(tickSpacing, 60, MAX_TICK_SPACING));
	ctx.args.premiumRate = 3000;
	ctx.processTag = StochasticProcessType.GBM;
	ctx.gbmVolatility = admissibleGBMVolatility(volatilitySeed, ctx.args.tickSpacing);
	ctx.localVariance[uint8(StochasticProcessType.GBM)] = localVarianceFromGBM(ctx.gbmVolatility);
	uint256 premia;
	uint256 realizedVariance;
	for (uint256 b = 0; b < BATCHES; b++) {
	    (uint256 batchPremia, uint256 batchVariance) = this.batch(ctx, uint256(keccak256(abi.encode(seed, b))));
	    premia += batchPremia;
	    realizedVariance += batchVariance;
	}
	uint256 windows = BATCHES * BATCH;
	assertApproxEqRel(premia / windows, expectedPremia(ctx, uint88(realizedVariance / windows), STEPS, LIQUIDITY), TOLERANCE);
    }
}
