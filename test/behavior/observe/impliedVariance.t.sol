// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {IObserver} from "@type-interfaces/sys/IObserver.sol";
import {PremiaLabsRef, PREMIA_LABS_IV_PRECISION} from "@premia-labs-integration/base/PremiumLabsImpliedVarianceUtils.sol";
import {NULL_IMPLIED_VARIANCE} from "@type-interfaces/Variance/IImpliedVariance.sol";
import { UD60x18 ,ud } from "@prb/math/UD60x18.sol";

contract impliedVarianceTest is BaseTest {
   uint256 constant LONG_TERM_WINDOW = 0;
   function setUp() public override {
	super.setUp();
    }

   
   function ForFixedWindowLenAndAnyAdmissibleTickSrikeObserveImpliedVariance(Context memory ctx)
       external
       FullContext(ctx)
       InitializedMarket(ctx)
       FixedWindow(ctx, LONG_TERM_WINDOW)
   {
       ctx = genTickStrike(ctx);
       ctx = shock(ctx);
       uint256 expirationWindowData = IObserver(ctx.controlContext.observer).windowDelta(IWindow.WindowDeltaType.Seconds);
       (UD60x18 observedImpliedVariance, bytes32 impliedVarianceId) = IObserver(ctx.controlContext.observer).readImpliedVariance
       (
	ctx.args.tickStrike,
        expirationWindowData									               );
       int24 currentTick = IObserver(ctx.io).read_tick();
       (bool matches,UD60x18 spotUDx6018, UD60x18 strikeUD60x18, UD60x18 expirationUD60x18) = fetchPremiaLabsLongTerm(ctx,impliedVarianceId, currentTick);
       address asset = IEnv(ctx.io).asset();
       if (matches) {
	   UD60x18 premiaLabsExpectedImpliedVolatility = PremiaLabsRef().getVolatility(
										       asset,
										       spotUDx6018,
										       strikeUD60x18,
										       expirationUD60x18
	   );
	   assertApproxEqAbs(UD60x18.unwrap(premiaLabsExpectedImpliedVolatility),UD60x18.unwrap(observedImpliedVariance),PREMIA_LABS_IV_PRECISION);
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

   function fetchPremiaLabsLongTerm(Context memory ctx,bytes32 impliedVarianceId, int24 currentTick)
       internal
       returns(bool matches,UD60x18 spotUDx6018, UD60x18 strikeUD60x18, UD60x18 expirationUD60x18) {
       (int24 impliedVarianceStrike, uint256 impliedVarianceWindowLen) = IObserver(ctx.controlContext.observer).impliedVarianceArgs(impliedVarianceId);
       (spotUDx6018,strikeUD60x18,expirationUD60x18) = (toUDx6018FromTick(currentTick),toUDx6018FromTick(impliedVarianceStrike),toUDx6018FromWindowLen(impliedVarianceWindowLen));
       (UD60x18 toCompareSpotUDx6018, UD60x18 toCompareStrikeUD60x18, UD60x18 toCompareExpirationUD60x18) = (ud(2800e18), ud(7000e18), ud(0.5e18));
       matches = ((UD60x18.unwrap(spotUDx6018) == UD60x18.unwrap(toCompareSpotUDx6018)) && (UD60x18.unwrap(strikeUD60x18) == UD60x18.unwrap(toCompareStrikeUD60x18)) && (UD60x18.unwrap(expirationUD60x18) == UD60x18.unwrap(toCompareExpirationUD60x18)));
   }

   function toUDx6018FromWindowLen(uint256) internal returns(UD60x18){}
   function toUDx6018FromTick (int24 tick) internal pure returns(UD60x18){}

}
