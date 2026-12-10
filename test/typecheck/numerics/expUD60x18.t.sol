// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract ExpUD60x18Test is PlankTestBase {
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;
    uint256 internal constant MAX_EXP_INPUT = 133_084258667509499441;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_WhenXIsZero() external view {
        // It should return BASE (e^0 = 1).
        assertEq(ud.expUD60x18(0), UNIT);
    }

    function test_WhenXIsOne() external view {
        // It should return e * BASE ~ 2.71828e18. The PRB algorithm truncates:
        // exp(1e18) = 2718281828459045234, one ulp below the correctly-rounded
        // 2718281828459045235. This is the PRB result (verified against the
        // upstream-fixed prbExp2, see PRBExp2Fixed.sol), not a port defect.
        uint256 r = ud.expUD60x18(UNIT);
        assertEq(r, 2718281828459045234);
    }

    function test_WhenXIsSmall() external view {
        // It should return a value > BASE for x > 0.
        assertGt(ud.expUD60x18(UNIT / 2), UNIT);
    }

    function test_WhenXIsJustBelowTheBound() external view {
        // It should succeed (largest admissible input).
        assertGt(ud.expUD60x18(MAX_EXP_INPUT - 1), 0);
    }

    function test_RevertWhen_XIsAtOrAboveTheBound() external {
        // It should revert.
        vm.expectRevert();
        ud.expUD60x18(MAX_EXP_INPUT);
    }
}
