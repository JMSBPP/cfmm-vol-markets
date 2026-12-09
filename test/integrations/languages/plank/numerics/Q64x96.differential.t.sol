// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IMathHarness} from "@type-interfaces/numerics/IMathHarness.sol";
import {BunniQ96Reference} from "./BunniQ96Reference.sol";

/// @title Q64x96 differential tests
/// @notice Bit-for-bit parity between the Plank port (src/utils/numerics/Q64x96.plk,
///         exercised via test/harness/numerics/MathHarness.plk) and the vendored
///         bunni-v2 ExpMath / FullMathX96 Solidity references.
/// @dev Parity rule (settled, same as RayMathLib): equal results on success AND
///      both-reverted on overflow / undefined input. Revert DATA need not match.
///      Signed Q64.96 values cross the ABI as raw two's-complement uint256 words.
contract Q64x96DifferentialTest is PlankTestBase {
    IMathHarness internal m;
    BunniQ96Reference internal ref;

    uint256 internal constant Q96 = 1 << 96;
    uint256 internal constant MAX = type(uint256).max;
    // exp underflow / overflow thresholds (bunni ExpMath, Q96-scaled).
    int256 internal constant EXP_MIN = -5272010636899917441709581228290;
    int256 internal constant EXP_MAX = 8731767617365488262831493909354;

    function setUp() public {
        m = IMathHarness(deployPlank("test/harness/numerics/MathHarness.plk"));
        ref = new BunniQ96Reference();
    }

    // ---------------------------------------------------------------- constants

    function test_Constants_Q96() public view {
        assertEq(m.q96(), Q96);
        assertEq(m.q96(), ref.q96());
    }

    // ---------------------------------------------------------------- exp / ln fuzz

    function testFuzz_ExpQ96(uint256 x) public {
        try ref.expQ96(x) returns (uint256 r) {
            assertEq(m.expQ96(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.expQ96.selector, x));
        }
    }

    function testFuzz_LnQ96(uint256 x) public {
        try ref.lnQ96(x) returns (uint256 r) {
            assertEq(m.lnQ96(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.lnQ96.selector, x));
        }
    }

    function testFuzz_LnQ96RoundingUp(uint256 x) public {
        try ref.lnQ96RoundingUp(x) returns (uint256 r) {
            assertEq(m.lnQ96RoundingUp(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.lnQ96RoundingUp.selector, x));
        }
    }

    function testFuzz_FullMulX96(uint256 x, uint256 y) public {
        try ref.fullMulX96(x, y) returns (uint256 r) {
            assertEq(m.fullMulX96(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fullMulX96.selector, x, y));
        }
    }

    function testFuzz_FullMulX96Up(uint256 x, uint256 y) public {
        try ref.fullMulX96Up(x, y) returns (uint256 r) {
            assertEq(m.fullMulX96Up(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fullMulX96Up.selector, x, y));
        }
    }

    function testFuzz_DivQ96RoundUp(uint256 value) public view {
        assertEq(m.divQ96RoundUp(value), ref.divQ96RoundUp(value));
    }

    // Random uint256 words almost never land in exp/ln's valid ranges, so the
    // unbounded fuzz above mostly exercises revert paths. Sweep the live ranges:

    function testFuzz_ExpQ96_ValidRange(uint256 seed) public {
        int256 x = EXP_MIN + 1 + int256(seed % uint256(EXP_MAX - EXP_MIN - 1));
        assertEq(m.expQ96(uint256(x)), ref.expQ96(uint256(x)));
    }

    function testFuzz_LnQ96_ValidRange(uint256 seed) public {
        uint256 x = seed % (1 << 255); // positive int256 words
        if (x == 0) x = 1;
        assertEq(m.lnQ96(x), ref.lnQ96(x));
        assertEq(m.lnQ96RoundingUp(x), ref.lnQ96RoundingUp(x));
    }

    function testFuzz_FullMulX96_Success(uint256 x, uint256 y) public {
        // 160-bit operands: (2^160)^2 >> 96 = 2^224 always fits.
        x = bound(x, 0, (1 << 160) - 1);
        y = bound(y, 0, (1 << 160) - 1);
        assertEq(m.fullMulX96(x, y), ref.fullMulX96(x, y));
        assertEq(m.fullMulX96Up(x, y), ref.fullMulX96Up(x, y));
    }

    // ---------------------------------------------------------------- carrier fuzz

    function testFuzz_FromUintToQ64x96(uint256 n) public {
        try ref.fromUintToQ64x96(n) returns (uint256 r) {
            assertEq(m.fromUintToQ64x96(n), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fromUintToQ64x96.selector, n));
        }
    }

    function testFuzz_FromQ64x96ToUint(uint256 w) public {
        try ref.fromQ64x96ToUint(w) returns (uint256 r) {
            assertEq(m.fromQ64x96ToUint(w), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.fromQ64x96ToUint.selector, w));
        }
    }

    function testFuzz_Q64x96Word(uint256 w) public {
        try ref.Q64x96Word(w) returns (uint256 r) {
            assertEq(m.Q64x96Word(w), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IMathHarness.Q64x96Word.selector, w));
        }
    }

    // ---------------------------------------------------------------- exp / ln boundaries

    function test_ExpQ96_Anchors() public {
        // Parity with the reference is exact; the ideal-value tolerances only
        // bound bunni's inherent rational-approximation error.
        assertEq(m.expQ96(0), ref.expQ96(0));
        assertApproxEqAbs(m.expQ96(0), Q96, 1e6);
        // exp(ln 2) = 2.
        uint256 ln2 = 54916777467707473351141471128;
        assertEq(m.expQ96(ln2), ref.expQ96(ln2));
        assertApproxEqAbs(m.expQ96(ln2), 2 * Q96, 1e6);
        // exp(1) = e.
        assertEq(m.expQ96(Q96), ref.expQ96(Q96));
        assertApproxEqAbs(m.expQ96(Q96), 215364474464724850177511348352, 1e12);
    }

    function test_ExpQ96_UnderflowThreshold() public {
        // x <= EXP_MIN -> 0; just above -> nonzero.
        assertEq(m.expQ96(uint256(EXP_MIN)), 0);
        assertEq(m.expQ96(uint256(EXP_MIN - 1)), 0);
        assertGt(m.expQ96(uint256(EXP_MIN + 1)), 0);
        // -100 in Q96 units is far below EXP_MIN -> 0.
        assertEq(m.expQ96(uint256(int256(-100) * int256(Q96))), 0);
        // int256 min underflows.
        assertEq(m.expQ96(1 << 255), 0);
        // MAX as int256 is -1 WEI (~ -1.26e-29 real), so exp(MAX) ~ 1, NOT 0.
        assertApproxEqAbs(m.expQ96(MAX), Q96, 1e6);
    }

    function test_ExpQ96_OverflowThreshold() public {
        _bothRevert(abi.encodeWithSelector(IMathHarness.expQ96.selector, uint256(EXP_MAX)));
        _bothRevert(abi.encodeWithSelector(IMathHarness.expQ96.selector, uint256(EXP_MAX + 1)));
        // Just below the threshold succeeds and is huge but representable.
        uint256 r = m.expQ96(uint256(EXP_MAX - 1));
        assertGt(r, 1 << 250);
        assertEq(r, ref.expQ96(uint256(EXP_MAX - 1)));
    }

    function test_LnQ96_Anchors() public {
        // Exact parity with the reference; tolerances bound the approx error.
        assertEq(m.lnQ96(Q96), ref.lnQ96(Q96));
        assertApproxEqAbs(m.lnQ96(Q96), 0, 1e10);
        assertEq(m.lnQ96RoundingUp(Q96), ref.lnQ96RoundingUp(Q96));
        assertApproxEqAbs(m.lnQ96RoundingUp(Q96), 0, 1e10);
        // ln(2) = ln 2.
        assertEq(m.lnQ96(2 * Q96), ref.lnQ96(2 * Q96));
        assertApproxEqAbs(m.lnQ96(2 * Q96), 54916777467707473351141471128, 1e10);
        // ln(e) = 1.
        assertEq(m.lnQ96(215364474464724850177511348352), ref.lnQ96(215364474464724850177511348352));
        assertApproxEqAbs(m.lnQ96(215364474464724850177511348352), Q96, 1e10);
    }

    function test_LnQ96_Undefined() public {
        _bothRevert(abi.encodeWithSelector(IMathHarness.lnQ96.selector, 0));
        _bothRevert(abi.encodeWithSelector(IMathHarness.lnQ96.selector, MAX)); // -1
        _bothRevert(abi.encodeWithSelector(IMathHarness.lnQ96.selector, 1 << 255)); // int256 min
        _bothRevert(abi.encodeWithSelector(IMathHarness.lnQ96RoundingUp.selector, 0));
        _bothRevert(abi.encodeWithSelector(IMathHarness.lnQ96RoundingUp.selector, MAX));
    }

    function test_LnQ96_RoundingUpDirection() public {
        // lnRoundingUp(x) >= ln(x), and the gap is at most 1 wei.
        uint256[5] memory xs = [Q96 - 1, Q96 + 1, 2 * Q96 + 12345, 123456789, (1 << 160) - 1];
        for (uint256 i = 0; i < xs.length; i++) {
            int256 down = int256(m.lnQ96(xs[i]));
            int256 up = int256(m.lnQ96RoundingUp(xs[i]));
            assertGe(up, down);
            assertLe(uint256(up - down), 1);
        }
    }

    function testFuzz_ExpLn_RoundTrip(int256 x) public {
        // Restrict to [-10, 10] in Q96 units: exp stays positive, ln(exp(x)) ~ x.
        x = int256(bound(uint256(x), 0, 20 * Q96)) - int256(10 * Q96);
        uint256 e = m.expQ96(uint256(x));
        assertGt(e, 0);
        uint256 back = m.lnQ96(e);
        // ln's rational approx carries ~1e10 wei of error; parity is exact.
        assertEq(back, ref.lnQ96(e));
        assertApproxEqAbs(int256(back), x, 1e10);
    }

    // ---------------------------------------------------------------- fullMulX96 boundaries

    function test_FullMulX96_Anchors() public {
        assertEq(m.fullMulX96(Q96, Q96), Q96); // 1 * 1 = 1
        assertEq(m.fullMulX96(2 * Q96, 3 * Q96), 6 * Q96);
        assertEq(m.fullMulX96(1, 1), 0); // floor(1 / 2^96)
        assertEq(m.fullMulX96Up(1, 1), 1); // ceil(1 / 2^96)
        assertEq(m.fullMulX96Up(Q96, Q96), Q96); // exact, no round-up
        assertEq(m.fullMulX96Up(2 * Q96 + 1, Q96), 2 * Q96 + 1);
        assertEq(m.fullMulX96(0, MAX), 0);
        assertEq(m.fullMulX96Up(0, MAX), 0);
    }

    function test_FullMulX96_Overflow() public {
        _bothRevert(abi.encodeWithSelector(IMathHarness.fullMulX96.selector, MAX, MAX));
        _bothRevert(abi.encodeWithSelector(IMathHarness.fullMulX96Up.selector, MAX, MAX));
        // (2^160-1)^2 / 2^96 = 2^224 - 2^129 + 2^-96 -> floor fits in 256 bits.
        uint256 w = (1 << 160) - 1;
        assertEq(m.fullMulX96(w, w), ref.fullMulX96(w, w));
        // Round-up at the very top: ceil(MAX * 1 / 2^96) fits.
        assertEq(m.fullMulX96Up(MAX, 1), (MAX >> 96) + 1);
    }

    function test_DivQ96RoundUp_Edges() public {
        assertEq(m.divQ96RoundUp(0), 0);
        assertEq(m.divQ96RoundUp(1), 1);
        assertEq(m.divQ96RoundUp(Q96 - 1), 1);
        assertEq(m.divQ96RoundUp(Q96), 1);
        assertEq(m.divQ96RoundUp(Q96 + 1), 2);
        assertEq(m.divQ96RoundUp(MAX), 1 << 160);
    }

    // ---------------------------------------------------------------- carrier boundaries

    function test_Conversions_Anchors() public {
        assertEq(m.fromUintToQ64x96(0), 0);
        assertEq(m.fromUintToQ64x96(1), Q96);
        assertEq(m.fromUintToQ64x96((1 << 64) - 1), ((1 << 64) - 1) << 96);
        _bothRevert(abi.encodeWithSelector(IMathHarness.fromUintToQ64x96.selector, 1 << 64));
        _bothRevert(abi.encodeWithSelector(IMathHarness.fromUintToQ64x96.selector, MAX));

        assertEq(m.fromQ64x96ToUint(0), 0);
        assertEq(m.fromQ64x96ToUint(Q96 - 1), 0); // floor
        assertEq(m.fromQ64x96ToUint(Q96), 1);
        assertEq(m.fromQ64x96ToUint(Q96 + 1), 1);
        assertEq(m.fromQ64x96ToUint((1 << 160) - 1), (1 << 64) - 1);
        // The carrier is the full u256 word: flooring is total, no 160-bit narrowing.
        assertEq(m.fromQ64x96ToUint(1 << 160), 1 << 64);
        assertEq(m.fromQ64x96ToUint(MAX), MAX >> 96);
    }

    function test_WordCarriers() public {
        uint256 w = (1 << 160) - 1;
        assertEq(m.Q64x96Word(w), w); // identity on 160-bit words
        assertEq(m.Q64x96FromWord(w), w);
        // Identity on the full word — no 160-bit narrowing.
        assertEq(m.Q64x96Word(1 << 160), 1 << 160);
        assertEq(m.Q64x96FromWord(1 << 160), 1 << 160);
        assertEq(m.Q64x96Word(MAX), MAX);
        assertEq(m.Q64x96FromWord(MAX), MAX);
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