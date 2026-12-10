// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @notice ABI of test/harness/cfmm_types/PriceChainHarness.plk — the
///         Tick -> SqrtPrice -> Price(UD60x18) = bps conversion chain.
interface IPriceChainHarness {
    function bpsFromTick(uint256 tickWord) external view returns (uint256);
    function priceFromSqrtPrice(uint256 sqrtPriceWord) external view returns (uint256);
    function priceWord(uint256 price) external view returns (uint256);
    function priceUint(uint256 price) external view returns (uint256);
    function priceFromUint(uint256 n) external view returns (uint256);
}