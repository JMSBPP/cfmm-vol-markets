
// TODO: determine entry point
/* // SPDX-License-Identifier: MIT */
/* pragma solidity ^0.8.0; */

/* import "@cfmm-vol-markets/BaseTest.t.sol"; */

/* contract InputVarianceTest is BaseTest { */
/*     address inputVarianceImpl = makeAddr("cfmm_vol_markets.inputVariance"); */

/*     function setUp() public override { */
/* 	super.setUp(); */
/* 	deployCodeTo(inputVarianceImpl, compilePlank("src/Variance/InputVariance.plk")); */
/*     } */

/*     function test__unit__PostInputVarianceContractTerms() external { */
/* 	IInputVariance.VarianceContractInputTerms memory threeHourThirtyBpsVarianceContractInputTerms */
/* 	    = IInputVariance.VarianceContractInputTerms ({ */
/* 		expiration: IInputVariance.Expiration ({ */
/* 	                               periodCount: 3, */
/* 				       timePeriod: IInputVariance.TimePeriods.Hours */
/* 		    }), */
/* 		       target: 30 */
/* 		}); */
/* 	uint88 expectedTickInputVarianceValue = 300000000000; */
/* 	vm.expectEmit(false, false, false, true,inputVarianceImpl); */
/* 	emit IInputVariance.InputVarianceLog(expectedTickInputVarianceValue); */
/* 	IInputVariance(inputVarianceImpl).postInputVarianceContractTerms(threeHourThirtyBpsVarianceContractInputTerms); */

/*     } */
    
/* } */
