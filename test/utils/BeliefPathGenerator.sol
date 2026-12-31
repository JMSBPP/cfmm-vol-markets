// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {RandomLib} from "@cavalre/RandomLib.sol";
import {normTickVal} from "@type-interfaces/cfmm_types/ITick.sol";
import {fromLogPriceToTick} from "@test/utils/RandomPathGenerator.sol";

using FloatLib for Float;

/// @dev Two outcome tokens. Each price is the market's expected payout, so it stays inside (0, 1) and has no drift.
/// Volatilities are per step, and are felt in full when the price is far from both ends.
struct BeliefParams {
    Float x0;
    Float y0;
    Float volX;
    Float volY;
    // correlation of the news about both
    Float rho;
}

/// @dev Ticks of ln X, ln Y and ln(X / Y) on the same news. Only these are rounded, not the beliefs behind them.
struct BeliefTicks {
    int24[] x;
    int24[] y;
    int24[] xy;
    // prices that had to be held inside [0.02, 0.98]
    uint256 clamped;
}

struct Beliefs {
    Float x;
    Float y;
}

/// @dev X: Epoch AI index UP, quoted at 0.35 on Seer on 2026-12-31. Y: US unemployment High, illustrative: 4.0% on
/// the range of 2% to 15% of the market on Seer, which pays 2 / 13. The volatilities are illustrative too: about 2.5% of the price per step.
function defaultBeliefs(Float rho) pure returns (BeliefParams memory) {
    return BeliefParams({
	x0: FloatLib.toFloat(35, 2),
	y0: FloatLib.TWO.divide(FloatLib.toFloat(13, 0)),
	volX: FloatLib.toFloat(38, 3),
	volY: FloatLib.toFloat(36, 3),
	rho: rho
    });
}

function scaled(BeliefParams memory params, Float factor) pure returns (BeliefParams memory) {
    return BeliefParams({
	x0: params.x0,
	y0: params.y0,
	volX: params.volX.times(factor),
	volY: params.volY.times(factor),
	rho: params.rho
    });
}

/// @dev \(p' = p + \sigma p (1 - p) Z\)
function nextBelief(Float price, Float volatility, Float news) pure returns (Float next, uint256 clamped) {
    next = price.plus(volatility.times(price).times(FloatLib.ONE.minus(price)).times(news));
    Float lowest = FloatLib.toFloat(2, 2);
    Float highest = FloatLib.toFloat(98, 2);
    if (next.isLT(lowest)) return (lowest, 1);
    if (next.isGT(highest)) return (highest, 1);
}

function beliefTick(Float price, int24 tickSpacing) pure returns (int24) {
    return normTickVal(fromLogPriceToTick(price.log()), uint24(tickSpacing));
}

function beliefTicks(uint256 seed, BeliefParams memory params, uint256 steps, int24 tickSpacing)
    pure returns (BeliefTicks memory ticks)
{
    ticks.x = new int24[](steps + 1);
    ticks.y = new int24[](steps + 1);
    ticks.xy = new int24[](steps + 1);
    Beliefs memory beliefs = Beliefs({x: params.x0, y: params.y0});
    Float independent = FloatLib.ONE.minus(params.rho.times(params.rho)).sqrt();
    for (uint256 step = 0; step <= steps; step++) {
	ticks.x[step] = beliefTick(beliefs.x, tickSpacing);
	ticks.y[step] = beliefTick(beliefs.y, tickSpacing);
	ticks.xy[step] = beliefTick(beliefs.x.divide(beliefs.y), tickSpacing);
	if (step == steps) break;
	(Float newsX,) = RandomLib.randomUnitNormal(uint256(keccak256(abi.encode(seed, step, uint8(0)))));
	(Float newsOther,) = RandomLib.randomUnitNormal(uint256(keccak256(abi.encode(seed, step, uint8(1)))));
	Float newsY = params.rho.times(newsX).plus(independent.times(newsOther));
	uint256 clampedX;
	uint256 clampedY;
	(beliefs.x, clampedX) = nextBelief(beliefs.x, params.volX, newsX);
	(beliefs.y, clampedY) = nextBelief(beliefs.y, params.volY, newsY);
	ticks.clamped += clampedX + clampedY;
    }
}

function sumSquares(int24[] memory ticks) pure returns (uint256 sum) {
    for (uint256 i = 1; i < ticks.length; i++) {
	int256 move = int256(ticks[i]) - int256(ticks[i - 1]);
	sum += uint256(move * move);
    }
}
