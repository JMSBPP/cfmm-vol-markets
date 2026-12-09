// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract FromUD60x18ToUintTest is PlankTestBase {
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;
    uint256 internal constant MAX = type(uint256).max;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_WhenXIsZero() external view {
        // It should return zero.
        assertEq(ud.fromUD60x18ToUint(0), 0);
    }

    function test_WhenXIsBelowBASE() external view {
        // It should return zero (floor).
        assertEq(ud.fromUD60x18ToUint(1), 0);
        assertEq(ud.fromUD60x18ToUint(UNIT - 1), 0);
    }

    function test_WhenXEqualsBASE() external view {
        // It should return one.
        assertEq(ud.fromUD60x18ToUint(UNIT), 1);
    }

    function test_WhenXIsNotDivisibleByBASE() external view {
        // It should round down.
        assertEq(ud.fromUD60x18ToUint(UNIT + 1), 1);
        assertEq(ud.fromUD60x18ToUint(2 * UNIT - 1), 1);
        assertEq(ud.fromUD60x18ToUint(12345 * UNIT + UNIT / 2), 12345);
    }

    function test_WhenXIsMAX_UD60x18() external view {
        // It should return MAX_UD60x18 divided by BASE (total, never reverts).
        assertEq(ud.fromUD60x18ToUint(MAX), MAX / UNIT);
    }
}