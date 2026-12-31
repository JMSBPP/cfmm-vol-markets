// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import {Test} from "forge-std/Test.sol";
import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {VolatilityOracleTest} from "volatility-oracle-plugin/AlgebraVolatilityOracleTest.sol";
import {Context, TickDisturbance, StochasticProcessType, empty, GBM_VOLATILITY} from "@cfmm-vol-markets/BaseTest.t.sol";
import "./RandomPathGenerator.sol";
import "./VarianceMap.sol";

contract VarianceMapTest is Test {
    uint256 constant STEPS = 6;
    uint256 constant WINDOWS = 1000;

    function gbmContext() internal pure returns (Context memory ctx) {
	ctx = empty();
	ctx.processTag = StochasticProcessType.GBM;
	ctx.gbmVolatility = GBM_VOLATILITY;
	ctx.localVariance[uint8(StochasticProcessType.GBM)] = localVarianceFromGBM(GBM_VOLATILITY);
    }

    function gbmPath(uint256 seed) internal pure returns (int256[] memory ticks) {
	ticks = new int256[](STEPS + 1);
	TickPath memory path = newTickPath(seed, 0);
	for (uint256 t = 1; t <= STEPS; t++) {
	    path = nextGBM(path, GBMParams({drift: FloatLib.ZERO, volatility: GBM_VOLATILITY}));
	    ticks[t] = tickOnPath(path);
	}
    }

    /// @dev ticks -> sigma_rv: the formula is the Algebra oracle, which the observer matches exactly (TickRealizedVarianceTest)
    function test__fuzz__RealizedVarianceOnPathIsAlgebra(uint256 seed) external {
	int256[] memory ticks = gbmPath(seed);
	VolatilityOracleTest oracle = new VolatilityOracleTest();
	oracle.initialize(VolatilityOracleTest.InitializeParams(1, 0));
	for (uint256 t = 1; t <= STEPS; t++) oracle.update(VolatilityOracleTest.UpdateParams(600, int24(ticks[t])));
	assertApproxEqRel(realizedVarianceOnPath(ticks), oracle.getAverageVolatility(), 0.002e18);
    }

    /// @dev sigma_GBM -> sigma_loc -> sigma_step -> sigma_rv, on the average of 1000 windows of a fixed seed.
    /// Tolerances are 4 standard errors: 1.8% for the 6000 steps, and 3.1% for the 1000 windows.
    function test__unit__GBMVolatilityMapsToRealizedVariance() external pure {
	Float stepVar = stepVariance(gbmContext(), new TickDisturbance[](STEPS));
	int256 drift = fromFloatToInt(driftFromStepVariance(stepVar));
	uint256 squares;
	uint256 realized;
	for (uint256 w = 0; w < WINDOWS; w++) {
	    int256[] memory ticks = gbmPath(uint256(keccak256(abi.encode("VarianceMap", w))));
	    for (uint256 t = 1; t <= STEPS; t++) {
		int256 move = ticks[t] - ticks[t - 1] - drift;
		squares += uint256(move * move);
	    }
	    realized += realizedVarianceOnPath(ticks);
	}
	assertApproxEqRel(squares / (WINDOWS * STEPS), uint256(fromFloatToInt(stepVar)), 0.073e18);
	assertApproxEqRel(realized / WINDOWS, realizedFromStepVariance(stepVar, STEPS), 0.125e18);
    }
}
