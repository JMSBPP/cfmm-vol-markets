// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract UD60x18ConstantsTest is PlankTestBase {
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;

    function setUp() public {
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_Base() external view {
        // It should equal 1e18.
        assertEq(ud.base(), UNIT);
    }

    function test_FromUintToUD60x18() external view {
        // It should scale a whole number by BASE (wrapping).
        assertEq(ud.fromUintToUD60x18(0), 0);
        assertEq(ud.fromUintToUD60x18(1), UNIT);
        assertEq(ud.fromUintToUD60x18(2), 2 * UNIT);
        assertEq(ud.fromUintToUD60x18(12345), 12345 * UNIT);
    }

    function test_Ln10001() external view {
        // It should equal PRB ln(ud(1.0001)) (floor), the tick<->price variance
        // conversion constant. Exact parity is asserted in the differential suite.
        assertEq(ud.ln10001(), 99_995_000_333_302);
    }
}
