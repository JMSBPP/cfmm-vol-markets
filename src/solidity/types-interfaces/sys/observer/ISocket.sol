// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface ISocket {
    event SocketWindowLen(uint256);
    error SocketInvalidEnv();
    function listening() external returns(bool);
    function remainingStateUpdatesToListen() external returns(uint256);
    function stateUpdatesListenedCount() external returns(uint256);
}
