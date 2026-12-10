// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract MulUD60x18Test is PlankTestBase {
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;
    uint256 internal constant MAX = type(uint256).max;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_WhenXIsZeroOrYIsZero() external view {
        // It should return zero.
        assertEq(ud.mulUD60x18(0, 123), 0);
        assertEq(ud.mulUD60x18(123, 0), 0);
        assertEq(ud.mulUD60x18(0, 0), 0);
    }

    function test_WhenYEqualsBASE() external view {
        // It should return x.
        assertEq(ud.mulUD60x18(12345, UNIT), 12345);
    }

    function test_WhenXAndYBothEqualBASE() external view {
        // It should return BASE.
        assertEq(ud.mulUD60x18(UNIT, UNIT), UNIT);
    }

    function test_WhenTheProductIsNotDivisibleByBASE() external view {
        // It should round down.
        assertEq(ud.mulUD60x18(UNIT + 1, UNIT + 1), UNIT + 2);
        assertEq(ud.mulUD60x18(1, 1), 0);
    }

    function test_WhenThe512BitProductOverflowsU256ButTheResultFits() external view {
        // It should succeed via the 512-bit path (unlike a checked 256-bit mul).
        // 2^200 * 2^100 = 2^300 (overflows u256), / 1e18 fits in u256.
        uint256 expected = 2037035976334486086268445688409378161051468393665936250636140449354381299;
        assertEq(ud.mulUD60x18(uint256(1) << 200, uint256(1) << 100), expected);
    }

    function test_RevertWhen_TheResultOverflowsU256() external {
        // It should revert.
        vm.expectRevert();
        ud.mulUD60x18(MAX, MAX);
    }
}
