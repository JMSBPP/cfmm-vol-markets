// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IRayHarness} from "@type-interfaces/numerics/IRayHarness.sol";

contract Ray2Test is PlankTestBase {
    IRayHarness internal ray;

    function setUp() public {
        ray = IRayHarness(deployPlank("test/harness/numerics/RayHarness.plk"));
    }

    function test_ShouldReturnExactlyTenToTheFiftyFourthPower() external view {
        // It should return exactly ten to the fifty fourth power.
        assertEq(ray.ray2(), 1e54);
    }

    function test_ShouldEqualBASE_RAYSquared() external view {
        // It should equal BASE_RAY squared.
        uint256 b = ray.baseRay();
        assertEq(ray.ray2(), b * b);
    }
}