// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract Log2UD60x18Test is PlankTestBase {
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_WhenXIsOne() external view {
        // It should return zero (log2(1) = 0).
        assertEq(ud.log2UD60x18(UNIT), 0);
    }

    function test_WhenXIsAPowerOfTwo() external view {
        // It should return the exact integer exponent.
        assertEq(ud.log2UD60x18(2 * UNIT), UNIT);
        assertEq(ud.log2UD60x18(4 * UNIT), 2 * UNIT);
        assertEq(ud.log2UD60x18(8 * UNIT), 3 * UNIT);
        assertEq(ud.log2UD60x18(1024 * UNIT), 10 * UNIT);
        assertEq(ud.log2UD60x18((uint256(1) << 64) * UNIT), 64 * UNIT);
    }

    function test_WhenXIsNotAPowerOfTwo() external view {
        // It should return a fractional value: log2(3) ~ 1.585.
        uint256 r = ud.log2UD60x18(3 * UNIT);
        assertGt(r, UNIT);
        assertLt(r, 2 * UNIT);
    }

    function test_RevertWhen_XIsBelowOne() external {
        // It should revert.
        vm.expectRevert();
        ud.log2UD60x18(UNIT - 1);
    }

    function test_RevertWhen_XIsZero() external {
        // It should revert.
        vm.expectRevert();
        ud.log2UD60x18(0);
    }
}
