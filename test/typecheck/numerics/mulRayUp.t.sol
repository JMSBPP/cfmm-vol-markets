// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IRayHarness} from "@type-interfaces/numerics/IRayHarness.sol";

contract MulRayUpTest is PlankTestBase {
    IRayHarness internal ray;
    uint256 internal constant RAY = 1e27;
    uint256 internal constant MAX = type(uint256).max;

    function setUp() public {
        ray = IRayHarness(deployPlank("test/harness/numerics/RayHarness.plk"));
    }

    function test_WhenXIsZeroOrYIsZero() external view {
        // It should return zero.
        assertEq(ray.mulRayUp(0, 123), 0);
        assertEq(ray.mulRayUp(123, 0), 0);
    }

    function test_WhenYEqualsBASE_RAY() external view {
        // It should return x.
        assertEq(ray.mulRayUp(12345, RAY), 12345);
    }

    function test_WhenTheProductIsNotDivisibleByRAY() external view {
        // It should round up.
        assertEq(ray.mulRayUp(1, 1), 1);
        assertEq(ray.mulRayUp(RAY + 1, RAY + 1), RAY + 3);
    }

    function test_WhenTheProductIsDivisibleByRAY() external view {
        // It should equal mulRayDown.
        assertEq(ray.mulRayUp(RAY, RAY), ray.mulRayDown(RAY, RAY));
        assertEq(ray.mulRayUp(2 * RAY, 3), ray.mulRayDown(2 * RAY, 3));
    }

    function test_RevertWhen_TheProductXTimesYOverflowsU256() external {
        // It should revert.
        // Checked 256-bit multiply (vendored solady mulDivUp parity): the
        // product itself must fit u256 even when the quotient would fit.
        vm.expectRevert();
        ray.mulRayUp(MAX / RAY + 1, RAY);
        vm.expectRevert();
        ray.mulRayUp(MAX, MAX);
    }
}