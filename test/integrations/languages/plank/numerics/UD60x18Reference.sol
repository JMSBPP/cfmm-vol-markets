// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {UD60x18} from "@prb/math/ud60x18/ValueType.sol";
import {wrap, unwrap} from "@prb/math/ud60x18/Casting.sol";
import {mul, div, exp, exp2, ln, log2} from "@prb/math/ud60x18/Math.sol";
import {PRBExp2Fixed} from "./PRBExp2Fixed.sol";

/// @notice External wrapper around the vendored PRB-Math UD60x18 so differential
///         tests can `try/catch` each op and compare revert behavior with the Plank
///         port (src/utils/numerics/UD60x18.plk).
contract UD60x18Reference {
    function base() external pure returns (uint256) {
        return 1e18;
    }

    function ln10001() external pure returns (uint256) {
        return unwrap(ln(wrap(1000100000000000000)));
    }

    function mulUD60x18(uint256 x, uint256 y) external pure returns (uint256) {
        return unwrap(mul(wrap(x), wrap(y)));
    }

    function divUD60x18(uint256 x, uint256 y) external pure returns (uint256) {
        return unwrap(div(wrap(x), wrap(y)));
    }

    function exp2UD60x18(uint256 x) external pure returns (uint256) {
        return unwrap(exp2(wrap(x)));
    }

    function expUD60x18(uint256 x) external pure returns (uint256) {
        return unwrap(exp(wrap(x)));
    }

    // ------------------------------------------------------------------
    // Upstream-fixed exp2/exp (prb-math commit 3d383c8, v4.0.0+). The vendored
    // v3.3.2 prbExp2 has a duplicate byte guard (0xFF00000000 twice, missing
    // 0xFF000000) that silently drops the bits 24-31 factors for inputs whose
    // bits 32-39 are zero. The Plank port implements the FIXED algorithm, so
    // exp/exp2 differential parity targets these wrappers. Wrapper semantics
    // (bounds, unchecked x*LOG2_E, 192.64 conversion) mirror ud60x18/Math.sol.
    // ------------------------------------------------------------------

    function exp2Fixed(uint256 x) external pure returns (uint256) {
        if (x >= 192e18) {
            revert("PRBMath_UD60x18_Exp2_InputTooBig");
        }
        uint256 x_192x64 = (x << 64) / 1e18;
        return PRBExp2Fixed.prbExp2Fixed(x_192x64);
    }

    function expFixed(uint256 x) external pure returns (uint256) {
        if (x >= 133_084258667509499441) {
            revert("PRBMath_UD60x18_Exp_InputTooBig");
        }
        unchecked {
            uint256 doubleUnitProduct = x * 1_442695040888963407;
            return PRBExp2Fixed.prbExp2Fixed(((doubleUnitProduct / 1e18) << 64) / 1e18);
        }
    }

    function log2UD60x18(uint256 x) external pure returns (uint256) {
        return unwrap(log2(wrap(x)));
    }

    function lnUD60x18(uint256 x) external pure returns (uint256) {
        return unwrap(ln(wrap(x)));
    }
}
