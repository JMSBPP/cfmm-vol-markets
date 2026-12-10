// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {Context} from "@cfmm-vol-markets/BaseTest.t.sol";

import {ImpliedVarianceParameters} from "@premia-labs-integration/base/PremiumLabsImpliedVarianceUtils.sol";

import {IObserver} from "@type-interfaces/sys/IObserver.sol";

contract PremiaLabsIntegrationBase {
    modifier FixedImpliedVarianceParams(Context memory ctx, ImpliedVarianceParameters memory iv_params) {
       IObserver(ctx.controlContext.observer).inputImpliedVariance(iv_params);

	_;
    }

}
