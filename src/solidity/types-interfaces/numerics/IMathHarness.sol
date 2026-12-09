// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @notice ABI of test/harness/numerics/MathHarness.plk — the ported solady
///         FixedPointMathLib (non-WAD) + Uniswap v4 FullMath (src/utils/math.plk)
///         and bunni-v2 Q64x96 / ExpMath helpers (src/utils/numerics/Q64x96.plk).
/// @dev Signed variants (smax/smin/savg/sdist/sclamp/slerp, rawSDiv/rawSMod,
///      expQ96/lnQ96*) carry two's-complement int256 in raw uint256 words.
///      Q64x96 carrier functions take/return the full 256-bit word (identity
///      carriers; signed values are two's-complement int256 words).
interface IMathHarness {
    function min(uint256 a0, uint256 a1) external view returns (uint256);
    function max(uint256 a0, uint256 a1) external view returns (uint256);
    function smax(uint256 a0, uint256 a1) external view returns (uint256);
    function smin(uint256 a0, uint256 a1) external view returns (uint256);
    function sqrt(uint256 a0) external view returns (uint256);
    function fullMulEq(uint256 a0, uint256 a1, uint256 a2, uint256 a3) external view returns (bool);
    function fullMulDiv(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function fullMulDivUnchecked(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function fullMulDivUp(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function mulDivRoundingUp(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function fullMulDivN(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function mulDiv(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function mulDivChecked(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function mulDivUpChecked(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function invMod(uint256 a0, uint256 a1) external view returns (uint256);
    function divUp(uint256 a0, uint256 a1) external view returns (uint256);
    function zeroFloorSub(uint256 a0, uint256 a1) external view returns (uint256);
    function saturatingSub(uint256 a0, uint256 a1) external view returns (uint256);
    function saturatingAdd(uint256 a0, uint256 a1) external view returns (uint256);
    function saturatingMul(uint256 a0, uint256 a1) external view returns (uint256);
    function ternary(bool a0, uint256 a1, uint256 a2) external view returns (uint256);
    function coalesce(uint256 a0, uint256 a1) external view returns (uint256);
    function avg(uint256 a0, uint256 a1) external view returns (uint256);
    function savg(uint256 a0, uint256 a1) external view returns (uint256);
    function abs(uint256 a0) external view returns (uint256);
    function dist(uint256 a0, uint256 a1) external view returns (uint256);
    function sdist(uint256 a0, uint256 a1) external view returns (uint256);
    function clamp(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function sclamp(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function isEven(uint256 a0) external view returns (bool);
    function factorial(uint256 a0) external view returns (uint256);
    function log2(uint256 a0) external view returns (uint256);
    function log2Up(uint256 a0) external view returns (uint256);
    function log10(uint256 a0) external view returns (uint256);
    function log10Up(uint256 a0) external view returns (uint256);
    function log256(uint256 a0) external view returns (uint256);
    function log256Up(uint256 a0) external view returns (uint256);
    function cbrt(uint256 a0) external view returns (uint256);
    function mulSqrt(uint256 a0, uint256 a1) external view returns (uint256);
    function rpow(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function lerp(uint256 a0, uint256 a1, uint256 a2, uint256 a3, uint256 a4) external view returns (uint256);
    function slerp(uint256 a0, uint256 a1, uint256 a2, uint256 a3, uint256 a4) external view returns (uint256);
    function rawAdd(uint256 a0, uint256 a1) external view returns (uint256);
    function rawSub(uint256 a0, uint256 a1) external view returns (uint256);
    function rawMul(uint256 a0, uint256 a1) external view returns (uint256);
    function rawDiv(uint256 a0, uint256 a1) external view returns (uint256);
    function rawSDiv(uint256 a0, uint256 a1) external view returns (uint256);
    function rawMod(uint256 a0, uint256 a1) external view returns (uint256);
    function rawSMod(uint256 a0, uint256 a1) external view returns (uint256);
    function rawAddMod(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function rawMulMod(uint256 a0, uint256 a1, uint256 a2) external view returns (uint256);
    function q96() external view returns (uint256);
    function Q64x96Word(uint256 a0) external view returns (uint256);
    function Q64x96FromWord(uint256 a0) external view returns (uint256);
    function fromUintToQ64x96(uint256 a0) external view returns (uint256);
    function fromQ64x96ToUint(uint256 a0) external view returns (uint256);
    function fullMulX96(uint256 a0, uint256 a1) external view returns (uint256);
    function fullMulX96Up(uint256 a0, uint256 a1) external view returns (uint256);
    function divQ96RoundUp(uint256 a0) external view returns (uint256);
    function expQ96(uint256 a0) external view returns (uint256);
    function lnQ96(uint256 a0) external view returns (uint256);
    function lnQ96RoundingUp(uint256 a0) external view returns (uint256);
}
