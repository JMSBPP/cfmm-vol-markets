// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract Exp2UD60x18Test is PlankTestBase {
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;
    uint256 internal constant MAX_EXP2_INPUT = 192e18;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_WhenXIsZero() external view {
        // It should return BASE (2^0 = 1).
        assertEq(ud.exp2UD60x18(0), UNIT);
    }

    function test_WhenXIsAWholeNumber() external view {
        // It should return 2^x exactly.
        assertEq(ud.exp2UD60x18(UNIT), 2 * UNIT);
        assertEq(ud.exp2UD60x18(2 * UNIT), 4 * UNIT);
        assertEq(ud.exp2UD60x18(3 * UNIT), 8 * UNIT);
        assertEq(ud.exp2UD60x18(10 * UNIT), 1024 * UNIT);
        assertEq(ud.exp2UD60x18(64 * UNIT), (uint256(1) << 64) * UNIT);
    }

    function test_WhenXIsFractional() external view {
        // It should return a value between 1 and 2 for x in (0,1).
        uint256 r = ud.exp2UD60x18(UNIT / 2); // 2^0.5 = sqrt(2) ~ 1.4142
        assertGt(r, UNIT);
        assertLt(r, 2 * UNIT);
    }

    function test_WhenXIsJustBelowTheBound() external view {
        // It should succeed (largest admissible input).
        assertGt(ud.exp2UD60x18(MAX_EXP2_INPUT - 1), 0);
    }

    function test_RevertWhen_XIsAtOrAboveTheBound() external {
        // It should revert.
        vm.expectRevert();
        ud.exp2UD60x18(MAX_EXP2_INPUT);
    }
}
