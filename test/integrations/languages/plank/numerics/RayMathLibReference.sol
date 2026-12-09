// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {RayMathLib} from "./reference/RayMathLib.sol";

/// @notice External wrapper around the vendored angstrom RayMathLib so differential
///         tests can `try/catch` each op and compare revert behavior with the Plank port.
contract RayMathLibReference {
    function baseRay() external pure returns (uint256) {
        return RayMathLib.RAY;
    }

    function ray2() external pure returns (uint256) {
        return RayMathLib.RAY_2;
    }

    function mulRayDown(uint256 x, uint256 y) external pure returns (uint256) {
        return RayMathLib.mulRayDown(x, y);
    }

    function mulRayUp(uint256 x, uint256 y) external pure returns (uint256) {
        return RayMathLib.mulRayUp(x, y);
    }

    function divRayDown(uint256 x, uint256 y) external pure returns (uint256) {
        return RayMathLib.divRayDown(x, y);
    }

    function divRayUp(uint256 x, uint256 y) external pure returns (uint256) {
        return RayMathLib.divRayUp(x, y);
    }

    function invRayUnchecked(uint256 x) external pure returns (uint256) {
        return RayMathLib.invRayUnchecked(x);
    }
}