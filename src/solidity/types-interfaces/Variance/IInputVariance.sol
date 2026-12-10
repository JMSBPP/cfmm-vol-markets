// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;
import { UD60x18 ,ud } from "@prb/math/UD60x18.sol";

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
	
    function inputVariance(UD60x18,uint256) external;
    function postInputVarianceContractTerms (VarianceContractInputTerms memory) external;
    function getTickInputVariance() external returns(uint88);
    event InputVarianceLog(uint88);
}

