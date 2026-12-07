// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;
import { UD60x18 } from "@prb/math/UD60x18.sol";


interface IImpliedVariance {
    function readImpliedVariance(uint256,uint256) external returns();
}
