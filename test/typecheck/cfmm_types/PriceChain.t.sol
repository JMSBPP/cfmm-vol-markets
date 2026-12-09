// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {IPriceChainHarness} from "@type-interfaces/cfmm_types/IPriceChainHarness.sol";
import {IUD60x18Harness} from "@type-interfaces/numerics/IUD60x18Harness.sol";

contract PriceChainTest is PlankTestBase {
    IPriceChainHarness internal pc;
    IUD60x18Harness internal ud;
    uint256 internal constant UNIT = 1e18;
    uint256 internal constant MAX = type(uint256).max;
    // ln(1.0001) in UD60x18, mirrors LN_10001_UD60x18 in UD60x18.plk.
    uint256 internal constant LN_10001 = 99_995_000_333_302;
    // Q96: sqrt price word at tick 0 (price 1.0).
    uint256 internal constant Q96 = 1 << 96;

    function setUp() public {
        pc = IPriceChainHarness(deployPlank("test/harness/cfmm_types/PriceChainHarness.plk"));
        ud = IUD60x18Harness(deployPlank("test/harness/numerics/UD60x18Harness.plk"));
    }

    function test_WhenBpsFromTickIsCalledAtTickZero() external view {
        // It should return BASE, price one in UD60x18.
        assertEq(pc.bpsFromTick(0), UNIT);
    }

    function test_WhenBpsFromTickIsCalledOnABoundedTickRange(int256 tick) external view {
        // Keep p·1e18 ≫ 1 so the two floors cannot eat a whole tick step.
        int256 t = bound(tick, -100_000, 100_000);
        uint256 bpsT = pc.bpsFromTick(uint256(t));

        // It should be strictly increasing in tick.
        assertGt(pc.bpsFromTick(uint256(t + 1)), bpsT);

        // It should match exp of t times ln 1.0001 within relative tolerance.
        uint256 absT = uint256(t < 0 ? -t : t);
        uint256 expAbs = ud.expUD60x18(absT * LN_10001);
        uint256 expected = t < 0 ? ud.divUD60x18(UNIT, expAbs) : expAbs;
        // 1e-6 relative: covers getSqrtRatioAtTick ratio-chain error + two floors.
        assertApproxEqRel(bpsT, expected, 1e12);
    }

    function test_WhenPriceFromSqrtPriceIsCalledAtSEqualToTwoToThe96() external view {
        // It should return BASE.
        assertEq(pc.priceFromSqrtPrice(Q96), UNIT);
    }

    function test_WhenPriceWordIsCalled(uint256 x) external view {
        // It should return the carrier word unchanged.
        assertEq(pc.priceWord(x), x);
    }

    function test_WhenPriceUintIsCalled() external view {
        // It should return the integer part, rounded down.
        assertEq(pc.priceUint(0), 0);
        assertEq(pc.priceUint(1), 0);
        assertEq(pc.priceUint(UNIT - 1), 0);
        assertEq(pc.priceUint(UNIT), 1);
        assertEq(pc.priceUint(UNIT + 1), 1);
        assertEq(pc.priceUint(12345 * UNIT + UNIT / 2), 12345);
    }

    modifier whenPriceFromUintIsCalled() {
        _;
    }

    function test_WhenPriceFromUintIsCalled() external view whenPriceFromUintIsCalled {
        // It should scale by BASE.
        assertEq(pc.priceFromUint(0), 0);
        assertEq(pc.priceFromUint(1), UNIT);
        assertEq(pc.priceFromUint(12345), 12345 * UNIT);
        assertEq(pc.priceFromUint(MAX / UNIT), (MAX / UNIT) * UNIT);
    }

    function test_RevertWhen_NExceedsMAX_UD60x18DividedByBASE() external whenPriceFromUintIsCalled {
        // It should revert.
        vm.expectRevert();
        pc.priceFromUint(MAX / UNIT + 1);
    }
}