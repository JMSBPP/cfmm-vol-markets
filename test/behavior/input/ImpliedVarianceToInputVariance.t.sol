// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {IObserver} from "@type-interfaces/sys/IObserver.sol";
import {ICommander} from "@type-interfaces/sys/ICommander.sol";
import {IFixedVarianceLeg} from "@type-interfaces/Variance/IFixedVarianceLeg.sol";
import {PremiaLabsIntegrationBase} from "@premia-labs-integration/base/PremiaLabsIntegrationBase.sol";
import {ImpliedVarianceParametersOnPremiumLabs} from "@premia-labs-integration/base/PremiumLabsImpliedVarianceUtils.sol";

import {Test} from "forge-std/Test.sol";

contract ImpliedVarianceToInputVarianceTest is BaseTest, PremiaLabsIntegrationBase {

    function setUp () public override {
	super.setUp();
	deployCodeTo(underlying, compilePlank("src/utils/Token/Transfer.plk"));
	deployCodeTo(numeraire, compilePlank("src/utils/Token/Transfer.plk"));
    }
    
    function FixedLegWithInputVarianceAsImpliedVariance(Context memory ctx)
	external
       FullContext(ctx)
       InitializedMarket(ctx)
       FixedWindow(ctx, ONE_DAY_WINDOW)
       FixedImpliedVarianceParams(ctx, ImpliedVarianceParametersOnPremiumLabs())
    {
	    ctx = genTickStrike(ctx);
	    ctx = shock(ctx);
	    uint256 expirationWindowData = IObserver(ctx.controlContext.observer).windowDelta(IWindow.WindowDeltaType.Seconds);
            (UD60x18 observedImpliedVariance, bytes32 impliedVarianceId) = IObserver(ctx.controlContext.observer).readImpliedVariance(ctx.args.tickStrike,expirationWindowData);
	    vm.expectEmit(false, false, false, true, ctx.controlContext.commander);
	    emit IFixedVarianceLeg.FixedLegVariance(observedImpliedVariance,expirationWindowData);
	    ICommander(ctx.controlContext.commander).inputVariance(observedImpliedVariance, expirationWindowData);
    }
	
    function test__fuzz__FixedLegWithInputVarianceAsImpliedVariance (FuzzInputsCommon memory args) external {
        Context memory ctx = globalContext;
	ctx = setMarket(args);
	test(
	     this.FixedLegWithInputVarianceAsImpliedVariance,
	     ctx
	);
    }
}
