// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @notice ABI of test/harness/numerics/UD60x18Harness.plk — the Plank port of
///         PRB-Math UD60x18, exposed for typecheck + differential tests.
interface IUD60x18Harness {
    function base() external view returns (uint256);
    function fromUintToUD60x18(uint256 n) external view returns (uint256);
    function fromUD60x18ToUint(uint256 x) external view returns (uint256);
    function ln10001() external view returns (uint256);
    function mulUD60x18(uint256 x, uint256 y) external view returns (uint256);
    function divUD60x18(uint256 x, uint256 y) external view returns (uint256);
    function exp2UD60x18(uint256 x) external view returns (uint256);
    function expUD60x18(uint256 x) external view returns (uint256);
    function log2UD60x18(uint256 x) external view returns (uint256);
    function lnUD60x18(uint256 x) external view returns (uint256);
}
