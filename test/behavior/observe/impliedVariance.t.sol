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

    // Plank `Q96` (src/utils/numerics/Q64x96.plk) and `BASE` (src/utils/numerics/UD60x18.plk).
    uint256 constant Q96 = 1 << 96;
    uint256 constant UD60X18_BASE = 1e18;

    // Plank `LN_10001_UD60x18()` (src/utils/numerics/UD60x18.plk).
    // Single power, NOT squared: Premia `getVolatility` returns an annualized
    // VOLATILITY (`(w / timeToMaturity).sqrt()`), which is linear in the
    // log-return gamma = delta_i * ln(1.0001). The squared factor belongs to a
    // VARIANCE (the realized u88 leg).
    uint256 constant LN_10001 = 99_995_000_333_302;

    // Smallest tick whose price is still representable as a NON-ZERO UD60x18 word.
    //   floor(1.0001^t * 1e18) >= 1  <=>  t >= -ln(1e18)/ln(1.0001) = -414486.04
    // Verified empirically against the Premia reference: -414487 -> word 0,
    // -414486 -> word 1. Below this, Premia reverts VolatilityOracle__StrikeIsZero
    // and the observer surfaces FailedToQueryImpliedVarianceOnPremia. Both Plank
    // and the Solidity helper agree on the underflow; it is a genuine UD60x18
    // representability limit, not a conversion bug.
    int24 constant MIN_PRICE_REPRESENTABLE_TICK = -414486;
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
       // Restrict to strikes the UD60x18 -> Premia pipeline can represent. Kept
       // local to this test: `genTickStrike` spans the full usable tick range,
       // which is wider than a non-zero UD60x18 price.
       int24 lo = usableMin(int24(ctx.args.tickSpacing));
       if (lo < MIN_PRICE_REPRESENTABLE_TICK) {
	   lo = MIN_PRICE_REPRESENTABLE_TICK;
       }
       ctx.args.tickStrike = int24(bound(int256(ctx.args.tickStrike), int256(lo), int256(usableMax(int24(ctx.args.tickSpacing)))));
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

   function fetchPremiaLabsLongTerm(Context memory ctx,bytes32 impliedVarianceId, int24 currentTick)
       internal
       returns (bool matches,UD60x18 spotUDx6018, UD60x18 strikeUD60x18, UD60x18 expirationUD60x18) {
       (int24 impliedVarianceStrike, uint256 impliedVarianceWindowLen) = IObserver(ctx.controlContext.observer).impliedVarianceArgs(impliedVarianceId);
       
       (spotUDx6018,strikeUD60x18,expirationUD60x18) = (toUDx6018FromTick(currentTick),toUDx6018FromTick(impliedVarianceStrike),toUDx6018FromWindowLen(impliedVarianceWindowLen));
       (UD60x18 toCompareSpotUDx6018, UD60x18 toCompareStrikeUD60x18, UD60x18 toCompareExpirationUD60x18) = (ud(2800e18), ud(7000e18), ud(0.5e18));
       matches = ((UD60x18.unwrap(spotUDx6018) == UD60x18.unwrap(toCompareSpotUDx6018)) && (UD60x18.unwrap(strikeUD60x18) == UD60x18.unwrap(toCompareStrikeUD60x18)) && (UD60x18.unwrap(expirationUD60x18) == UD60x18.unwrap(toCompareExpirationUD60x18)));
   }

   // Mirrors Plank `fromWindowToPremiaTimeToMaturity` (PremiaLabsConsumer.plk):
   //   fromUintToUD60x18(WindowLenOnWindow(W))
   // and `fromUintToUD60x18(n) = n * BASE` (UD60x18.plk:17-23) — it SCALES by 1e18.
   // PRB's `ud(x)` only WRAPS x (Casting.sol:82), so `ud(T)` would leave the raw
   // seconds word and represent T * 1e-18. Scale explicitly.
   function toUDx6018FromWindowLen(uint256 T) internal pure returns(UD60x18){
       return ud(T * UD60X18_BASE);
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
