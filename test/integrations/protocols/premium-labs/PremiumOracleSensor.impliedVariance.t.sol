// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {IInputVariance} from @type-interfaces/Variance/IInputVariance.sol";
import { SD59x18 } from "@prb/math/SD59x18.sol";
import { UD60x18 ,ud } from "@prb/math/UD60x18.sol";

// Define input variances from the expected IV's on  v3-contracts VolatilityOracle.t.sol test cases.
// This is to ellaborate on the indea of a user setting a target input variance on the beliefs
// of tested implied variances

struct ExpectedIv {
    UD60x18 LongTerm;
    UD60x18 ShortTerm;
    UD60x18 OnLastInterval;
    UD60x18 OnFirstInterval;
}

uint256 constant PREMIUM_LABS_IV_PRECISION = 0.001e18;

function testedImpliedVarianceValuesOnPremiumLabs() pure returns (ExpectedIv memory) {
    return ExpectedIv({
	LongTerm: UD60x18.wrap(0.88798013e18),
	ShortTerm: UD60x18.wrap(1.3682433159664105e18),
	OnLastInterval: UD60x18.wrap(0.8715627609068288e18),
	OnFirstInterval: UD60x18.wrap(0.001e18)
   });
}
    

contract PremiumOracleSensorimpliedVarianceTest is BaseTest {
    function setUp() public override {
	super.setUp();
    }
    // NOTE: This is saying that if the input variance is the implied variance. They MUST match
    function ForExpectedIvAsInputVarianceMeasureNonZeroImpliedVariancesOnPremiaSensor
	(Context memory ctx)
	external
	FullContext(ctx)
	InitializedMarket(ctx)
	FixedLongTermWindowLenTemporal(ctx)
    {
        IInputVariance(ctx.io).inputVariance(testedImpliedVarianceValuesOnPremiumLabs().LongTerm);
	UD60x18 currentImpliedVariance = IImpliedVariance(ctx.io).impliedVariance(inputVarianceId);
	assertGt(currentImpliedVariance, NULL_IMPLIED_VARIANCE);
	assertEq(UD60x18.unwrap(currentImpliedVariance), UD60x18.unwrap(testedImpliedVarianceValuesOnPremiumLabs().LongTerm));
	
    }

    function test__fuzz__ForExpectedIvAsInputVarianceMeasureNonZeroImpliedVariancesOnPremiaSensor
	(FuzzInputsCommon memory args)
	external {
	Context memory ctx = globalContext;
	ctx = setMarket(args);
	
	test(
	     this.ForExpectedIvAsInputVarianceMeasureNonZeroImpliedVariancesOnPremiaSensor
	     ctx
	);
    }
}
