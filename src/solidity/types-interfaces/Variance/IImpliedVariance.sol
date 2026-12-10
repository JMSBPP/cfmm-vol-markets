// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;
import { UD60x18 } from "@prb/math/UD60x18.sol";
import {ImpliedVarianceParameters} from "@premia-labs-integration/base/PremiumLabsImpliedVarianceUtils.sol";

// TODO: Probabky uint88
uint256 constant NULL_IMPLIED_VARIANCE = 0;

interface IImpliedVariance {
    function readImpliedVariance(int24,uint256) external returns(UD60x18,bytes32);
    function impliedVarianceArgs(bytes32) external returns(int24,uint256);
    function inputImpliedVariance(ImpliedVarianceParameters memory) external;
}
