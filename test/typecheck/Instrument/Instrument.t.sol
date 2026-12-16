// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {TokenId, TokenIdLibrary} from "panoptic-types/TokenId.sol";
import {IBandwidthHarness} from "./Bandwidth.t.sol";
import {usableMin, normTickVal} from "@type-interfaces/cfmm_types/ITick.sol";
import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {LibUniformDistribution} from "@bunni-v2/ldf/LibUniformDistribution.sol";
import {LibGeometricDistribution} from "@bunni-v2/ldf/LibGeometricDistribution.sol";
import {ExpMath} from "@bunni-v2/lib/ExpMath.sol";
import {usableMax} from "@type-interfaces/cfmm_types/ITick.sol";

interface IInstrumentHarness {
    struct Market {
	PoolId marketId;
	address _asset;
    }
    function singleBandwidthInstrument(uint24) external returns(uint256);
    function linearStrikeStripAllocationPolicy(uint24,uint24) external returns(uint256);
    function geometricDensityWithLinearStrikeStripAllocationPolicy(uint24,uint24) external returns(uint256);

    function halfPutsHalfCallsGeometricLinearStrikeStrip(Market memory,uint24,uint24) external returns(uint256);
    
    function lowerTailInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function lowerCoreInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function upperCoreInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function upperTailInstrumentEnsembleBandwidth(uint256) external returns(uint24);

    function lowerTailInstrumentEnsembleAnchorSignal(uint256,uint24) external returns(int24);
    function lowerCoreInstrumentEnsembleAnchorSignal(uint256,uint24) external returns(int24);
    function upperCoreInstrumentEnsembleAnchorSignal(uint256,uint24) external returns(int24);
    function upperTailInstrumentEnsembleAnchorSignal(uint256,uint24) external returns(int24);
    
    function lowerTailInstrumentEnsembleExposureMultiplier(uint256,uint24) external returns(uint256);
    function lowerCoreInstrumentEnsembleExposureMultiplier(uint256,uint24) external returns(uint256);
    function upperCoreInstrumentEnsembleExposureMultiplier(uint256,uint24) external returns(uint256);
    function upperTailInstrumentEnsembleExposureMultilplier(uint256,uint24) external returns(uint256);

    function lowerTailInstrumentEnsemblePutOrCall(uint256) external returns(uint256);
    function lowerCoreInstrumentEnsemblePutOrCall(uint256) external returns(uint256);
    function upperCoreInstrumentEnsemblePutOrCall(uint256) external returns(uint256);
    function upperTailInstrumentEnsemblePutOrCall(uint256) external returns(uint256);
    
}

interface IGeometricLiquidityDensity {
    function liquidityDensityX96(int24 roundedTick, int24 tickSpacing, int24 minTick, int24 length, uint256 alphaX96) external returns (uint256);
}

function UniformDensity (uint24 bandwidth) pure returns (Float){
    return FloatLib.divide(FloatLib.ONE, FloatLib.toFloat(bandwidth,0));
}
/// @dev Float -> Q64x96 (floor). Reference impl lives in FloatLib.toQ64x96;
/// Plank twin: src/utils/numerics/{Float,Q64x96}.plk.
function FloatToQ64x96(Float x) pure returns (uint256) {
    return FloatLib.toQ64x96(x);
}

/// @dev Exact Q64x96 uniform density: floor(2^96 / b). Bit-exact twin of bunni's
/// LibUniformDistribution (Q96 / length). Use this where exact equality is required;
/// UniformDensity (Float, 21-digit mantissa) is only accurate to ~1e-20 relative.
function UniformDensityX96(uint24 bandwidth) pure returns (uint256) {
    return (uint256(1) << 96) / uint256(bandwidth);
}


