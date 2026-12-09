// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IMathHarness} from "@type-interfaces/numerics/IMathHarness.sol";
import {MathReference} from "./MathReference.sol";

/// @title Math differential tests
/// @notice Bit-for-bit parity between the Plank port (src/utils/math.plk, exercised
///         via test/harness/numerics/MathHarness.plk) and the Solidity references:
///         solady FixedPointMathLib (non-WAD) + Uniswap v4 FullMath.
/// @dev Parity rule (settled, same as RayMathLib): equal results on success AND
///      both-reverted on overflow / zero-denominator. Revert DATA need not match.
contract MathDifferentialTest is PlankTestBase {
    IMathHarness internal m;
    MathReference internal ref;

    uint256 internal constant MAX = type(uint256).max;

    function setUp() public {
        m = IMathHarness(deployPlank("test/harness/numerics/MathHarness.plk"));
        ref = new MathReference();
    }

    function testFuzz_Min(uint256 a0, uint256 a1) public {
        try ref.min(a0, a1) returns (uint256 r) {
            assertEq(m.min(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.min.selector, a0, a1));
        }
    }

    function testFuzz_Max(uint256 a0, uint256 a1) public {
        try ref.max(a0, a1) returns (uint256 r) {
            assertEq(m.max(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.max.selector, a0, a1));
        }
    }

    function testFuzz_Smax(uint256 a0, uint256 a1) public {
        try ref.smax(a0, a1) returns (uint256 r) {
            assertEq(m.smax(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.smax.selector, a0, a1));
        }
    }

    function testFuzz_Smin(uint256 a0, uint256 a1) public {
        try ref.smin(a0, a1) returns (uint256 r) {
            assertEq(m.smin(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.smin.selector, a0, a1));
        }
    }

    function testFuzz_Sqrt(uint256 a0) public {
        try ref.sqrt(a0) returns (uint256 r) {
            assertEq(m.sqrt(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.sqrt.selector, a0));
        }
    }

    function testFuzz_FullMulEq(uint256 a0, uint256 a1, uint256 a2, uint256 a3) public {
        try ref.fullMulEq(a0, a1, a2, a3) returns (bool r) {
            assertEq(m.fullMulEq(a0, a1, a2, a3), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fullMulEq.selector, a0, a1, a2, a3));
        }
    }

    function testFuzz_FullMulDiv(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.fullMulDiv(a0, a1, a2) returns (uint256 r) {
            assertEq(m.fullMulDiv(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fullMulDiv.selector, a0, a1, a2));
        }
    }

    function testFuzz_FullMulDivUnchecked(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.fullMulDivUnchecked(a0, a1, a2) returns (uint256 r) {
            assertEq(m.fullMulDivUnchecked(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fullMulDivUnchecked.selector, a0, a1, a2));
        }
    }

    function testFuzz_FullMulDivUp(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.fullMulDivUp(a0, a1, a2) returns (uint256 r) {
            assertEq(m.fullMulDivUp(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fullMulDivUp.selector, a0, a1, a2));
        }
    }

    function testFuzz_MulDivRoundingUp(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.mulDivRoundingUp(a0, a1, a2) returns (uint256 r) {
            assertEq(m.mulDivRoundingUp(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.mulDivRoundingUp.selector, a0, a1, a2));
        }
    }

    function testFuzz_FullMulDivN(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.fullMulDivN(a0, a1, a2) returns (uint256 r) {
            assertEq(m.fullMulDivN(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fullMulDivN.selector, a0, a1, a2));
        }
    }

    function testFuzz_MulDiv(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.mulDiv(a0, a1, a2) returns (uint256 r) {
            assertEq(m.mulDiv(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.mulDiv.selector, a0, a1, a2));
        }
    }

    function testFuzz_MulDiv_Success(uint256 a0, uint256 a1, uint256 a2) public {
        // Random words mostly overflow the 256-bit product; 128-bit operands
        // always fit, so the success path is actually exercised.
        a0 = bound(a0, 0, type(uint128).max);
        a1 = bound(a1, 0, type(uint128).max);
        a2 = bound(a2, 1, MAX);
        assertEq(m.mulDiv(a0, a1, a2), ref.mulDiv(a0, a1, a2));
    }

    function testFuzz_MulDivChecked(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.mulDivChecked(a0, a1, a2) returns (uint256 r) {
            assertEq(m.mulDivChecked(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.mulDivChecked.selector, a0, a1, a2));
        }
    }

    function testFuzz_MulDivUpChecked(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.mulDivUpChecked(a0, a1, a2) returns (uint256 r) {
            assertEq(m.mulDivUpChecked(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.mulDivUpChecked.selector, a0, a1, a2));
        }
    }

    function testFuzz_InvMod(uint256 a0, uint256 a1) public {
        try ref.invMod(a0, a1) returns (uint256 r) {
            assertEq(m.invMod(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.invMod.selector, a0, a1));
        }
    }

    function testFuzz_DivUp(uint256 a0, uint256 a1) public {
        try ref.divUp(a0, a1) returns (uint256 r) {
            assertEq(m.divUp(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.divUp.selector, a0, a1));
        }
    }

    function testFuzz_ZeroFloorSub(uint256 a0, uint256 a1) public {
        try ref.zeroFloorSub(a0, a1) returns (uint256 r) {
            assertEq(m.zeroFloorSub(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.zeroFloorSub.selector, a0, a1));
        }
    }

    function testFuzz_SaturatingSub(uint256 a0, uint256 a1) public {
        try ref.saturatingSub(a0, a1) returns (uint256 r) {
            assertEq(m.saturatingSub(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.saturatingSub.selector, a0, a1));
        }
    }

    function testFuzz_SaturatingAdd(uint256 a0, uint256 a1) public {
        try ref.saturatingAdd(a0, a1) returns (uint256 r) {
            assertEq(m.saturatingAdd(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.saturatingAdd.selector, a0, a1));
        }
    }

    function testFuzz_SaturatingMul(uint256 a0, uint256 a1) public {
        try ref.saturatingMul(a0, a1) returns (uint256 r) {
            assertEq(m.saturatingMul(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.saturatingMul.selector, a0, a1));
        }
    }

    function testFuzz_Ternary(bool a0, uint256 a1, uint256 a2) public {
        try ref.ternary(a0, a1, a2) returns (uint256 r) {
            assertEq(m.ternary(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.ternary.selector, a0, a1, a2));
        }
    }

    function testFuzz_Coalesce(uint256 a0, uint256 a1) public {
        try ref.coalesce(a0, a1) returns (uint256 r) {
            assertEq(m.coalesce(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.coalesce.selector, a0, a1));
        }
    }

    function testFuzz_Avg(uint256 a0, uint256 a1) public {
        try ref.avg(a0, a1) returns (uint256 r) {
            assertEq(m.avg(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.avg.selector, a0, a1));
        }
    }

    function testFuzz_Savg(uint256 a0, uint256 a1) public {
        try ref.savg(a0, a1) returns (uint256 r) {
            assertEq(m.savg(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.savg.selector, a0, a1));
        }
    }

    function testFuzz_Abs(uint256 a0) public {
        try ref.abs(a0) returns (uint256 r) {
            assertEq(m.abs(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.abs.selector, a0));
        }
    }

    function testFuzz_Dist(uint256 a0, uint256 a1) public {
        try ref.dist(a0, a1) returns (uint256 r) {
            assertEq(m.dist(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.dist.selector, a0, a1));
        }
    }

    function testFuzz_Sdist(uint256 a0, uint256 a1) public {
        try ref.sdist(a0, a1) returns (uint256 r) {
            assertEq(m.sdist(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.sdist.selector, a0, a1));
        }
    }

    function testFuzz_Clamp(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.clamp(a0, a1, a2) returns (uint256 r) {
            assertEq(m.clamp(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.clamp.selector, a0, a1, a2));
        }
    }

    function testFuzz_Sclamp(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.sclamp(a0, a1, a2) returns (uint256 r) {
            assertEq(m.sclamp(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.sclamp.selector, a0, a1, a2));
        }
    }

    function testFuzz_IsEven(uint256 a0) public {
        try ref.isEven(a0) returns (bool r) {
            assertEq(m.isEven(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.isEven.selector, a0));
        }
    }

    function testFuzz_Factorial(uint256 a0) public {
        try ref.factorial(a0) returns (uint256 r) {
            assertEq(m.factorial(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.factorial.selector, a0));
        }
    }

    function testFuzz_Log2(uint256 a0) public {
        try ref.log2(a0) returns (uint256 r) {
            assertEq(m.log2(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.log2.selector, a0));
        }
    }

    function testFuzz_Log2Up(uint256 a0) public {
        try ref.log2Up(a0) returns (uint256 r) {
            assertEq(m.log2Up(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.log2Up.selector, a0));
        }
    }

    function testFuzz_Log10(uint256 a0) public {
        try ref.log10(a0) returns (uint256 r) {
            assertEq(m.log10(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.log10.selector, a0));
        }
    }

    function testFuzz_Log10Up(uint256 a0) public {
        try ref.log10Up(a0) returns (uint256 r) {
            assertEq(m.log10Up(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.log10Up.selector, a0));
        }
    }

    function testFuzz_Log256(uint256 a0) public {
        try ref.log256(a0) returns (uint256 r) {
            assertEq(m.log256(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.log256.selector, a0));
        }
    }

    function testFuzz_Log256Up(uint256 a0) public {
        try ref.log256Up(a0) returns (uint256 r) {
            assertEq(m.log256Up(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.log256Up.selector, a0));
        }
    }

    function testFuzz_Cbrt(uint256 a0) public {
        try ref.cbrt(a0) returns (uint256 r) {
            assertEq(m.cbrt(a0), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.cbrt.selector, a0));
        }
    }

    function testFuzz_MulSqrt(uint256 a0, uint256 a1) public {
        try ref.mulSqrt(a0, a1) returns (uint256 r) {
            assertEq(m.mulSqrt(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.mulSqrt.selector, a0, a1));
        }
    }

    function testFuzz_Rpow(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.rpow(a0, a1, a2) returns (uint256 r) {
            assertEq(m.rpow(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rpow.selector, a0, a1, a2));
        }
    }

    function testFuzz_Lerp(uint256 a0, uint256 a1, uint256 a2, uint256 a3, uint256 a4) public {
        try ref.lerp(a0, a1, a2, a3, a4) returns (uint256 r) {
            assertEq(m.lerp(a0, a1, a2, a3, a4), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.lerp.selector, a0, a1, a2, a3, a4));
        }
    }

    function testFuzz_Slerp(uint256 a0, uint256 a1, uint256 a2, uint256 a3, uint256 a4) public {
        try ref.slerp(a0, a1, a2, a3, a4) returns (uint256 r) {
            assertEq(m.slerp(a0, a1, a2, a3, a4), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.slerp.selector, a0, a1, a2, a3, a4));
        }
    }

    function testFuzz_RawAdd(uint256 a0, uint256 a1) public {
        try ref.rawAdd(a0, a1) returns (uint256 r) {
            assertEq(m.rawAdd(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawAdd.selector, a0, a1));
        }
    }

    function testFuzz_RawSub(uint256 a0, uint256 a1) public {
        try ref.rawSub(a0, a1) returns (uint256 r) {
            assertEq(m.rawSub(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawSub.selector, a0, a1));
        }
    }

    function testFuzz_RawMul(uint256 a0, uint256 a1) public {
        try ref.rawMul(a0, a1) returns (uint256 r) {
            assertEq(m.rawMul(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawMul.selector, a0, a1));
        }
    }

    function testFuzz_RawDiv(uint256 a0, uint256 a1) public {
        try ref.rawDiv(a0, a1) returns (uint256 r) {
            assertEq(m.rawDiv(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawDiv.selector, a0, a1));
        }
    }

    function testFuzz_RawSDiv(uint256 a0, uint256 a1) public {
        try ref.rawSDiv(a0, a1) returns (uint256 r) {
            assertEq(m.rawSDiv(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawSDiv.selector, a0, a1));
        }
    }

    function testFuzz_RawMod(uint256 a0, uint256 a1) public {
        try ref.rawMod(a0, a1) returns (uint256 r) {
            assertEq(m.rawMod(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawMod.selector, a0, a1));
        }
    }

    function testFuzz_RawSMod(uint256 a0, uint256 a1) public {
        try ref.rawSMod(a0, a1) returns (uint256 r) {
            assertEq(m.rawSMod(a0, a1), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawSMod.selector, a0, a1));
        }
    }

    function testFuzz_RawAddMod(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.rawAddMod(a0, a1, a2) returns (uint256 r) {
            assertEq(m.rawAddMod(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawAddMod.selector, a0, a1, a2));
        }
    }

    function testFuzz_RawMulMod(uint256 a0, uint256 a1, uint256 a2) public {
        try ref.rawMulMod(a0, a1, a2) returns (uint256 r) {
            assertEq(m.rawMulMod(a0, a1, a2), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.rawMulMod.selector, a0, a1, a2));
        }
    }

    // ---------------------------------------------------------------- boundaries

    function test_MulDiv_OverflowAndZeroDenominator() public {
        _bothRevert(abi.encodeWithSelector(IMathHarness.mulDiv.selector, MAX, MAX, 1));
        _bothRevert(abi.encodeWithSelector(IMathHarness.mulDiv.selector, 1, 1, 0));
        assertEq(m.mulDiv(MAX, MAX, MAX), MAX);
        assertEq(m.mulDiv(2, 3, 4), 1);
    }

    function test_MulDivChecked_RevertsWhereFullMulDivWouldNot() public {
        // 256-bit product overflow: full variant succeeds, checked variant reverts.
        assertEq(m.fullMulDiv(MAX, 2, 2), MAX);
        _expectRevert(abi.encodeWithSelector(IMathHarness.mulDivChecked.selector, MAX, 2, 2));
        _expectRevert(abi.encodeWithSelector(IMathHarness.mulDivUpChecked.selector, MAX, 2, 2));
        _expectRevert(abi.encodeWithSelector(IMathHarness.mulDivChecked.selector, 1, 1, 0));
    }

    function test_FullMulDivUp_RoundingAndOverflow() public {
        assertEq(m.fullMulDivUp(2, 3, 4), 2);
        assertEq(m.fullMulDivUp(2, 3, 6), 1);
        assertEq(m.mulDivRoundingUp(2, 3, 4), 2);
        _bothRevert(abi.encodeWithSelector(IMathHarness.fullMulDivUp.selector, MAX, MAX, 1));
    }

    function test_FullMulDivN_ShiftEdges() public {
        assertEq(m.fullMulDivN(3, 5, 1), 7);
        // (2^256-1)^2 >> 255 = 2^257 - 4 does NOT fit in 256 bits -> both revert.
        _bothRevert(abi.encodeWithSelector(IMathHarness.fullMulDivN.selector, MAX, MAX, 255));
        assertEq(m.fullMulDivN(MAX, 1, 255), 1); // MAX >> 255 = 1
        assertEq(m.fullMulDivN(1, 1, 0), 1);
        assertEq(m.fullMulDivN(0, MAX, 200), 0);
        // n is masked to 8 bits: 256 behaves as 0.
        assertEq(m.fullMulDivN(3, 5, 256), 15);
        _bothRevert(abi.encodeWithSelector(IMathHarness.fullMulDivN.selector, MAX, MAX, 0));
    }

    function test_FullMulDivUnchecked_ZeroDenominatorIsZero() public {
        assertEq(m.fullMulDivUnchecked(5, 7, 0), 0);
        assertEq(m.fullMulDivUnchecked(MAX, MAX, MAX), MAX);
    }

    function test_Saturating_Edges() public {
        assertEq(m.saturatingAdd(MAX, 5), MAX);
        assertEq(m.saturatingAdd(MAX - 5, 5), MAX);
        assertEq(m.saturatingMul(MAX, 5), MAX);
        assertEq(m.saturatingMul(0, MAX), 0);
        assertEq(m.saturatingSub(3, 5), 0);
        assertEq(m.zeroFloorSub(3, 5), 0);
    }

    function test_Factorial_OverflowBoundary() public {
        assertEq(m.factorial(0), 1);
        assertEq(m.factorial(5), 120);
        assertEq(m.factorial(57), ref.factorial(57));
        _bothRevert(abi.encodeWithSelector(IMathHarness.factorial.selector, 58));
        _bothRevert(abi.encodeWithSelector(IMathHarness.factorial.selector, MAX));
    }

    function test_Logs_ZeroAndPowers() public {
        assertEq(m.log2(0), 0);
        assertEq(m.log2Up(0), 0);
        assertEq(m.log10(0), 0);
        assertEq(m.log10Up(0), 0);
        assertEq(m.log256(0), 0);
        assertEq(m.log256Up(0), 0);
        assertEq(m.log2(8), 3);
        assertEq(m.log2Up(9), 4);
        assertEq(m.log10(100), 2);
        assertEq(m.log10Up(101), 3);
        assertEq(m.log256(256), 1);
        assertEq(m.log256Up(257), 2);
        assertEq(m.log2(MAX), 255);
        assertEq(m.log2Up(MAX), 256);
        assertEq(m.log10(MAX), 77);
        assertEq(m.log10Up(MAX), 78);
    }

    function test_Sqrt_Cbrt_MulSqrt() public {
        assertEq(m.sqrt(0), 0);
        assertEq(m.sqrt(9), 3);
        assertEq(m.sqrt(MAX), 340282366920938463463374607431768211455);
        assertEq(m.cbrt(27), 3);
        assertEq(m.cbrt(MAX), 48740834812604276470692694); // floor((2^256-1)^(1/3))
        assertEq(m.mulSqrt(4, 9), 6);
        assertEq(m.mulSqrt(MAX, MAX), MAX);
        assertEq(m.mulSqrt(MAX, MAX - 1), ref.mulSqrt(MAX, MAX - 1));
    }

    function test_Rpow_Anchors() public {
        uint256 B = 1e18;
        assertEq(m.rpow(2 * B, 2, B), 4 * B);
        assertEq(m.rpow(2 * B, 0, B), B);
        assertEq(m.rpow(0, 0, B), B);
        assertEq(m.rpow(0, 5, B), 0);
        assertEq(m.rpow(B, MAX, B), B);
    }

    function test_Lerp_ClampDirection() public {
        assertEq(m.lerp(0, 100, 50, 0, 100), 50);
        assertEq(m.lerp(0, 100, 0, 0, 100), 0);
        assertEq(m.lerp(0, 100, 100, 0, 100), 100);
        assertEq(m.lerp(0, 100, 200, 0, 100), 100); // clamped
        assertEq(m.lerp(100, 0, 25, 0, 100), 75); // descending
        assertEq(m.lerp(0, 100, 75, 100, 0), 25); // reversed range
        assertEq(m.clamp(15, 1, 10), 10);
        assertEq(m.clamp(0, 1, 10), 1);
        assertEq(m.clamp(5, 1, 10), 5);
    }

    function test_Signed_WordSemantics() public {
        // -1 as a word.
        uint256 neg1 = MAX;
        assertEq(m.smax(neg1, 5), 5);
        assertEq(m.smin(neg1, 5), neg1);
        assertEq(m.abs(neg1), 1);
        assertEq(m.sdist(neg1, 1), 2);
        assertEq(m.savg(neg1, 1), 0);
        assertEq(m.savg(neg1, 0), neg1); // floor(-0.5) = -1
        assertEq(m.sclamp(neg1, 0, 10), 0);
        assertEq(m.slerp(neg1, 1, 0, neg1, 1), 0); // midpoint of [-1, 1]
        assertEq(m.rawSDiv(neg1, 2), 0); // EVM sdiv(-1,2) truncates toward zero
    }

    function test_InvMod() public {
        assertEq(m.invMod(3, 7), 5);
        assertEq(m.invMod(2, 4), 0); // no inverse
        assertEq(m.invMod(0, 7), 0);
    }

    // ---------------------------------------------------------------- helpers

    /// @dev Assert the Plank harness reverts for the given calldata (parity on the
    ///      revert path; revert data is intentionally not compared).
    function _expectRevert(bytes memory data) internal {
        (bool ok,) = address(m).call(data);
        assertFalse(ok, "math harness should revert where reference reverts");
    }

    /// @dev Assert BOTH the reference and the Plank harness revert.
    function _bothRevert(bytes memory data) internal {
        (bool okRef,) = address(ref).call(data);
        assertFalse(okRef, "reference should revert");
        _expectRevert(data);
    }
}
