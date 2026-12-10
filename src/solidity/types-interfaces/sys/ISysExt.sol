// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface ISysExt {
    function setSys(address) external;
    function getSys() external returns(address);
}
