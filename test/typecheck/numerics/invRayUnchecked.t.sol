// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.0;

contract InvRayUncheckedTest {
    function test_WhenXIsZero() external {
        // It should return zero without reverting.
    }

    function test_WhenXEqualsBASE_RAY() external {
        // It should return BASE_RAY.
    }

    function test_WhenXEqualsRAY_2() external {
        // It should return one.
    }

    function test_WhenXIsGreaterThanRAY_2() external {
        // It should return zero.
    }

    function test_WhenRAY_2IsNotDivisibleByX() external {
        // It should round down.
    }
}
