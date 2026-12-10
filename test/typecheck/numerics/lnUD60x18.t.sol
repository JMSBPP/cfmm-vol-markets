// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract LnUD60x18Test is PlankTestBase {
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_WhenXIsOne() external view {
        // It should return zero (ln(1) = 0).
        assertEq(ud.lnUD60x18(UNIT), 0);
    }

    function test_WhenXIsTwo() external view {
        // It should return ln(2) * BASE ~ 0.6931e18.
        assertEq(ud.lnUD60x18(2 * UNIT), 693147180559945309);
    }

    function test_WhenXIsE() external view {
        // It should return ~BASE (ln(e) = 1).
        uint256 r = ud.lnUD60x18(2718281828459045235);
        assertGt(r, UNIT - 1e10);
        assertLt(r, UNIT + 1e10);
    }

    function test_RevertWhen_XIsBelowOne() external {
        // It should revert.
        vm.expectRevert();
        ud.lnUD60x18(UNIT - 1);
    }

    function test_RevertWhen_XIsZero() external {
        // It should revert.
        vm.expectRevert();
        ud.lnUD60x18(0);
    }
}
