// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {IImpliedVariance} from "@type-interfaces/Variance/IImpliedVariance.sol";
import {ITickRealizedVariance} from "@type-interfaces/Variance/ITickRealizedVariance.sol";
import {ITick} from "@type-interfaces/cfmm_types/ITick.sol";

interface IObserver is ITick, IImpliedVariance, ITickRealizedVariance { 
  function syncStateObserverWrtSys(uint256) external;
}
