// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IRayHarness} from "@type-interfaces/numerics/IRayHarness.sol";
import {RayMathLibReference} from "./RayMathLibReference.sol";

/// @title RayMathLib differential tests
/// @notice Bit-for-bit parity between the Plank port (src/utils/numerics/RAY.plk,
///         exercised via test/harness/numerics/RayHarness.plk) and the vendored
///         angstrom RayMathLib Solidity reference.
/// @dev Parity rule (settled): equal results on success AND both-reverted on
///      overflow / zero-denominator. Revert DATA need not match (Plank stubs and
///      solady use different revert encodings than Solidity panics).
contract RayMathLibDifferentialTest is PlankTestBase {
    IRayHarness internal ray;
    RayMathLibReference internal ref;

    uint256 internal constant RAY = 1e27;
    uint256 internal constant RAY_2 = 1e54;
    uint256 internal constant MAX = type(uint256).max;

    function setUp() public {
        ray = IRayHarness(deployPlank("test/harness/numerics/RayHarness.plk"));
        ref = new RayMathLibReference();
    }

    // ---------------------------------------------------------------- constants

    function test_Constants_BaseRay() public view {
        assertEq(ray.baseRay(), ref.baseRay());
        assertEq(ray.baseRay(), RAY);
    }

    function test_Constants_Ray2() public view {
        assertEq(ray.ray2(), ref.ray2());
        assertEq(ray.ray2(), RAY_2);
    }

    // ---------------------------------------------------------------- mulRayDown

    function testFuzz_MulRayDown(uint256 x, uint256 y) public {
        try ref.mulRayDown(x, y) returns (uint256 r) {
            assertEq(ray.mulRayDown(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IRayHarness.mulRayDown.selector, x, y));
        }
    }

    function test_MulRayDown_Boundaries() public {
        _mulRayDownCase(0, 0);
        _mulRayDownCase(0, MAX);
        _mulRayDownCase(MAX, 0);
        _mulRayDownCase(1, 1);
        _mulRayDownCase(RAY, RAY);
        _mulRayDownCase(RAY, 1);
        _mulRayDownCase(MAX / RAY, RAY);
        _mulRayDownCase(MAX / RAY + 1, RAY); // overflow
        _mulRayDownCase(MAX, MAX); // overflow
        _mulRayDownCase(RAY + 1, RAY + 1); // rounding
    }

    function _mulRayDownCase(uint256 x, uint256 y) internal {
        try ref.mulRayDown(x, y) returns (uint256 r) {
            assertEq(ray.mulRayDown(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IRayHarness.mulRayDown.selector, x, y));
        }
    }

    // ---------------------------------------------------------------- mulRayUp

    function testFuzz_MulRayUp(uint256 x, uint256 y) public {
        try ref.mulRayUp(x, y) returns (uint256 r) {
            assertEq(ray.mulRayUp(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IRayHarness.mulRayUp.selector, x, y));
        }
    }

    function test_MulRayUp_Boundaries() public {
        _mulRayUpCase(0, 0);
        _mulRayUpCase(0, MAX);
        _mulRayUpCase(1, 1); // rounds up to 1
        _mulRayUpCase(RAY, RAY);
        _mulRayUpCase(RAY + 1, RAY + 1);
        _mulRayUpCase(MAX / RAY, RAY);
        _mulRayUpCase(MAX / RAY + 1, RAY); // overflow
        _mulRayUpCase(MAX, MAX); // overflow
    }

    function _mulRayUpCase(uint256 x, uint256 y) internal {
        try ref.mulRayUp(x, y) returns (uint256 r) {
            assertEq(ray.mulRayUp(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IRayHarness.mulRayUp.selector, x, y));
        }
    }

    // ---------------------------------------------------------------- divRayDown

    function testFuzz_DivRayDown(uint256 x, uint256 y) public {
        try ref.divRayDown(x, y) returns (uint256 r) {
            assertEq(ray.divRayDown(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IRayHarness.divRayDown.selector, x, y));
        }
    }

    function test_DivRayDown_Boundaries() public {
        _divRayDownCase(0, 1);
        _divRayDownCase(0, RAY);
        _divRayDownCase(1, RAY);
        _divRayDownCase(RAY, RAY);
        _divRayDownCase(MAX / RAY, RAY);
        _divRayDownCase(MAX / RAY + 1, RAY); // overflow
        _divRayDownCase(1, 0); // div by zero
        _divRayDownCase(RAY, 0); // div by zero
        _divRayDownCase(1, 3); // rounding
    }

    function _divRayDownCase(uint256 x, uint256 y) internal {
        try ref.divRayDown(x, y) returns (uint256 r) {
            assertEq(ray.divRayDown(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IRayHarness.divRayDown.selector, x, y));
        }
    }

    // ---------------------------------------------------------------- divRayUp

    function testFuzz_DivRayUp(uint256 x, uint256 y) public {
        try ref.divRayUp(x, y) returns (uint256 r) {
            assertEq(ray.divRayUp(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IRayHarness.divRayUp.selector, x, y));
        }
    }

    function test_DivRayUp_Boundaries() public {
        _divRayUpCase(0, 1);
        _divRayUpCase(0, RAY);
        _divRayUpCase(1, RAY);
        _divRayUpCase(RAY, RAY);
        _divRayUpCase(1, 3); // rounds up
        _divRayUpCase(MAX / RAY, RAY);
        _divRayUpCase(MAX / RAY + 1, RAY); // overflow
        _divRayUpCase(1, 0); // div by zero
    }

    function _divRayUpCase(uint256 x, uint256 y) internal {
        try ref.divRayUp(x, y) returns (uint256 r) {
            assertEq(ray.divRayUp(x, y), r);
        } catch {
            _expectRevert(abi.encodeWithSelector(IRayHarness.divRayUp.selector, x, y));
        }
    }

    // ---------------------------------------------------------------- invRayUnchecked

    function testFuzz_InvRayUnchecked(uint256 x) public view {
        // Total: never reverts, x == 0 returns 0.
        assertEq(ray.invRayUnchecked(x), ref.invRayUnchecked(x));
    }

    function test_InvRayUnchecked_Boundaries() public view {
        assertEq(ray.invRayUnchecked(0), 0);
        assertEq(ray.invRayUnchecked(1), RAY_2);
        assertEq(ray.invRayUnchecked(RAY), RAY);
        assertEq(ray.invRayUnchecked(RAY_2), 1);
        assertEq(ray.invRayUnchecked(RAY_2 + 1), 0);
        assertEq(ray.invRayUnchecked(MAX), 0);
        assertEq(ray.invRayUnchecked(3), RAY_2 / 3);
    }

    // ---------------------------------------------------------------- helpers

    /// @dev Assert the Plank harness reverts for the given calldata (parity on the
    ///      revert path; revert data is intentionally not compared).
    function _expectRevert(bytes memory data) internal {
        (bool ok,) = address(ray).call(data);
        assertFalse(ok, "ray should revert where reference reverts");
    }
}