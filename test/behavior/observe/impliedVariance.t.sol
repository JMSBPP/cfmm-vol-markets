// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import { UD60x18 ,ud } from "@prb/math/UD60x18.sol";

contract impliedVarianceTest is BaseTest {
   function setUp() public override {
	super.setUp();
    }

   
   function ForFixedWindowLenAndAnyAdmissibleTickSrikeObserveImpliedVariance(Context memory ctx)
       external
       FullContext(ctx)
       InitializedMarket(ctx)
       FixedWindow(ctx, LONG_TERM_WINDOW)
   {
       ctx = genTickSrike(ctx);
       ctx = shock(ctx);
       (UD60x18 observedImpliedVariance, bytes32 impliedVarianceId) = IObserver(ctx.controlContext.observer).readImpliedVariance
       (
	ctx.args.tickStrike,
	ctx.args.windowLen									               );
       int24 currentTick = IObserver(ctx.io).read_tick();
       (bool matches,UD60x18 spotUDx6018, UD60x18 strikeUD60x18, UD60x18 expirationUD60x18) = fetchPremiaLabsLongTerm(impliedVarianceId, currentTick);
       address asset = IEnv(ctx.io).asset();
       if (matches) {
	   UD60x18 premiaLabsExpectedImpliedVolatility = PremiaLabsRef().getVolatility(
										       asset,
										       spotUDx6018,
										       strikeUD60x18,
										       expirationUD60x18
	   );
	   assertApproxEqAbs(UD60x18.unwrap(premiaLabsExpectedImpliedVolatility),UD60x18.unwrap(observedImpliedVariance),PREMIUM_LABS_IV_PRECISION);
       }
       assertGt(UD60x18.unwrap(observedImpliedVariance), NULL_IMPLIED_VARIANCE);
   }

   
   function test__fuzz__ForFixedWindowLenAndAnyAdmissibleTickSrikeObserveImpliedVariance(FuzzInputsCommon memory args) external {
       	Context memory ctx = globalContext;
	ctx = setMarket(args);
	test(
	     this.ForFixedWindowLenAndAnyAdmissibleTickSrikeObserveImpliedVariance,
	     ctx
	);
  }

}
