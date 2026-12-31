// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;


import { UD60x18 ,ud } from "@prb/math/UD60x18.sol";

interface IClaimTerms {
    enum VarianceClaimsCatalog {
	LinearSpread
    }
    function postInputVarianceClaimSelector(UD60x18,uint256,VarianceClaimsCatalog) external;
}