function Xi(uint24 tickSpacing) pure returns (Float) {
    Float base = FloatLib.toFloat(10001, 4);

    Float inverseSqrtBase = FloatLib.divide(
        FloatLib.ONE,
        FloatLib.pow(base, FloatLib.HALF)
    );

    return FloatLib.powUint(
        inverseSqrtBase,
        uint256(tickSpacing)
    );
}

function XiQ64x96(uint24 tickSpacing)
    pure
    returns (uint256)
{
    return FloatLib.toQ64x96(Xi(tickSpacing));
}     
// TODO: This needs the same testing as above buyt for the corresponding geometric density bunniy lib
// note taht we need a mapping from Xi FLoat to alphaX96
function GeometricDensity(
    int24 strike,
    uint24 tickSpacing,
    uint24 bandwidth
) pure returns (Float) {
    int24 spacing = int24(tickSpacing);
    int24 minTick = usableMin(spacing);

    int256 x = (int256(strike) - int256(minTick))/ int256(spacing);

    require(x >= 0 && x < int256(uint256(bandwidth)));

    Float _Xi = Xi(tickSpacing);

    Float num = FloatLib.powUint( _Xi, uint256(x));

    Float XiPowIota = FloatLib.powUint(_Xi,uint256(bandwidth));

    Float dem1 = FloatLib.minus(
        FloatLib.ONE,
        XiPowIota
    );

    Float dem2 = FloatLib.minus(
        FloatLib.ONE,
        _Xi
    );

    return FloatLib.divide(
        num,
        FloatLib.divide(dem1, dem2)
    );
}

