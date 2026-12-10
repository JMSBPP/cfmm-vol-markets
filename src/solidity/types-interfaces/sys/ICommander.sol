// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {IFixedVarianceLeg} from "@type-interfaces/Variance/IFixedVarianceLeg.sol";
import {IFloatingVarianceLeg} from "@type-interfaces/Variance/IFloatingVarianceLeg.sol";
import {IInputVariance} from "@type-interfaces/Variance/IInputVariance.sol";

interface ICommander is IFixedVarianceLeg, IFloatingVarianceLeg ,IInputVariance {}
