// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IRayHarness} from "@type-interfaces/numerics/IRayHarness.sol";

contract BaseRayTest is PlankTestBase {
    IRayHarness internal ray;

    function setUp() public {
        ray = IRayHarness(deployPlank("test/harness/numerics/RayHarness.plk"));
    }

    function test_ItShouldReturnExactlyTenToTheTwentySeventhPower() external view {
        // It should return exactly ten to the twenty seventh power.
        assertEq(ray.baseRay(), 1e27);
    }

    function test_ItShouldFitInAU256Word() external view {
        // It should fit in a u256 word.
        assertEq(ray.baseRay(), uint256(1e27));
    }
}