contract InstrumentTest is BaseTest {
    using TokenIdLibrary for TokenId;
    address bandwidthHarness = makeAddr("cfmm-vol-markets.bandwidthHarness");
    address panopticInstrumentHarness = makeAddr("cfmm-vol-markets.panopticInstrumentHarness");
    address geometricDensityRef = makeAddr("cfmm_vol_markets.geometricDensityReference");

    
    function setUp() public override{
	super.setUp();
	deployCodeTo(bandwidthHarness, compilePlank("test/harness/Instrument/BandwidthHarness.plk"));
	deployCodeTo(panopticInstrumentHarness, compilePlank("test/harness/Instrument/InstrumentHarness.plk"));

	/* deployCodeTo(geometricDensityRef, vm.parseBytes(vm.readFile(".bytecode/bunni-v2/GeometricLDF.bytecode"))); */
	
    }
    
    function SingleBandwidthUniformInstrumentOnPanoptic(Context memory ctx)
	external
	FullContext(ctx)
    {
	TokenId panopticInstrumentRef;
	uint256 actuatorIdx = 0;
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();

	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	uint256 panopticInstrument = IInstrumentHarness(panopticInstrumentHarness).singleBandwidthInstrument(resUniformBandwidth);

	do {
	    int24 resUniformBandwidthOnRef = int24(int16(int24(resUniformBandwidth)) & 0xfff);
	    panopticInstrumentRef = panopticInstrumentRef.addWidth(int24(resUniformBandwidthOnRef),actuatorIdx);
	    assertEq(panopticInstrumentRef.width(actuatorIdx), int24(resUniformBandwidth));
	    
	    if (actuatorIdx == 0) {
		assertEq(panopticInstrumentRef.width(actuatorIdx), int24(IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsembleBandwidth(panopticInstrument)));
	    }

	    if (actuatorIdx == 1) {
		assertEq(panopticInstrumentRef.width(actuatorIdx), int24(IInstrumentHarness(panopticInstrumentHarness).lowerCoreInstrumentEnsembleBandwidth(panopticInstrument)));

	    }

	    if (actuatorIdx == 2) {
	       assertEq(panopticInstrumentRef.width(actuatorIdx), int24(IInstrumentHarness(panopticInstrumentHarness).upperCoreInstrumentEnsembleBandwidth(panopticInstrument)));

	    }

	    if (actuatorIdx == 3) {
	      assertEq(panopticInstrumentRef.width(actuatorIdx), int24(IInstrumentHarness(panopticInstrumentHarness).upperTailInstrumentEnsembleBandwidth(panopticInstrument)));
	    }
	    
	    actuatorIdx++;
	} while(actuatorIdx<=3);
	assertEq(TokenId.unwrap(panopticInstrumentRef),panopticInstrument);
    }

    function test__fuzz__SingleBandwidthUniformInstrumentOnPanoptic(FuzzInputsCommon memory args) external {
         Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.SingleBandwidthUniformInstrumentOnPanoptic,
	      ctx
	 );
    }

    function LinearStrikeStripOverEnsembleActuatorsIndexWithSingleBandwidthUniformOnPanoptic(Context memory ctx) external FullContext(ctx) {
	TokenId panopticInstrumentRef;
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	uint256 actuatorIdx = 0;
	uint256 panopticInstrument = IInstrumentHarness(panopticInstrumentHarness).linearStrikeStripAllocationPolicy(resUniformBandwidth, tickSpacing);
	do {
	    int24 resUniformBandwidthOnRef = int24(int16(int24(resUniformBandwidth)) & 0xfff);
	    panopticInstrumentRef = panopticInstrumentRef.addWidth(int24(resUniformBandwidthOnRef),actuatorIdx);

	    int24 strikeOnActuator = normTickVal(usableMin(int24(tickSpacing)) + int24(int24(tickSpacing)*int24(uint24(actuatorIdx + 1))), tickSpacing);

	    panopticInstrumentRef = panopticInstrumentRef.addStrike(strikeOnActuator,actuatorIdx);
	    assertEq(strikeOnActuator, panopticInstrumentRef.strike(actuatorIdx));
	   if (actuatorIdx == 0) {
	       int24 expectedActuatorStrike = panopticInstrumentRef.strike(actuatorIdx);
	       assertEq(expectedActuatorStrike,IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsembleAnchorSignal(panopticInstrument, tickSpacing));
	    }

	    if (actuatorIdx == 1) {
		assertEq(panopticInstrumentRef.strike(actuatorIdx), IInstrumentHarness(panopticInstrumentHarness).lowerCoreInstrumentEnsembleAnchorSignal(panopticInstrument,tickSpacing));

	    }

	    if (actuatorIdx == 2) {
		assertEq(panopticInstrumentRef.strike(actuatorIdx), IInstrumentHarness(panopticInstrumentHarness).upperCoreInstrumentEnsembleAnchorSignal(panopticInstrument,tickSpacing));

	    }

	    if (actuatorIdx == 3) {
		assertEq(panopticInstrumentRef.strike(actuatorIdx), IInstrumentHarness(panopticInstrumentHarness).upperTailInstrumentEnsembleAnchorSignal(panopticInstrument, tickSpacing));
	    }

	    actuatorIdx++;
       } while(actuatorIdx<=3);
	assertEq(TokenId.unwrap(panopticInstrumentRef),panopticInstrument);

    }

    function test__fuzz__LinearStrikeStripOverEnsembleActuatorsIndexWithSingleBandwidthUniformOnPanoptic
	(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.LinearStrikeStripOverEnsembleActuatorsIndexWithSingleBandwidthUniformOnPanoptic,
	      ctx
	 );
    }

    function GeometricDensityDerivedExposureMultiplierAsOptionRatioOnPanopticWithLinearStrikeStripAllocationPolicy(Context memory ctx) external FullContext(ctx) {
	TokenId panopticInstrumentRef;
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	uint24 resUniformBandwidth =
	    IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	uint256 actuatorIdx = 0;
	uint256 panopticInstrument = IInstrumentHarness(panopticInstrumentHarness).geometricDensityWithLinearStrikeStripAllocationPolicy(resUniformBandwidth, tickSpacing);
	 do {
	    int24 resUniformBandwidthOnRef = int24(int16(int24(resUniformBandwidth)) & 0xfff);
	    panopticInstrumentRef = panopticInstrumentRef.addWidth(int24(resUniformBandwidthOnRef),actuatorIdx);

	    int24 strikeOnActuator = normTickVal(
						 usableMin(int24(tickSpacing))
						 +
						 int24(tickSpacing)*
						 int24(uint24(actuatorIdx + 1)),
						  tickSpacing
	    );

	    
	    panopticInstrumentRef = panopticInstrumentRef.addStrike(strikeOnActuator,actuatorIdx);
	    Float geomDensityFloat = GeometricDensity(strikeOnActuator, tickSpacing, resUniformBandwidth);
	    Float uniformDensity = UniformDensity(uint24(resUniformBandwidthOnRef));
	    Float rawActuatorExposureMultiplier = FloatLib.divide(geomDensityFloat,uniformDensity);
	    uint256 actuatorExposureMultiplier = FloatLib.toUInt(rawActuatorExposureMultiplier,0);

	    actuatorExposureMultiplier =  uint256(actuatorExposureMultiplier & 0x7F);
	    panopticInstrumentRef = panopticInstrumentRef.addOptionRatio(actuatorExposureMultiplier,actuatorIdx);
	    uint256 expectedExposureMultiplier = panopticInstrumentRef.optionRatio(actuatorIdx);
	    if (actuatorIdx == 0) {
		uint256 resExposureMultiplier = IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsembleExposureMultiplier(panopticInstrument,tickSpacing);
		assertEq(expectedExposureMultiplier, resExposureMultiplier);
	    }

	    if (actuatorIdx == 1) {
		uint256 resExposureMultiplier = IInstrumentHarness(panopticInstrumentHarness).lowerCoreInstrumentEnsembleExposureMultiplier(panopticInstrument,tickSpacing);
		assertEq(resExposureMultiplier,expectedExposureMultiplier);
	    }

	    if (actuatorIdx == 2) {
	        uint256 resExposureMultiplier = IInstrumentHarness(panopticInstrumentHarness).upperCoreInstrumentEnsembleExposureMultiplier(panopticInstrument,tickSpacing);
		assertEq(resExposureMultiplier,expectedExposureMultiplier);
	    }
	    if (actuatorIdx == 3) {
		uint256 resExposureMultiplier = IInstrumentHarness(panopticInstrumentHarness).upperTailInstrumentEnsembleExposureMultilplier(panopticInstrument,tickSpacing);
		assertEq(resExposureMultiplier,expectedExposureMultiplier);
	    }
	    
	    actuatorIdx++;

	} while (actuatorIdx<=3);
	 assertEq(TokenId.unwrap(panopticInstrumentRef),panopticInstrument);
    }


    function test__fuzz__GeometricDensityDerivedExposureMultiplierAsOptionRatioOnPanopticWithLinearStrikeStripAllocationPolicy
	(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.GeometricDensityDerivedExposureMultiplierAsOptionRatioOnPanopticWithLinearStrikeStripAllocationPolicy,
	      ctx
	 );
    }

    function HalfPutsHalfCallsAsTokenTypesOnPanoticOnGeometricWeightedLinearStrip
	(Context memory ctx) external FullContext(ctx) {
	TokenId panopticInstrumentRef;
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	uint256 actuatorIdx = 0;
        PoolKey memory market = abi.decode(IEnv(ctx.io).getMarketKey(), (PoolKey));
	address _asset = IEnv(ctx.io).asset();

	uint256 panopticInstrument = IInstrumentHarness(panopticInstrumentHarness).halfPutsHalfCallsGeometricLinearStrikeStrip(IInstrumentHarness.Market(PoolIdLibrary.toId(market),_asset),resUniformBandwidth, tickSpacing);

	do {
	    int24 resUniformBandwidthOnRef = int24(int16(int24(resUniformBandwidth)) & 0xfff);
	    panopticInstrumentRef = panopticInstrumentRef.addWidth(int24(resUniformBandwidthOnRef),actuatorIdx);

	    int24 strikeOnActuator = normTickVal(
						 usableMin(int24(tickSpacing))
						 +
						 int24(tickSpacing)*
						 int24(uint24(actuatorIdx + 1)),
						  tickSpacing
	    );

	    panopticInstrumentRef = panopticInstrumentRef.addStrike(strikeOnActuator,actuatorIdx);
	    Float geomDensityFloat = GeometricDensity(strikeOnActuator, tickSpacing, resUniformBandwidth);
	    Float uniformDensity = UniformDensity(uint24(resUniformBandwidthOnRef));
	    Float rawActuatorExposureMultiplier = FloatLib.divide(geomDensityFloat,uniformDensity);
	    uint256 actuatorExposureMultiplier = FloatLib.toUInt(rawActuatorExposureMultiplier,0);

	    actuatorExposureMultiplier =  uint256(actuatorExposureMultiplier & 0x7F);
	    panopticInstrumentRef = panopticInstrumentRef.addOptionRatio(actuatorExposureMultiplier,actuatorIdx);
	    // here it needs to recognize between asset and numeraire
	    // NOTE: The order matters ? Let's try as it does not
	    uint256 CALL;
	    uint256 PUT;
	    if (isTokenOne(market, _asset)) {
		// put/call: which token is moved when deployed (0 -> token0, 1 -> token1)
		// If the asset is the token1, when the token1 is moved. This is a call
		CALL = 1;
		if (actuatorIdx == 0 || actuatorIdx == 1 ) {
		    panopticInstrumentRef = panopticInstrumentRef.addTokenType(CALL, actuatorIdx);
		    uint256 expectedTokenType = panopticInstrumentRef.tokenType(actuatorIdx);
		    assertEq(expectedTokenType, CALL);
		    uint256 resPutOrCall = IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsemblePutOrCall(panopticInstrument);
		    assertEq(resPutOrCall,expectedTokenType);
		}

		else if (actuatorIdx == 2 || actuatorIdx == 3) {
		    panopticInstrumentRef = panopticInstrumentRef.addTokenType(PUT, actuatorIdx);

		    uint256 expectedTokenType = panopticInstrumentRef.tokenType(actuatorIdx);
		    assertEq(expectedTokenType, PUT);
		    uint256 resPutOrCall = IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsemblePutOrCall(panopticInstrument);
		    assertEq(resPutOrCall,expectedTokenType);

		}
	    }
	    if (isTokenZero(market, _asset)) {
		PUT =1;
		if (actuatorIdx == 0 || actuatorIdx == 1) {
		   panopticInstrumentRef = panopticInstrumentRef.addTokenType(PUT, actuatorIdx);
		   uint256 expectedTokenType = panopticInstrumentRef.tokenType(actuatorIdx);
		    assertEq(expectedTokenType, PUT);
		    uint256 resPutOrCall = IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsemblePutOrCall(panopticInstrument);
		    assertEq(resPutOrCall,expectedTokenType);

		}

		if (actuatorIdx == 2 || actuatorIdx == 3) {
		    panopticInstrumentRef = panopticInstrumentRef.addTokenType(CALL, actuatorIdx);
		    uint256 expectedTokenType = panopticInstrumentRef.tokenType(actuatorIdx);
		    assertEq(expectedTokenType, CALL);
		    uint256 resPutOrCall = IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsemblePutOrCall(panopticInstrument);
		    assertEq(resPutOrCall,expectedTokenType);
		}
		
	    }
	} while (actuatorIdx <=3);
	assertEq(TokenId.unwrap(panopticInstrumentRef),panopticInstrument);
    }

    function test__fuzz__HalfPutsHalfCallsAsTokenTypesOnPanoticOnGeometricWeightedLinearStrip
	(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.HalfPutsHalfCallsAsTokenTypesOnPanoticOnGeometricWeightedLinearStrip,
	      ctx
	 );
    }
 }

