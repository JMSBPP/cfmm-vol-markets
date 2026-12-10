// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract DivUD60x18Test is PlankTestBase {
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;
    uint256 internal constant MAX = type(uint256).max;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_WhenXIsZero() external view {
        // It should return zero.
        assertEq(ud.divUD60x18(0, UNIT), 0);
        assertEq(ud.divUD60x18(0, 123), 0);
    }

    function test_WhenYEqualsBASE() external view {
        // It should return x.
        assertEq(ud.divUD60x18(12345, UNIT), 12345);
    }

    function test_WhenXEqualsY() external view {
        // It should return BASE.
        assertEq(ud.divUD60x18(UNIT, UNIT), UNIT);
        assertEq(ud.divUD60x18(12345, 12345), UNIT);
    }

    function test_WhenTheResultIsNotAnInteger() external view {
        // It should round down.
        assertEq(ud.divUD60x18(UNIT, 2 * UNIT), UNIT / 2);
        assertEq(ud.divUD60x18(1, 3), 333333333333333333);
    }

    function test_WhenThe512BitIntermediateOverflowsU256ButTheResultFits() external view {
        // It should succeed via the 512-bit path: x*BASE overflows u256 but /y fits.
        // (2^200 * 1e18) / 2^100 = 2^100 * 1e18.
        uint256 x = uint256(1) << 200;
        uint256 y = uint256(1) << 100;
        assertEq(ud.divUD60x18(x, y), (uint256(1) << 100) * UNIT);
    }

    function test_RevertWhen_YIsZero() external {
        // It should revert.
        vm.expectRevert();
        ud.divUD60x18(UNIT, 0);
    }

    function test_RevertWhen_TheResultOverflowsU256() external {
        // It should revert.
        vm.expectRevert();
        ud.divUD60x18(MAX, 1);
    }
}
