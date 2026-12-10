// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {FixedPointMathLib} from "solady/utils/FixedPointMathLib.sol";
import {FullMath} from "v4-core/libraries/FullMath.sol";

/// @notice External wrapper around solady FixedPointMathLib (non-WAD surface) and
///         Uniswap v4 FullMath so differential tests can `try/catch` each op and
///         compare revert behavior with the Plank port (src/utils/math.plk).
/// @dev Signed solady overloads are exercised through raw uint256 words, matching
///      the Plank harness ABI. `fullMulDivN` truncates `n` to uint8 exactly as the
///      port masks it to 8 bits.
contract MathReference {

    function min(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.min(a0, a1);
    }

    function max(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.max(a0, a1);
    }

    function smax(uint256 a0, uint256 a1) external pure returns (uint256) {
        return uint256(FixedPointMathLib.max(int256(a0), int256(a1)));
    }

    function smin(uint256 a0, uint256 a1) external pure returns (uint256) {
        return uint256(FixedPointMathLib.min(int256(a0), int256(a1)));
    }

    function sqrt(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.sqrt(a0);
    }

    function fullMulEq(uint256 a0, uint256 a1, uint256 a2, uint256 a3) external pure returns (bool) {
        return FixedPointMathLib.fullMulEq(a0, a1, a2, a3);
    }

    function fullMulDiv(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.fullMulDiv(a0, a1, a2);
    }

    function fullMulDivUnchecked(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.fullMulDivUnchecked(a0, a1, a2);
    }

    function fullMulDivUp(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.fullMulDivUp(a0, a1, a2);
    }

    function mulDivRoundingUp(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FullMath.mulDivRoundingUp(a0, a1, a2);
    }

    function fullMulDivN(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.fullMulDivN(a0, a1, uint8(a2));
    }

    function mulDiv(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FullMath.mulDiv(a0, a1, a2);
    }

    function mulDivChecked(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.mulDiv(a0, a1, a2);
    }

    function mulDivUpChecked(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.mulDivUp(a0, a1, a2);
    }

    function invMod(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.invMod(a0, a1);
    }

    function divUp(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.divUp(a0, a1);
    }

    function zeroFloorSub(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.zeroFloorSub(a0, a1);
    }

    function saturatingSub(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.saturatingSub(a0, a1);
    }

    function saturatingAdd(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.saturatingAdd(a0, a1);
    }

    function saturatingMul(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.saturatingMul(a0, a1);
    }

    function ternary(bool a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.ternary(a0, a1, a2);
    }

    function coalesce(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.coalesce(a0, a1);
    }

    function avg(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.avg(a0, a1);
    }

    function savg(uint256 a0, uint256 a1) external pure returns (uint256) {
        return uint256(FixedPointMathLib.avg(int256(a0), int256(a1)));
    }

    function abs(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.abs(int256(a0));
    }

    function dist(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.dist(a0, a1);
    }

    function sdist(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.dist(int256(a0), int256(a1));
    }

    function clamp(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.clamp(a0, a1, a2);
    }

    function sclamp(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return uint256(FixedPointMathLib.clamp(int256(a0), int256(a1), int256(a2)));
    }

    function isEven(uint256 a0) external pure returns (bool) {
        return FixedPointMathLib.isEven(a0);
    }

    function factorial(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.factorial(a0);
    }

    function log2(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.log2(a0);
    }

    function log2Up(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.log2Up(a0);
    }

    function log10(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.log10(a0);
    }

    function log10Up(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.log10Up(a0);
    }

    function log256(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.log256(a0);
    }

    function log256Up(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.log256Up(a0);
    }

    function cbrt(uint256 a0) external pure returns (uint256) {
        return FixedPointMathLib.cbrt(a0);
    }

    function mulSqrt(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.mulSqrt(a0, a1);
    }

    function rpow(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.rpow(a0, a1, a2);
    }

    function lerp(uint256 a0, uint256 a1, uint256 a2, uint256 a3, uint256 a4) external pure returns (uint256) {
        return FixedPointMathLib.lerp(a0, a1, a2, a3, a4);
    }

    function slerp(uint256 a0, uint256 a1, uint256 a2, uint256 a3, uint256 a4) external pure returns (uint256) {
        return uint256(FixedPointMathLib.lerp(int256(a0), int256(a1), int256(a2), int256(a3), int256(a4)));
    }

    function rawAdd(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.rawAdd(a0, a1);
    }

    function rawSub(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.rawSub(a0, a1);
    }

    function rawMul(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.rawMul(a0, a1);
    }

    function rawDiv(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.rawDiv(a0, a1);
    }

    function rawSDiv(uint256 a0, uint256 a1) external pure returns (uint256) {
        return uint256(FixedPointMathLib.rawSDiv(int256(a0), int256(a1)));
    }

    function rawMod(uint256 a0, uint256 a1) external pure returns (uint256) {
        return FixedPointMathLib.rawMod(a0, a1);
    }

    function rawSMod(uint256 a0, uint256 a1) external pure returns (uint256) {
        return uint256(FixedPointMathLib.rawSMod(int256(a0), int256(a1)));
    }

    function rawAddMod(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.rawAddMod(a0, a1, a2);
    }

    function rawMulMod(uint256 a0, uint256 a1, uint256 a2) external pure returns (uint256) {
        return FixedPointMathLib.rawMulMod(a0, a1, a2);
    }

}
