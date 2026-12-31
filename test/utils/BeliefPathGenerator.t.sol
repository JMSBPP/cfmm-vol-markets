// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import {Test} from "forge-std/Test.sol";
import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {FixedPointMathLib} from "solady/utils/FixedPointMathLib.sol";
import "./BeliefPathGenerator.sol";

contract BeliefPathGeneratorTest is Test {
    using FloatLib for Float;

    uint256 constant STEPS_PER_WINDOW = 6;
    int24 constant SPACING = 60;
    uint256 constant BATCHES = 10;
    uint256 constant BATCH = 100;

    struct Moments { uint256 xx; uint256 yy; int256 xy; uint256 moves; uint256 clamped; }

    /// @dev External, so that every batch frees its memory
    function batch(uint256 seed, BeliefParams memory params) external pure returns (Moments memory m) {
	for (uint256 w = 0; w < BATCH; w++) {
	    BeliefTicks memory t = beliefTicks(uint256(keccak256(abi.encode(seed, w))), params, STEPS_PER_WINDOW, SPACING);
	    m.xx += sumSquares(t.x);
	    m.yy += sumSquares(t.y);
	    for (uint256 i = 1; i < t.x.length; i++) m.xy += int256(t.x[i] - t.x[i - 1]) * int256(t.y[i] - t.y[i - 1]);
	    m.moves += STEPS_PER_WINDOW;
	    m.clamped += t.clamped;
	}
    }

    function moments(BeliefParams memory params) internal view returns (Moments memory m) {
	for (uint256 b = 0; b < BATCHES; b++) {
	    Moments memory r = this.batch(b, params);
	    m.xx += r.xx; m.yy += r.yy; m.xy += r.xy; m.moves += r.moves; m.clamped += r.clamped;
	}
    }

    /// @dev ln(0.35), ln(2 / 13) and their difference, over ln(1.0001)
    function test__unit__StartTicks() public pure {
	BeliefTicks memory t = beliefTicks(1, defaultBeliefs(FloatLib.ZERO), STEPS_PER_WINDOW, SPACING);
	assertEq(t.x.length, STEPS_PER_WINDOW + 1);
	assertApproxEqAbs(t.x[0], -10_499, 60);
	assertApproxEqAbs(t.y[0], -18_719, 60);
	assertApproxEqAbs(t.xy[0], 8_220, 60);
    }

    function test__unit__RatioIsDifferenceOfLegs() public pure {
	for (uint256 seed = 0; seed < 20; seed++) {
	    BeliefTicks memory t = beliefTicks(seed, defaultBeliefs(FloatLib.HALF), STEPS_PER_WINDOW, SPACING);
	    for (uint256 i = 0; i < t.xy.length; i++) assertApproxEqAbs(t.xy[i], t.x[i] - t.y[i], 120);
	}
    }

    function test__unit__StepSize() public noGasMetering {
	Moments memory m = moments(defaultBeliefs(FloatLib.ZERO));
	uint256 rmsX = FixedPointMathLib.sqrt(m.xx / m.moves);
	uint256 rmsY = FixedPointMathLib.sqrt(m.yy / m.moves);
	assertGe(rmsX, 230); assertLe(rmsX, 270);
	assertGe(rmsY, 280); assertLe(rmsY, 330);
	assertEq(m.clamped, 0);
    }

    function test__unit__CorrelationIsTheInput() public noGasMetering {
	int256[3] memory rhos = [int256(-0.6e18), int256(0), int256(0.6e18)];
	for (uint256 i = 0; i < 3; i++) {
	    Moments memory m = moments(defaultBeliefs(FloatLib.normalize(rhos[i], -18)));
	    int256 correlation = m.xy * 1e18 / int256(FixedPointMathLib.sqrt(m.xx * m.yy));
	    assertApproxEqAbs(correlation, rhos[i], 0.06e18);
	}
    }

    function test__unit__ClampIsCounted() public pure {
	BeliefParams memory wild = defaultBeliefs(FloatLib.ZERO);
	wild.volX = FloatLib.FIVE;
	BeliefTicks memory t = beliefTicks(7, wild, STEPS_PER_WINDOW, SPACING);
	assertGt(t.clamped, 0);
	// ln(0.02) and ln(0.98) over ln(1.0001), one spacing of slack
	for (uint256 i = 0; i < t.x.length; i++) { assertGe(t.x[i], -39_122 - 60); assertLe(t.x[i], -202 + 60); }
    }

    function test__unit__ScaledOnlyChangesVolatility() public pure {
	BeliefTicks memory still = beliefTicks(3, scaled(defaultBeliefs(FloatLib.ZERO), FloatLib.ZERO), STEPS_PER_WINDOW, SPACING);
	assertEq(sumSquares(still.x) + sumSquares(still.y) + sumSquares(still.xy), 0);
	assertApproxEqAbs(still.xy[0], 8_220, 60);
    }
}
