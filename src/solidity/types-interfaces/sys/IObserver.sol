// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface IObserver{ 
  function updateTick(int24,int24) external;
  function syncStateObserverWrtSys(uint256) external;
}
