// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IRayHarness} from "@type-interfaces/numerics/IRayHarness.sol";

contract DivRayUpTest is PlankTestBase {
    IRayHarness internal ray;
    uint256 internal constant RAY = 1e27;
    uint256 internal constant MAX = type(uint256).max;

    function setUp() public {
        ray = IRayHarness(deployPlank("test/harness/numerics/RayHarness.plk"));
    }

    function test_WhenXIsZero() external view {
        // It should return zero.
        assertEq(ray.divRayUp(0, 123), 0);
    }

    function test_WhenYEqualsBASE_RAY() external view {
        // It should return x.
        assertEq(ray.divRayUp(12345, RAY), 12345);
    }

    function test_WhenXTimesRAYIsNotDivisibleByY() external view {
        // It should round up.
        assertEq(ray.divRayUp(1, 3), RAY / 3 + 1);
    }

    function test_RevertWhen_YIsZero() external {
        // It should revert.
        vm.expectRevert();
        ray.divRayUp(1, 0);
    }

    function test_RevertWhen_XTimesRAYOverflowsU256() external {
        // It should revert.
        // Checked 256-bit multiply (vendored solady mulDivUp parity): x * RAY
        // must fit u256 even when the quotient would fit.
        vm.expectRevert();
        ray.divRayUp(MAX / RAY + 1, RAY);
        vm.expectRevert();
        ray.divRayUp(MAX, 1);
    }
}