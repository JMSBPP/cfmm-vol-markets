// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @notice ABI of test/harness/numerics/RayHarness.plk — the Plank port of angstrom
///         RayMathLib, exposed for typecheck + differential tests.
interface IRayHarness {
    function baseRay() external view returns (uint256);
    function ray2() external view returns (uint256);
    function mulRayDown(uint256 x, uint256 y) external view returns (uint256);
    function mulRayUp(uint256 x, uint256 y) external view returns (uint256);
    function divRayDown(uint256 x, uint256 y) external view returns (uint256);
    function divRayUp(uint256 x, uint256 y) external view returns (uint256);
    function invRayUnchecked(uint256 x) external view returns (uint256);
}