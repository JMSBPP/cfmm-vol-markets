// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IRayHarness} from "@type-interfaces/numerics/IRayHarness.sol";

contract MulRayDownTest is PlankTestBase {
    IRayHarness internal ray;
    uint256 internal constant RAY = 1e27;
    uint256 internal constant MAX = type(uint256).max;

    function setUp() public {
        ray = IRayHarness(deployPlank("test/harness/numerics/RayHarness.plk"));
    }

    function test_WhenXIsZeroOrYIsZero() external view {
        // It should return zero.
        assertEq(ray.mulRayDown(0, 123), 0);
        assertEq(ray.mulRayDown(123, 0), 0);
        assertEq(ray.mulRayDown(0, 0), 0);
    }

    function test_WhenYEqualsBASE_RAY() external view {
        // It should return x.
        assertEq(ray.mulRayDown(12345, RAY), 12345);
    }

    function test_WhenXAndYBothEqualBASE_RAY() external view {
        // It should return BASE_RAY.
        assertEq(ray.mulRayDown(RAY, RAY), RAY);
    }

    function test_WhenTheProductIsNotDivisibleByRAY() external view {
        // It should round down.
        // (RAY+1)*(RAY+1) = RAY^2 + 2*RAY + 1; /RAY = RAY + 2 + 1/RAY -> floor RAY+2.
        assertEq(ray.mulRayDown(RAY + 1, RAY + 1), RAY + 2);
        assertEq(ray.mulRayDown(1, 1), 0);
    }

    function test_RevertWhen_TheProductXTimesYOverflowsU256() external {
        // It should revert.
        vm.expectRevert();
        ray.mulRayDown(MAX, MAX);
    }
}