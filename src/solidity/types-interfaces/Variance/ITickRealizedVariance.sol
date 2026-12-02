// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface ITickRealizedVariance {
    function readTickRealizedVariance() external returns(uint88);
}
