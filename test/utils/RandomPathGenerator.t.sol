// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import {Test} from "forge-std/Test.sol";
import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {MIN_TICK, MAX_TICK} from "@type-interfaces/cfmm_types/ITick.sol";
import "./RandomPathGenerator.sol";

contract RandomPathGeneratorTest is Test {
    using FloatLib for Float;

    function constantVolatility() internal pure returns (GBMParams memory) {
	return GBMParams({drift: FloatLib.ZERO, volatility: FloatLib.HALF});
    }

    function test__fuzz__TickSurvivesFloatRoundTrips(int24 tick) external pure {
	tick = int24(bound(tick, MIN_TICK, MAX_TICK));
	assertEq(fromFloatToTick(fromTickToFloat(tick)), tick);
	assertEq(fromLogPriceToTick(fromTickToLogPrice(tick)), tick);
    }

    function test__unit__FloatToTickRoundsToNearestAndClamps() external pure {
	Float oneAndAHalf = FloatLib.ONE.plus(FloatLib.HALF);
	assertEq(fromFloatToTick(oneAndAHalf), 2);
	assertEq(fromFloatToTick(oneAndAHalf.minus()), -2);
	assertEq(fromFloatToTick(FloatLib.toFloat(14, 1)), 1);
	assertEq(fromFloatToTick(fromIntToFloat(1e9)), MAX_TICK);
	assertEq(fromFloatToTick(fromIntToFloat(-1e9)), MIN_TICK);
    }

    function test__fuzz__GBMWithoutVolatilityOnlyDrifts(uint256 seed, int24 initTick) external pure {
	initTick = int24(bound(initTick, -200_000, 200_000));
	GBMParams memory params = GBMParams({drift: LogTickBase().times(fromIntToFloat(100)), volatility: FloatLib.ZERO});
	TickPath memory path = newTickPath(seed, initTick);
	for (int24 i = 1; i <= 5; i++) {
	    path = nextGBM(path, params);
	    assertEq(tickOnPath(path), initTick + 100 * i);
	}
    }

    function test__fuzz__GBMPathIsReproducibleAndMoves(uint256 seed) external pure {
	TickPath memory path = newTickPath(seed, 0);
	TickPath memory samePath = newTickPath(seed, 0);
	for (uint256 i = 0; i < 5; i++) {
	    int24 prevTick = tickOnPath(path);
	    path = nextGBM(path, constantVolatility());
	    samePath = nextGBM(samePath, constantVolatility());
	    assertEq(tickOnPath(path), tickOnPath(samePath));
	    assertNotEq(tickOnPath(path), prevTick);
	}
    }

    /// @dev Log-returns have mean -sigma^2/2 and variance sigma^2, and successive ones are independent.
    /// Tolerances are 4 standard errors for the 4000 draws of this fixed seed.
    function test__unit__GBMLogReturnsHaveConstantVariance() external pure {
	int256 n = 4000;
	int256 sum;
	int256 sumOfSquares;
	int256 lagged;
	int256 prevDeviation;
	TickPath memory path = newTickPath(42, 0);
	for (int256 i = 0; i < n; i++) {
	    Float prevLogPrice = path.logPrice;
	    path = nextGBM(path, constantVolatility());
	    int256 deviation = FloatLib.toInt(path.logPrice.minus(prevLogPrice), 18) + 0.125e18;
	    sum += deviation;
	    sumOfSquares += deviation * deviation / 1e18;
	    lagged += deviation * prevDeviation / 1e18;
	    prevDeviation = deviation;
	}
	assertApproxEqAbs(sum / n, 0, 0.0316e18);
	assertApproxEqAbs(sumOfSquares / n, 0.25e18, 0.0224e18);
	assertApproxEqAbs(lagged / n, 0, 0.0158e18);
    }

    /// @dev 0.5 / ln(1.0001) is 5000.25 ticks per step
    function test__unit__LocalVarianceFromGBM() external pure {
	assertApproxEqAbs(fromFloatToInt(localVarianceFromGBM(FloatLib.HALF).sqrt()), 5000, 1);
	assertEq(fromFloatToInt(localVarianceFromGBM(FloatLib.ZERO)), 0);
    }
}
