// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.0;

contract DivRayDownTest {
    function test_WhenXIsZero() external {
        // It should return zero.
    }

    function test_WhenYEqualsBASE_RAY() external {
        // It should return x.
    }

    function test_WhenXTimesRAYIsNotDivisibleByY() external {
        // It should round down.
    }

    function test_RevertWhen_YIsZero() external {
        // It should revert.
    }

    function test_RevertWhen_XTimesRAYOverflowsU256() external {
        // It should revert.
    }
}
