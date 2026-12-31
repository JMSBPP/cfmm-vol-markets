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
   struct PanopticInstrumentCfgRes {
	address asset;
	uint64 panopticPoolId;
	uint24 tickSpacing;
    }

    function singleBandwidthInstrument(uint24) external returns(uint256);
    function linearStrikeStripAllocationPolicy(uint24,uint24,int24) external returns(uint256);
    function geometricDensityWithLinearStrikeStripAllocationPolicy(uint24,uint24,int24) external returns(uint256);

    function halfPutsHalfCallsGeometricLinearStrikeStrip(uint24,uint24,int24) external returns(uint256);
    function allLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(uint24,uint24,int24) external returns(uint256);

    function independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(uint24,uint24,int24) external returns(uint256);

    function InstrumentCfgOnPanoptic() external returns(PanopticInstrumentCfgRes memory,uint256);    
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


    function lowerTailInstrumentEnsembleSolvencyAssociate(uint256,uint24) external returns(uint256);
    function lowerCoreInstrumentEnsembleSolvencyAssociate(uint256,uint24) external returns(uint256);
    function upperCoreInstrumentEnsembleSolvencyAssociate(uint256,uint24) external returns(uint256);
    function upperTailInstrumentEnsembleSolvencyAssociate(uint256,uint24) external returns(uint256);
    
    function instrumentOrientation(uint256) external returns(uint256);
    function instrumentDirection(uint256) external returns(uint256);
    function putOrCallOnInstrumentEnsembleActuator(uint256,uint256) external returns(bool isCall);
    function polarityOnInstrumentEnsembleActuator(uint256,uint256) external returns(int256 polarity);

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
    uint24 bandwidth,
    int24 origin
) pure returns (Float) {
    int24 spacing = int24(tickSpacing);

    int256 x = (int256(strike) - int256(origin))/ int256(spacing);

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

using TokenIdLibrary for TokenId;

/// @dev Panoptic: call <=> tokenType == asset. The asset bit stays 0 (token0), so a put moves
/// token1 and a call moves token0. If Market.asset is token1 the put/call labels flip
/// (put on token0 == call on token1) but the tokenType bits are the same.
uint256 constant PANOPTIC_PUT_TOKEN_TYPE = 1;
uint256 constant PANOPTIC_CALL_TOKEN_TYPE = 0;
/// @dev Panoptic isLong: 1 => liquidity removed (long), Plank polarity d = -1
uint256 constant PANOPTIC_LONG = 1;
int256 constant LONG_POLARITY = -1;

/// @dev (5) the first half of the ensemble actuators (lowerTail, lowerCore) are puts
function isPutActuator(uint256 actuatorIdx) pure returns (bool) {
    return actuatorIdx < 2;
}

/// @dev Panoptic width is 12 bits (cap, do not wrap) and even, so leg ticks stay on the tick spacing.
uint24 constant MAX_PANOPTIC_BANDWIDTH = 4094;
function panopticBandwidthRef(uint24 bandwidth) pure returns (uint24) {
    return bandwidth > MAX_PANOPTIC_BANDWIDTH ? MAX_PANOPTIC_BANDWIDTH : bandwidth - bandwidth % 2;
}

/// @dev The strip and its density start two spacings below the current tick.
function stripOriginRef(int24 currentTick, uint24 tickSpacing) pure returns (int24) {
    return normTickVal(currentTick - 2 * int24(tickSpacing), tickSpacing);
}

/// @dev Reference for steps 1-4: uniform width, linear strike strip, geometric-density option ratios.
function geometricLinearStrikeStripRef(uint24 bandwidth, uint24 tickSpacing, int24 currentTick) pure returns (TokenId ref) {
    uint24 panopticBandwidth = panopticBandwidthRef(bandwidth);
    int24 widthOnRef = int24(panopticBandwidth);
    int24 origin = stripOriginRef(currentTick, tickSpacing);
    for (uint256 actuatorIdx = 0; actuatorIdx < ENSEMBLER_NUMBER_ACTUATORS; actuatorIdx++) {
	int24 strikeOnActuator = normTickVal(
	    origin + int24(tickSpacing) * int24(uint24(actuatorIdx + 1)),
	    tickSpacing
	);
	uint256 exposureMultiplier = FloatLib.toUInt(
	    FloatLib.divide(
		GeometricDensity(strikeOnActuator, tickSpacing, panopticBandwidth, origin),
		UniformDensity(panopticBandwidth)
	    ),
	    0
	) & 0x7F;
	ref = ref.addWidth(widthOnRef, actuatorIdx)
	    .addStrike(strikeOnActuator, actuatorIdx)
	    .addOptionRatio(exposureMultiplier, actuatorIdx);
    }
}

/// @dev Reference for step 5 on top of any instrument.
function halfPutsHalfCallsRef(TokenId ref) pure returns (TokenId) {
    for (uint256 actuatorIdx = 0; actuatorIdx < ENSEMBLER_NUMBER_ACTUATORS; actuatorIdx++) {
	ref = ref.addTokenType(
	    isPutActuator(actuatorIdx) ? PANOPTIC_PUT_TOKEN_TYPE : PANOPTIC_CALL_TOKEN_TYPE,
	    actuatorIdx
	);
    }
    return ref;
}

/// @dev Reference for step 6 on top of any instrument.
function allLongsRef(TokenId ref) pure returns (TokenId) {
    for (uint256 actuatorIdx = 0; actuatorIdx < ENSEMBLER_NUMBER_ACTUATORS; actuatorIdx++) {
	ref = ref.addIsLong(PANOPTIC_LONG, actuatorIdx);
    }
    return ref;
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
    function InstrumentCfgOnPanoptic(Context memory ctx) external FullContext(ctx) {
	TokenId panopticInstrumentRef;
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	address _asset = IEnv(ctx.io).asset();
	PoolKey memory _poolKey = abi.decode(IEnv(ctx.io).getMarketKey(), (PoolKey));
	uint64 expectedPanopticPoolId = uint40(uint256(PoolId.unwrap(PoolIdLibrary.toId(_poolKey))))
	    + (uint64(VEGOID_DEFAULT) << 40)
	    + (uint64(tickSpacing) << 48);
	panopticInstrumentRef = panopticInstrumentRef.addPoolId(expectedPanopticPoolId);
	IEnv(panopticInstrumentHarness).setIO(ctx.io);
	(IInstrumentHarness.PanopticInstrumentCfgRes memory resInstrumentCfgOnPanoptic,uint256 InstrumentCfgdId) = IInstrumentHarness(panopticInstrumentHarness).InstrumentCfgOnPanoptic();
	assertEq(int24(tickSpacing),_poolKey.tickSpacing);
	assertEq(tickSpacing, resInstrumentCfgOnPanoptic.tickSpacing);
	assertEq(_asset, resInstrumentCfgOnPanoptic.asset);
	assertEq(expectedPanopticPoolId, resInstrumentCfgOnPanoptic.panopticPoolId);
	assertEq(InstrumentCfgdId, TokenId.unwrap(panopticInstrumentRef));
    }

    function test__fuzz__InstrumentCfgOnPanoptic(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.InstrumentCfgOnPanoptic,
	      ctx
	 );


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
	    int24 resUniformBandwidthOnRef = int24(panopticBandwidthRef(resUniformBandwidth));
	    panopticInstrumentRef = panopticInstrumentRef.addWidth(resUniformBandwidthOnRef, actuatorIdx);
	    assertEq(panopticInstrumentRef.width(actuatorIdx), resUniformBandwidthOnRef);
	    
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
	int24 currentTick = someCurrentTick();
	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	uint256 actuatorIdx = 0;
	uint256 panopticInstrument = IInstrumentHarness(panopticInstrumentHarness).linearStrikeStripAllocationPolicy(resUniformBandwidth, tickSpacing, currentTick);
	do {
	    int24 resUniformBandwidthOnRef = int24(panopticBandwidthRef(resUniformBandwidth));
	    panopticInstrumentRef = panopticInstrumentRef.addWidth(int24(resUniformBandwidthOnRef),actuatorIdx);

	    int24 strikeOnActuator = normTickVal(stripOriginRef(currentTick, tickSpacing) + int24(int24(tickSpacing)*int24(uint24(actuatorIdx + 1))), tickSpacing);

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
	int24 currentTick = someCurrentTick();
	uint24 resUniformBandwidth =
	    IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	uint256 actuatorIdx = 0;
	uint256 panopticInstrument = IInstrumentHarness(panopticInstrumentHarness).geometricDensityWithLinearStrikeStripAllocationPolicy(resUniformBandwidth, tickSpacing, currentTick);
	 do {
	    int24 resUniformBandwidthOnRef = int24(panopticBandwidthRef(resUniformBandwidth));
	    panopticInstrumentRef = panopticInstrumentRef.addWidth(int24(resUniformBandwidthOnRef),actuatorIdx);

	    int24 strikeOnActuator = normTickVal(
						 stripOriginRef(currentTick, tickSpacing)
						 +
						 int24(tickSpacing)*
						 int24(uint24(actuatorIdx + 1)),
						  tickSpacing
	    );

	    
	    panopticInstrumentRef = panopticInstrumentRef.addStrike(strikeOnActuator,actuatorIdx);
	    Float geomDensityFloat = GeometricDensity(strikeOnActuator, tickSpacing, uint24(resUniformBandwidthOnRef), stripOriginRef(currentTick, tickSpacing));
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

    function HalfPutsHalfCallsAsTokenTypesOnPanopticOnGeometricWeightedLinearStrip
	(Context memory ctx) external FullContext(ctx) {
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	int24 currentTick = someCurrentTick();
	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	TokenId panopticInstrumentRef = halfPutsHalfCallsRef(geometricLinearStrikeStripRef(resUniformBandwidth, tickSpacing, currentTick));

	uint256 panopticInstrument = IInstrumentHarness(panopticInstrumentHarness).halfPutsHalfCallsGeometricLinearStrikeStrip(resUniformBandwidth, tickSpacing, currentTick);

	for (uint256 actuatorIdx = 0; actuatorIdx < ENSEMBLER_NUMBER_ACTUATORS; actuatorIdx++) {
	    bool resIsCall = IInstrumentHarness(panopticInstrumentHarness).putOrCallOnInstrumentEnsembleActuator(panopticInstrument, actuatorIdx);
	    assertEq(resIsCall, !isPutActuator(actuatorIdx));
	    assertEq(TokenId.wrap(panopticInstrument).tokenType(actuatorIdx), panopticInstrumentRef.tokenType(actuatorIdx));
	}
	assertEq(TokenId.unwrap(panopticInstrumentRef),panopticInstrument);
    }

    function test__fuzz__HalfPutsHalfCallsAsTokenTypesOnPanopticOnGeometricWeightedLinearStrip
	(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.HalfPutsHalfCallsAsTokenTypesOnPanopticOnGeometricWeightedLinearStrip,
	      ctx
	 );
    }

    function AllLongsOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip
	(Context memory ctx) external FullContext(ctx) {
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	int24 currentTick = someCurrentTick();
	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	TokenId panopticInstrumentRef = allLongsRef(halfPutsHalfCallsRef(geometricLinearStrikeStripRef(resUniformBandwidth, tickSpacing, currentTick)));

	uint256 panopticInstrument = IInstrumentHarness(panopticInstrumentHarness).allLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(resUniformBandwidth, tickSpacing, currentTick);

	for (uint256 actuatorIdx = 0; actuatorIdx < ENSEMBLER_NUMBER_ACTUATORS; actuatorIdx++) {
	    int256 resPolarity = IInstrumentHarness(panopticInstrumentHarness).polarityOnInstrumentEnsembleActuator(panopticInstrument, actuatorIdx);
	    assertEq(resPolarity, LONG_POLARITY);
	    assertEq(TokenId.wrap(panopticInstrument).isLong(actuatorIdx), PANOPTIC_LONG);
	}
	assertEq(TokenId.unwrap(panopticInstrumentRef),panopticInstrument);
    }

    function test__fuzz__AllLongsOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip
	(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.AllLongsOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip,
	      ctx
	 );
    }

    function IndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip
	(Context memory ctx) external FullContext(ctx) {
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	int24 currentTick = someCurrentTick();
	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS, tickSpacing);

	TokenId panopticInstrumentRef = allLongsRef(
						    halfPutsHalfCallsRef(
									 geometricLinearStrikeStripRef(resUniformBandwidth, tickSpacing, currentTick)
						    )
	);

	uint256 resInstrumentId = IInstrumentHarness(panopticInstrumentHarness).independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(
        resUniformBandwidth,
        tickSpacing, currentTick
    );

       uint256 actuatorIdx = 0;	
	do {
	    uint256 actuatorSolvencyAssociate = actuatorIdx;
	    panopticInstrumentRef = panopticInstrumentRef.addRiskPartner(
									 actuatorSolvencyAssociate,
									 actuatorIdx
	    );
	    uint256 refActuatorSolvencyAssociate = panopticInstrumentRef.riskPartner(actuatorIdx);
	    uint256 expectedActuatorSolvencyAssociate = actuatorSolvencyAssociate;
	    assertEq(refActuatorSolvencyAssociate, expectedActuatorSolvencyAssociate);
	    uint256 resActuatorSolvencyAssociate;
	    
	    if (actuatorIdx == 0) {
		resActuatorSolvencyAssociate = IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsembleSolvencyAssociate(resInstrumentId,tickSpacing);
	    }

	    if (actuatorIdx == 1) {
		resActuatorSolvencyAssociate = IInstrumentHarness(panopticInstrumentHarness).lowerCoreInstrumentEnsembleSolvencyAssociate(resInstrumentId, tickSpacing);
	    }

	    if (actuatorIdx == 2) {
		resActuatorSolvencyAssociate = IInstrumentHarness(panopticInstrumentHarness).upperCoreInstrumentEnsembleSolvencyAssociate(resInstrumentId, tickSpacing);
	    }

	    if (actuatorIdx == 3) {
		resActuatorSolvencyAssociate = IInstrumentHarness(panopticInstrumentHarness).upperTailInstrumentEnsembleSolvencyAssociate(resInstrumentId, tickSpacing);
	    }
	    
	    assertEq(refActuatorSolvencyAssociate ,resActuatorSolvencyAssociate);
	    actuatorIdx++;
	} while (actuatorIdx <= 3);
	assertEq(TokenId.unwrap(panopticInstrumentRef),resInstrumentId);
    }

    function test__fuzz__IndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip
	(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.IndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip,
	      ctx
	 );
    }
 
    /// @dev Panoptic reverts on mint (InvalidTickBound) unless both leg ticks are multiples of the tick spacing.
    function LegTicksOnTickSpacingOnPanoptic(Context memory ctx) external FullContext(ctx) {
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	int24 currentTick = someCurrentTick();
	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS, tickSpacing);
	TokenId panopticInstrument = TokenId.wrap(
	    IInstrumentHarness(panopticInstrumentHarness).independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(resUniformBandwidth, tickSpacing, currentTick)
	).addTickSpacing(int24(tickSpacing));

	for (uint256 actuatorIdx = 0; actuatorIdx < ENSEMBLER_NUMBER_ACTUATORS; actuatorIdx++) {
	    (int24 tickLower, int24 tickUpper) = panopticInstrument.asTicks(actuatorIdx);
	    assertGt(tickUpper, tickLower);
	    assertEq(tickLower % int24(tickSpacing), 0);
	    assertEq(tickUpper % int24(tickSpacing), 0);
	}
    }

    function test__fuzz__LegTicksOnTickSpacingOnPanoptic(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.LegTicksOnTickSpacingOnPanoptic,
	      ctx
	 );
    }

    /// @dev Any price from which the widest strip stays inside Panoptic's enforced ticks.
    function someCurrentTick() internal returns (int24) {
	return int24(bound(vm.randomInt(), -200_000, 200_000));
    }

    function StripAroundCurrentTickOnPanoptic(Context memory ctx) external FullContext(ctx) {
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	int24 currentTick = someCurrentTick();
	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS, tickSpacing);
	TokenId panopticInstrument = TokenId.wrap(
	    IInstrumentHarness(panopticInstrumentHarness).independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip(resUniformBandwidth, tickSpacing, currentTick)
	).addTickSpacing(int24(tickSpacing));

	// puts at or below the current tick, calls above it
	assertLe(panopticInstrument.strike(1), currentTick);
	assertGt(panopticInstrument.strike(2), currentTick);
	for (uint256 actuatorIdx = 0; actuatorIdx < ENSEMBLER_NUMBER_ACTUATORS; actuatorIdx++) {
	    (int24 tickLower, int24 tickUpper) = panopticInstrument.asTicks(actuatorIdx);
	    assertGe(tickLower, usableMin(int24(tickSpacing)));
	    assertLe(tickUpper, usableMax(int24(tickSpacing)));
	    assertGt(panopticInstrument.optionRatio(actuatorIdx), 0);
	}
    }

    function test__fuzz__StripAroundCurrentTickOnPanoptic(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.StripAroundCurrentTickOnPanoptic,
	      ctx
	 );
    }

    function test__fuzz__LegZeroOrientationAndDirectionOnPanoptic(uint256 instrumentId) external {
	TokenId panopticInstrumentRef = TokenId.wrap(instrumentId);
	assertEq(IInstrumentHarness(panopticInstrumentHarness).instrumentOrientation(instrumentId), panopticInstrumentRef.tokenType(0));
	assertEq(IInstrumentHarness(panopticInstrumentHarness).instrumentDirection(instrumentId), panopticInstrumentRef.isLong(0));
    }
}
