// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface IEnv {
    function setIO(address) external;
    function IO() external returns(address);
    function setPoolManager(address) external;
    function setPositionManager(address) external;
    // todo: this is tmp
    function setTickAligner(address) external;
    function setPair(address,address,bool) external;
    function getMarketKey() external returns(bytes memory);
    function asset() external returns(address); 
}
