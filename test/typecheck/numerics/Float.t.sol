// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {Float, FloatLib} from "@cavalre/FloatLib.sol";

interface IFloatHarness {
    function floatToQ64x96(int256) external returns (uint256);
}

/// @dev Plank Float.plk/Q64x96.plk `fromFloatToQ64x96` vs FloatLib.toQ64x96 (reference).
contract FloatToQ64x96ParityTest is BaseTest {
    address floatHarness = makeAddr("cfmm-vol-markets.floatHarness");

    function setUp() public override {
        super.setUp();
        deployCodeTo(floatHarness, compilePlank("test/harness/numerics/FloatHarness.plk"));
    }

    function ref(Float x) external pure returns (uint256) {
        return FloatLib.toQ64x96(x);
    }

    function test__fuzz__FloatToQ64x96Parity(int72 m, int16 e) external {
        Float x = FloatLib.from(int256(m), int256(e));
        (bool okRef, bytes memory rRef) = address(this).call(abi.encodeCall(this.ref, (x)));
        (bool okPlk, bytes memory rPlk) =
            floatHarness.call(abi.encodeCall(IFloatHarness.floatToQ64x96, (Float.unwrap(x))));
        assertEq(okPlk, okRef, "revert parity");
        if (okRef) assertEq(abi.decode(rPlk, (uint256)), abi.decode(rRef, (uint256)), "value parity");
    }

    function test__FloatToQ64x96Edges() external pure {
        assertEq(FloatLib.toQ64x96(FloatLib.ZERO), 0);
        assertEq(FloatLib.toQ64x96(FloatLib.ONE), 1 << 96);
        assertEq(FloatLib.toQ64x96(FloatLib.HALF), 1 << 95);
        assertEq(FloatLib.toQ64x96(FloatLib.from(1, -60)), 0);
    }

    function test__FloatToQ64x96RevertsNegative() external {
        vm.expectRevert(FloatLib.FloatNegativeValue.selector);
        this.ref(FloatLib.minus(FloatLib.ONE));
    }

    function test__FloatToQ64x96RevertsAt2pow64() external {
        vm.expectRevert(FloatLib.FloatToQ64x96__Overflow.selector);
        this.ref(FloatLib.toFloat(uint256(1) << 64, 0));
    }
}
