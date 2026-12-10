// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import { UD60x18 } from "@prb/math/UD60x18.sol";

interface IFixedVarianceLeg {
    event FixedLegVariance(UD60x18,uint256);
}
