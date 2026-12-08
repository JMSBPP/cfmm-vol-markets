// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface ISys {
    function setStateObserver(address) external;
    function getStateObserver() external returns(address);
}
