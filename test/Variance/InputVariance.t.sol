// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@test/BaseTest.t.sol";

interface IInputVariance {
    enum TimePeriods {
	Seconds,
	Minutes,
	Hours
    }
    struct Expiration {
	uint256 periodCount;
	TimePeriods timePeriod;
    }
    struct VarianceContractInputTerms {
	Expiration expiration;
	uint256 target;
    }	
    function postInputVarianceContractTerms (VarianceContractInputTerms memory) external;
    event InputVarianceLog(uint88);
}

contract InputVarianceUnimpl is IInputVariance {
        function postInputVarianceContractTerms (VarianceContractInputTerms memory) external {}
}

contract InputVarianceTest is BaseTest {
    address inputVarianceImpl = makeAddr("cfmm_vol_markets.inputVariance");

    function setUp() public override {
	BaseTest.setUp();
	deployCodeTo(inputVarianceImpl, compilePlank("src/Variance/InputVariance.plk"));
    }

    function test__unit__PostInputVarianceContractTerms() external {
	IInputVariance.VarianceContractInputTerms memory threeHourThirtyBpsVarianceContractInputTerms
	    = IInputVariance.VarianceContractInputTerms ({
		expiration: IInputVariance.Expiration ({
	                               periodCount: 3,
				       timePeriod: IInputVariance.TimePeriods.Hours
		    }),
		       target: 30
		});
	uint88 expectedTickInputVarianceValue = 300000000000;
	vm.expectEmit(false, false, false, true,inputVarianceImpl);
	emit IInputVariance.InputVarianceLog(expectedTickInputVarianceValue);
	IInputVariance(inputVarianceImpl).postInputVarianceContractTerms(threeHourThirtyBpsVarianceContractInputTerms);

    }
    
}
