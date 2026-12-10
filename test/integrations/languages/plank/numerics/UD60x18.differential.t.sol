// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";
import {UD60x18Reference} from "./UD60x18Reference.sol";

/// @title UD60x18 differential tests
/// @notice Bit-for-bit parity between the Plank port (src/utils/numerics/UD60x18.plk,
///         exercised via test/harness/numerics/UD60x18Harness.plk) and the vendored
///         PRB-Math UD60x18 Solidity reference (lib/prb-math).
/// @dev Parity rule (as in the RAY slice): equal results on success AND both-reverted
///      on overflow / out-of-domain inputs. Revert DATA need not match (Plank stubs
///      use empty revert data; PRB uses custom errors).
///      EXCEPTION — exp/exp2: the vendored PRB-Math v3.3.2 `prbExp2` contains a
///      byte-guard bug (duplicate 0xFF00000000, missing 0xFF000000) fixed upstream
///      in commit 3d383c8 (v4.0.0) but never backported. The Plank port implements
///      the FIXED algorithm, so exp/exp2 parity is asserted against ref.exp2Fixed /
///      ref.expFixed (PRBExp2Fixed.sol = vendored prbExp2 + that one-line fix).
///      The vendored bug itself is pinned in test_VendoredExp2Bug_Pin below.
contract UD60x18DifferentialTest is PlankTestBase {
    IUD60x18Harness internal ud;
    UD60x18Reference internal ref;

    uint256 internal constant UNIT = 1e18;
    uint256 internal constant MAX = type(uint256).max;
    uint256 internal constant MAX_EXP_INPUT = 133_084258667509499441;
    uint256 internal constant MAX_EXP2_INPUT = 192e18;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
        ref = new UD60x18Reference();
    }

    // ---------------------------------------------------------------- constants

    function test_Constants_Base() public view {
        assertEq(ud.base(), ref.base());
        assertEq(ud.base(), UNIT);
    }

    function test_Constants_Ln10001() public view {
        // The tick<->price variance conversion constant must equal PRB ln(ud(1.0001)).
        assertEq(ud.ln10001(), ref.ln10001());
    }

    // ---------------------------------------------------------------- mul

    function testFuzz_Mul(uint256 x, uint256 y) public {
        try ref.mulUD60x18(x, y) returns (uint256 r) {
            assertEq(ud.mulUD60x18(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.mulUD60x18.selector, x, y));
        }
    }

    function test_Mul_Boundaries() public {
        _mulCase(0, 0);
        _mulCase(0, MAX);
        _mulCase(MAX, 0);
        _mulCase(1, 1);
        _mulCase(UNIT, UNIT);
        _mulCase(UNIT + 1, UNIT + 1); // rounding
        _mulCase(MAX / UNIT, UNIT);
        _mulCase(MAX / UNIT + 1, UNIT); // overflow
        _mulCase(MAX, MAX); // overflow
        _mulCase(uint256(1) << 200, uint256(1) << 100); // 512-bit path
    }

    function _mulCase(uint256 x, uint256 y) internal {
        try ref.mulUD60x18(x, y) returns (uint256 r) {
            assertEq(ud.mulUD60x18(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.mulUD60x18.selector, x, y));
        }
    }

    // ---------------------------------------------------------------- div

    function testFuzz_Div(uint256 x, uint256 y) public {
        try ref.divUD60x18(x, y) returns (uint256 r) {
            assertEq(ud.divUD60x18(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.divUD60x18.selector, x, y));
        }
    }

    function test_Div_Boundaries() public {
        _divCase(0, 1);
        _divCase(0, UNIT);
        _divCase(1, UNIT);
        _divCase(UNIT, UNIT);
        _divCase(1, 3); // rounding
        _divCase(MAX / UNIT, UNIT);
        _divCase(MAX / UNIT + 1, UNIT); // overflow
        _divCase(MAX, 1); // overflow
        _divCase(1, 0); // div by zero
        _divCase(UNIT, 0); // div by zero
        _divCase(uint256(1) << 200, uint256(1) << 100); // 512-bit path
    }

    function _divCase(uint256 x, uint256 y) internal {
        try ref.divUD60x18(x, y) returns (uint256 r) {
            assertEq(ud.divUD60x18(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.divUD60x18.selector, x, y));
        }
    }

    // ---------------------------------------------------------------- exp2
    // Parity target: upstream-FIXED prbExp2 (see contract @dev and PRBExp2Fixed.sol).

    function testFuzz_Exp2(uint256 x) public {
        try ref.exp2Fixed(x) returns (uint256 r) {
            assertEq(ud.exp2UD60x18(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.exp2UD60x18.selector, x));
        }
    }

    function testFuzz_Exp2_Success(uint256 x) public view {
        x = bound(x, 0, MAX_EXP2_INPUT - 1);
        assertEq(ud.exp2UD60x18(x), ref.exp2Fixed(x));
    }

    function test_Exp2_Boundaries() public {
        _exp2Case(0);
        _exp2Case(UNIT);
        _exp2Case(2 * UNIT);
        _exp2Case(64 * UNIT);
        _exp2Case(MAX_EXP2_INPUT - 1);
        _exp2Case(MAX_EXP2_INPUT); // revert
        _exp2Case(MAX); // revert
    }

    function _exp2Case(uint256 x) internal {
        try ref.exp2Fixed(x) returns (uint256 r) {
            assertEq(ud.exp2UD60x18(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.exp2UD60x18.selector, x));
        }
    }

    /// @notice Pins the vendored v3.3.2 prbExp2 byte-guard bug so the divergence
    ///         from the vendored reference is deliberate and documented, not silent.
    ///         x = 1264832 (raw UD60x18): x_192x64 has bits 24-31 set and bits 32-39
    ///         clear, so the vendored duplicate guard skips those factors.
    function test_VendoredExp2Bug_Pin() public view {
        uint256 x = 1264832;
        uint256 vendored = ref.exp2UD60x18(x);
        uint256 fixedResult = ref.exp2Fixed(x);
        assertEq(vendored, 1000000000000246301); // wrong: factors skipped
        assertEq(fixedResult, 1000000000000876714); // correct: 2^x, matches Plank
        assertEq(ud.exp2UD60x18(x), fixedResult);
        assertTrue(vendored != fixedResult);
    }

    // ---------------------------------------------------------------- exp
    // Parity target: upstream-FIXED prbExp2 (see contract @dev and PRBExp2Fixed.sol).

    function testFuzz_Exp(uint256 x) public {
        try ref.expFixed(x) returns (uint256 r) {
            assertEq(ud.expUD60x18(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.expUD60x18.selector, x));
        }
    }

    function testFuzz_Exp_Success(uint256 x) public view {
        x = bound(x, 0, MAX_EXP_INPUT - 1);
        assertEq(ud.expUD60x18(x), ref.expFixed(x));
    }

    function test_Exp_Boundaries() public {
        _expCase(0);
        _expCase(UNIT);
        _expCase(MAX_EXP_INPUT - 1);
        _expCase(MAX_EXP_INPUT); // revert
        _expCase(MAX); // revert
    }

    function _expCase(uint256 x) internal {
        try ref.expFixed(x) returns (uint256 r) {
            assertEq(ud.expUD60x18(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.expUD60x18.selector, x));
        }
    }

    // ---------------------------------------------------------------- log2

    function testFuzz_Log2(uint256 x) public {
        try ref.log2UD60x18(x) returns (uint256 r) {
            assertEq(ud.log2UD60x18(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.log2UD60x18.selector, x));
        }
    }

    function testFuzz_Log2_Success(uint256 x) public view {
        x = bound(x, UNIT, MAX);
        assertEq(ud.log2UD60x18(x), ref.log2UD60x18(x));
    }

    function test_Log2_Boundaries() public {
        _log2Case(UNIT);
        _log2Case(2 * UNIT);
        _log2Case(4 * UNIT);
        _log2Case(3 * UNIT); // fractional
        _log2Case(MAX);
        _log2Case(UNIT - 1); // revert
        _log2Case(0); // revert
    }

    function _log2Case(uint256 x) internal {
        try ref.log2UD60x18(x) returns (uint256 r) {
            assertEq(ud.log2UD60x18(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.log2UD60x18.selector, x));
        }
    }

    // ---------------------------------------------------------------- ln

    function testFuzz_Ln(uint256 x) public {
        try ref.lnUD60x18(x) returns (uint256 r) {
            assertEq(ud.lnUD60x18(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.lnUD60x18.selector, x));
        }
    }

    function testFuzz_Ln_Success(uint256 x) public view {
        x = bound(x, UNIT, MAX);
        assertEq(ud.lnUD60x18(x), ref.lnUD60x18(x));
    }

    function test_Ln_Boundaries() public {
        _lnCase(UNIT);
        _lnCase(2 * UNIT);
        _lnCase(MAX);
        _lnCase(UNIT - 1); // revert
        _lnCase(0); // revert
    }

    function _lnCase(uint256 x) internal {
        try ref.lnUD60x18(x) returns (uint256 r) {
            assertEq(ud.lnUD60x18(x), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IUD60x18Harness.lnUD60x18.selector, x));
        }
    }

    // ---------------------------------------------------------------- helpers

    /// @dev Assert the Plank harness reverts for the given calldata (parity on the
    ///      revert path; revert data is intentionally not compared).
    function _expectRevert(bytes memory data) internal {
        (bool ok,) = address(ud).call(data);
        assertFalse(ok, "ud should revert where reference reverts");
    }
}
