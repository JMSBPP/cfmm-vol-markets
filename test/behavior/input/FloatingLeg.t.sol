// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;


import "@cfmm-vol-markets/BaseTest.t.sol";
import {PremiaLabsIntegrationBase} from "@premia-labs-integration/base/PremiaLabsIntegrationBase.sol";
import {ImpliedVarianceParametersOnPremiumLabs} from "@premia-labs-integration/base/PremiumLabsImpliedVarianceUtils.sol";
import {IFloatingVarianceLeg} from "@type-interfaces/Variance/IFloatingVarianceLeg.sol";

contract FloatingLegTest is BaseTest, PremiaLabsIntegrationBase {
    function setUp () public override {
	super.setUp();
	deployCodeTo(underlying, compilePlank("src/utils/Token/Transfer.plk"));
	deployCodeTo(numeraire, compilePlank("src/utils/Token/Transfer.plk"));
    }

    function InputVarianceEmitsImplictFloatingLeg(Context memory ctx)
	external
	FullContext(ctx)
        InitializedMarket(ctx)
        FixedWindow(ctx, ONE_DAY_WINDOW)
    {
	uint256 expirationWindowData = IObserver(ctx.controlContext.observer).windowDelta(IWindow.WindowDeltaType.Seconds);
	vm.expectEmit(false, false, false, true, ctx.controlContext.commander);
	// TODO: It is tmp that it only emits the window len, as once we lock in keys we add more to the event
	emit IFloatingVarianceLeg.FloatingVarianceLeg(expirationWindowData);
	ICommander(ctx.controlContext.commander).inputVariance(LOW_IMPLIED_VARIANCE, expirationWindowData);

    }

    function test__fuzz__InputVarianceEmitsImplictFloatingLeg (FuzzInputsCommon memory args) external {
	Context memory ctx = globalContext;
	ctx = setMarket(args);
	test(
	     this.InputVarianceEmitsImplictFloatingLeg,
	     ctx
	);

    }

    

}
