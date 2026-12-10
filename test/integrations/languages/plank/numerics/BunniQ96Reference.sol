// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {ExpMath} from "./reference/bunni/ExpMath.sol";
import {FullMathX96} from "./reference/bunni/FullMathX96.sol";

/// @notice External wrapper around the vendored bunni-v2 ExpMath / FullMathX96 so
///         differential tests can `try/catch` each op and compare revert behavior
///         with the Plank port (src/utils/numerics/Q64x96.plk, exercised via
///         test/harness/numerics/MathHarness.plk).
/// @dev Signed Q64.96 values cross the ABI as raw two's-complement uint256 words,
///      matching the Plank harness. Carrier conversions mirror the harness:
///      Q64x96 is the full u256 word, so the word carriers are total identities
///      and fromQ64x96ToUint is total; fromUintToQ64x96 keeps the 2^64
///      integer-part bound. `divQ96RoundUp` is computed independently (ceil
///      division), not taken from bunni.
contract BunniQ96Reference {
    uint256 internal constant Q96 = 1 << 96;

    function q96() external pure returns (uint256) {
        return Q96;
    }

    function expQ96(uint256 x) external pure returns (uint256) {
        return uint256(ExpMath.expQ96(int256(x)));
    }

    function lnQ96(uint256 x) external pure returns (uint256) {
        return uint256(ExpMath.lnQ96(int256(x)));
    }

    function lnQ96RoundingUp(uint256 x) external pure returns (uint256) {
        return uint256(ExpMath.lnQ96RoundingUp(int256(x)));
    }

    function fullMulX96(uint256 x, uint256 y) external pure returns (uint256) {
        return FullMathX96.fullMulX96(x, y);
    }

    function fullMulX96Up(uint256 x, uint256 y) external pure returns (uint256) {
        return FullMathX96.fullMulX96Up(x, y);
    }

    /// @dev Independent ceil(value / 2^96).
    function divQ96RoundUp(uint256 value) external pure returns (uint256) {
        return value / Q96 + (value % Q96 != 0 ? 1 : 0);
    }

    // ------------------------------------------------- carrier conversions
    // Mirror the harness: Q64x96 is the full u256 word; carriers are total.

    function Q64x96Word(uint256 w) external pure returns (uint256) {
        return w;
    }

    function Q64x96FromWord(uint256 w) external pure returns (uint256) {
        return w;
    }

    function fromUintToQ64x96(uint256 n) external pure returns (uint256) {
        require(n < (1 << 64), "n >= 2^64");
        return n << 96;
    }

    function fromQ64x96ToUint(uint256 w) external pure returns (uint256) {
        return w >> 96;
    }
}