// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {IObserver} from "@type-interfaces/sys/IObserver.sol";
import {PremiaLabsRef, PREMIA_LABS_IV_PRECISION, IPremiaLabsImpliedVariance, ImpliedVarianceParametersOnPremiumLabs, ImpliedVarianceParameters} from "@premia-labs-integration/base/PremiumLabsImpliedVarianceUtils.sol";

import {PremiaLabsIntegrationBase} from "@premia-labs-integration/base/PremiaLabsIntegrationBase.sol";
import {NULL_IMPLIED_VARIANCE} from "@type-interfaces/Variance/IImpliedVariance.sol";
import { UD60x18 ,ud, isZero} from "@prb/math/UD60x18.sol";

uint256 constant PREMIA_LABS_ONE_YEAR_SECONDS = 365 days;

contract impliedVarianceTest is BaseTest, PremiaLabsIntegrationBase {

   function setUp() public override {
	super.setUp();
	deployCodeTo(underlying, compilePlank("src/utils/Token/Transfer.plk"));
	deployCodeTo(numeraire, compilePlank("src/utils/Token/Transfer.plk"));

 }

   
   function ForFixedWindowLenAndAnyAdmissibleTickSrikeObserveImpliedVariance(Context memory ctx)
       external
       FullContext(ctx)
       InitializedMarket(ctx)
       FixedWindow(ctx, ONE_DAY_WINDOW)
       FixedImpliedVarianceParams(ctx, ImpliedVarianceParametersOnPremiumLabs())
   {
       ctx = genTickStrike(ctx);
       ctx = shock(ctx);
       uint256 expirationWindowData = IObserver(ctx.controlContext.observer).windowDelta(IWindow.WindowDeltaType.Seconds);
       // TODO: This is a tmp artifact to sync 
       (UD60x18 observedImpliedVariance, bytes32 impliedVarianceId) = IObserver(ctx.controlContext.observer).readImpliedVariance
       (
	ctx.args.tickStrike,
        expirationWindowData									               );
       int24 currentTick = IObserver(ctx.io).read_tick();
       (UD60x18 spotUDx6018, UD60x18 strikeUD60x18, UD60x18 expirationUD60x18) = fetchPremiaLabsInputs(ctx,impliedVarianceId, currentTick);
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
       tauHex[0] = ImpliedVarianceParametersOnPremiumLabs().timeParameter;
       thetaHex[0] = ImpliedVarianceParametersOnPremiumLabs().parameterTwo;
       psiHex[0] = ImpliedVarianceParametersOnPremiumLabs().parameterThree;
       rhoHex[0] = ImpliedVarianceParametersOnPremiumLabs().correlationParameter;
       
       premiaLabsRef.updateParams(tokens, tauHex, thetaHex, psiHex, rhoHex, ud(0.01e18));
       UD60x18 premiaLabsExpectedImpliedVariance = premiaLabsRef.getVolatility(
										       asset,
										       spotUDx6018,
										       strikeUD60x18,
										       expirationUD60x18
       );
       
       // The observer's pipeline is a ROUND TRIP, so the returned word is the raw
       // Premia volatility, not an LN-scaled one:
       //   ImpliedVarianceFromProtocol:      val = VarianceValueFromPriceVariancePoints(raw)  // div LN
       //   ImpliedVarianceToPriceVariancePoints: pts = mulUD60x18(val, LN)                   // mul LN
       // The legs are inverse and cancel. Compare against the raw quote.
       //
       // Tolerance 1 wei: div-then-mul floors twice, and the residual is bounded by
       // LN_10001 / 1e18 = 9.9995e-5 < 1 word unit, so the result is v or v-1.
       assertGt(UD60x18.unwrap(observedImpliedVariance), NULL_IMPLIED_VARIANCE);
       assertApproxEqAbs(
	   UD60x18.unwrap(premiaLabsExpectedImpliedVariance),
	   UD60x18.unwrap(observedImpliedVariance),
	   1
       );
   }

   
   function test__fuzz__ForFixedWindowLenAndAnyAdmissibleTickSrikeObserveImpliedVariance(FuzzInputsCommon memory args) external {
       	Context memory ctx = globalContext;
	ctx = setMarket(args);
	test(
	     this.ForFixedWindowLenAndAnyAdmissibleTickSrikeObserveImpliedVariance,
	     ctx
	);
  }

   function fetchPremiaLabsInputs(Context memory ctx,bytes32 impliedVarianceId, int24 currentTick)
       internal
       returns (UD60x18 spotUDx6018, UD60x18 strikeUD60x18, UD60x18 expirationUD60x18) {
       (int24 impliedVarianceStrike, uint256 impliedVarianceWindowLen) = IObserver(ctx.controlContext.observer).impliedVarianceArgs(impliedVarianceId);
       
       (spotUDx6018,strikeUD60x18,expirationUD60x18) = (toUDx6018FromTick(currentTick),toUDx6018FromTick(impliedVarianceStrike),toUDx6018FromWindowLen(impliedVarianceWindowLen));
   }

   // Plank reference for window length -> Premia time-to-maturity:
   //   PremiaLabsConsumer.plk  fromWindowToPremiaTimeToMaturity(W)
   //     = divUD60x18(fromUintToUD60x18(WindowLen(W)), fromUintToUD60x18(31536000))
   //
   // \(\tau = \lfloor T_{s} \cdot 10^{18} / 31536000 \rfloor\)  (years, UD60x18 word)
   //
   // Premia's getVolatility takes timeToMaturity in YEARS (IVolatilityOracle.sol:59);
   // its own callers do ud((maturity - now) * WAD) / ud(ONE_YEAR * WAD), ONE_YEAR = 365 days.
   // PRB `div` is mulDiv(x, 1e18, y), identical to Plank's divUD60x18.
   function toUDx6018FromWindowLen(uint256 T) internal pure returns(UD60x18){
       return ud(T * UD60X18_BASE).div(ud(PREMIA_LABS_ONE_YEAR_SECONDS * UD60X18_BASE));
   }

   // Plank reference for tick -> Price:
   //   Tick.plk       PriceFromTick(T)    = PriceFromSqrtPrice(sqrtPriceFromTick(T))
   //   SqrtPrice.plk  PriceFromSqrtPrice(s) = mulDiv(mulDiv(s, s, Q96), BASE, Q96)
   //
   // \(i (p) = \lfloor \log_{\sqrt{1.0001}} \, \sqrt{p} \rfloor\)
   // \(s = \sqrt{1.0001}^{\,i(p)} \cdot 2^{96}\)
   // \(p_{\text{UD60x18}} = \big\lfloor \lfloor s^{2}/2^{96} \rfloor \cdot 10^{18} / 2^{96} \big\rfloor \)
   //
   // NOTE: two floors, and the result is ALREADY a UD60x18 word (p·1e18). Do not
   // pass it through `ud`, which would apply the 1e18 scale a second time.
   function toUDx6018FromTick (int24 tick) internal pure returns(UD60x18){
       uint160 sqrtPriceX96 = TickMath.getSqrtPriceAtTick(tick);
       return UD60x18.wrap(_sqrtPriceToPrice(sqrtPriceX96));
   }

   // s²/2^96 is the Q96-scaled price word; rescale it to a true UD60x18 (p·1e18).
   // At tick 0 (s = 2^96) this is BASE. Both mulDivs must be 512-bit: near the tick
   // limits s² and (s²/2^96)·1e18 each exceed 256 bits.
    function _sqrtPriceToPrice(uint160 sqrtPriceX96) internal pure returns (uint256) {
        uint256 s = uint256(sqrtPriceX96);
	return FullMath.mulDiv(FullMath.mulDiv(s, s, Q96), UD60X18_BASE, Q96);
    }

}
