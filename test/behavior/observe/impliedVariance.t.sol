// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {IObserver} from "@type-interfaces/sys/IObserver.sol";
import {PremiaLabsRef, PREMIA_LABS_IV_PRECISION, IPremiaLabsImpliedVariance, ImpliedVarianceParametersOnPremiumLabs, ImpliedVarianceParameters} from "@premia-labs-integration/base/PremiumLabsImpliedVarianceUtils.sol";
import {NULL_IMPLIED_VARIANCE} from "@type-interfaces/Variance/IImpliedVariance.sol";
import { UD60x18 ,ud, isZero} from "@prb/math/UD60x18.sol";

contract impliedVarianceTest is BaseTest {
    // TODO: This is from now defaulting to 1 day, 24 hours is 86400 seconds, but we need the actual long term equivalent of premia test
    uint256 constant LONG_TERM_WINDOW = 86400;
   function setUp() public override {
	super.setUp();
	deployCodeTo(underlying, compilePlank("src/utils/Token/Transfer.plk"));
	deployCodeTo(numeraire, compilePlank("src/utils/Token/Transfer.plk"));

 }

   
   function ForFixedWindowLenAndAnyAdmissibleTickSrikeObserveImpliedVariance(Context memory ctx)
       external
       FullContext(ctx)
       InitializedMarket(ctx)
       FixedWindow(ctx, LONG_TERM_WINDOW)
   {
       ctx = genTickStrike(ctx);
       // TODO: This is tmp to check is gen a valid tickStrike
       console2.log("i_k = ", ctx.args.tickStrike);
       ctx = shock(ctx);
       uint256 expirationWindowData = IObserver(ctx.controlContext.observer).windowDelta(IWindow.WindowDeltaType.Seconds);
       ImpliedVarianceParameters memory iv_params = ImpliedVarianceParametersOnPremiumLabs();
       IObserver(ctx.controlContext.observer).inputImpliedVariance(iv_params);
       // TODO: This is tmp to check FixedWindow modifier is statefully setting the right window value
       console2.log("W = ", expirationWindowData);

       // TODO: This is a tmp artifact to sync 
       (UD60x18 observedImpliedVariance, bytes32 impliedVarianceId) = IObserver(ctx.controlContext.observer).readImpliedVariance
       (
	ctx.args.tickStrike,
        expirationWindowData									               );
       int24 currentTick = IObserver(ctx.io).read_tick();
       (bool matches,UD60x18 spotUDx6018, UD60x18 strikeUD60x18, UD60x18 expirationUD60x18) = fetchPremiaLabsLongTerm(ctx,impliedVarianceId, currentTick);
       address asset = IEnv(ctx.io).asset();
       (IPremiaLabsImpliedVariance premiaLabsRef, address tmpCaller) = PremiaLabsRef();
       address[] memory tmpRelayersList = new address[](1);
       tmpRelayersList[0] = address(this);
       vm.store(address(premiaLabsRef), keccak256('solidstate.contracts.storage.Ownable'), bytes32(uint256(uint160(tmpRelayersList[0]))));
       
       premiaLabsRef.addWhitelistedRelayers(tmpRelayersList);
       if ((isZero(spotUDx6018)) || (isZero(strikeUD60x18)) || (isZero(expirationUD60x18))) {
	   vm.expectRevert();
       }

       // NOTE: These are artifacts to have the oracle/ref synced
        address[] memory tokens = new address[](1);
        bytes32[] memory tauHex = new bytes32[](1);
        bytes32[] memory thetaHex = new bytes32[](1);
        bytes32[] memory psiHex = new bytes32[](1);
        bytes32[] memory rhoHex = new bytes32[](1);
       tokens[0] = asset;
       tauHex[0] = iv_params.timeParameter;
       thetaHex[0] = iv_params.parameterTwo;
       psiHex[0] = iv_params.parameterThree;
       rhoHex[0] = iv_params.correlationParameter;
       
       premiaLabsRef.updateParams(tokens, tauHex, thetaHex, psiHex, rhoHex, ud(0.01e18));
       UD60x18 premiaLabsExpectedImpliedVariance = premiaLabsRef.getVolatility(
										       asset,
										       spotUDx6018,
										       strikeUD60x18,
										       expirationUD60x18
       );
       
       /* if (matches) { */
       /* 	   assertApproxEqAbs(UD60x18.unwrap(premiaLabsExpectedImpliedVariance),UD60x18.unwrap(observedImpliedVariance),PREMIA_LABS_IV_PRECISION); */
       /* } */

       /* if (ctx.shock.prevTick == int24(0)) { */
       /* 	   assertEq(UD60x18.unwrap(observedImpliedVariance), NULL_IMPLIED_VARIANCE); */
       /* } */
       assertGt(UD60x18.unwrap(observedImpliedVariance), NULL_IMPLIED_VARIANCE);
       // TODO: Before uncommenting. tick -> UD60x18 mapping must be fixed
       /* else { */
       /* 	   assertGt(UD60x18.unwrap(observedImpliedVariance), NULL_IMPLIED_VARIANCE); */
       /* 	   assertEq(UD60x18.unwrap(premiaLabsExpectedImpliedVariance), UD60x18.unwrap(observedImpliedVariance)); */
       /* } */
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
       returns (bool matches,UD60x18 spotUDx6018, UD60x18 strikeUD60x18, UD60x18 expirationUD60x18) {
       (int24 impliedVarianceStrike, uint256 impliedVarianceWindowLen) = IObserver(ctx.controlContext.observer).impliedVarianceArgs(impliedVarianceId);
       
       (spotUDx6018,strikeUD60x18,expirationUD60x18) = (toUDx6018FromTick(currentTick),toUDx6018FromTick(impliedVarianceStrike),toUDx6018FromWindowLen(impliedVarianceWindowLen));
       (UD60x18 toCompareSpotUDx6018, UD60x18 toCompareStrikeUD60x18, UD60x18 toCompareExpirationUD60x18) = (ud(2800e18), ud(7000e18), ud(0.5e18));
       matches = ((UD60x18.unwrap(spotUDx6018) == UD60x18.unwrap(toCompareSpotUDx6018)) && (UD60x18.unwrap(strikeUD60x18) == UD60x18.unwrap(toCompareStrikeUD60x18)) && (UD60x18.unwrap(expirationUD60x18) == UD60x18.unwrap(toCompareExpirationUD60x18)));
   }

   function toUDx6018FromWindowLen(uint256 T) internal returns(UD60x18){
       return ud (T);
   }

   // \(i (p) = \lfloor \log_{\sqrt{1.0001}} \, \sqrt{p} \rfloor\)
   // \(\sqrt{p} = \sqrt{1.0001}^{i(p)}\)
   
   function toUDx6018FromTick (int24 tick) internal pure returns(UD60x18){
       uint160 sqrtPriceFromTick = TickMath.getSqrtPriceAtTick(tick);
       uint256 priceFromSqrtPrice = _sqrtPriceToPrice(sqrtPriceFromTick);
       return ud(priceFromSqrtPrice);
   }
   
    function _sqrtPriceToPrice(uint160 sqrtPriceX96) internal pure returns (uint256) {
        uint256 sqrtPrice = uint256(sqrtPriceX96);
	return FullMath.mulDiv(sqrtPrice, sqrtPrice, 1 << 96);
    }

}
