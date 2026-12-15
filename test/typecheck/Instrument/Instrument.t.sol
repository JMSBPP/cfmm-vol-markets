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
    function singleBandwidthInstrument(uint24) external returns(uint256);
    function linearStrikeStripAllocationPolicy(uint24,uint24) external returns(uint256);
    function geometricDensityWithLinearStrikeStripAllocationPolicy(uint24,uint24) external returns(uint256);
    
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

 
 }


/// @dev UniformDensity(b) mapped to Q64x96 must equal bunni-v2's uniform
/// liquidityDensityX96 inside [tickLower, tickUpper) and bunni must return 0 outside.
contract UniformDensityOnBunniTest is Test {
    function _setup(uint24 tickSpacingSeed, uint24 bSeed, int24 tickSeed)
        internal
        pure
        returns (int24 tickSpacing, uint24 b, int24 tickLower, int24 tickUpper, int24 roundedTick)
    {
        tickSpacing = int24(uint24(bound(tickSpacingSeed, 1, 32767)));
        int24 minT = usableMin(tickSpacing);
        int24 maxT = usableMax(tickSpacing);
        uint256 maxB = uint256(int256(maxT - minT)) / uint256(int256(tickSpacing));
        b = uint24(bound(bSeed, 1, maxB));
        tickLower = minT;
        tickUpper = tickLower + int24(b) * tickSpacing;
        int24 t = int24(bound(int256(tickSeed), int256(minT), int256(maxT)));
        roundedTick = normTickVal(t, uint24(tickSpacing));
    }

    function test__fuzz__UniformDensityToQ64x96MatchesBunni(uint24 tsSeed, uint24 bSeed, int24 tickSeed) external pure {
        (int24 tickSpacing, uint24 b, int24 tickLower, int24 tickUpper, int24 roundedTick) =
            _setup(tsSeed, bSeed, tickSeed);
        uint256 ref = LibUniformDistribution.liquidityDensityX96(roundedTick, tickSpacing, tickLower, tickUpper);
        if (roundedTick >= tickLower && roundedTick < tickUpper) {
            assertEq(UniformDensityX96(b), ref, "inside range");
        } else {
            assertEq(ref, 0, "outside range");
        }
    }

    /// @dev True iff b = 2^i * 5^j, i.e. 1/b has a finite decimal expansion
    /// that fits the Float mantissa, so the Float path is exact.
    function _onlyTwosAndFives(uint256 b) internal pure returns (bool) {
        while (b % 2 == 0) b /= 2;
        while (b % 5 == 0) b /= 5;
        return b == 1;
    }

    /// @dev Float path (UniformDensity -> FloatToQ64x96) vs exact Q96 / b.
    /// Float mantissa is 21 decimal digits => relative error < 1e-20
    /// forge's assertApproxEqRel bottoms out at 1e-18, so bound absolutely:
    /// |err| <= exact / 1e20 + 1 (the +1 absorbs the final floor). Exact for b = 2^i*5^j.
    function test__fuzz__UniformDensityFloatToQ64x96ApproxExact(uint24 bSeed) external pure {
        uint24 b = uint24(bound(bSeed, 1, uint256(int256(usableMax(1) - usableMin(1)))));
        uint256 exact = UniformDensityX96(b);
        uint256 viaFloat = FloatToQ64x96(UniformDensity(b));
        assertApproxEqAbs(viaFloat, exact, exact / 1e20 + 1, "float path within 1e-20 rel");
        if (_onlyTwosAndFives(b)) assertEq(viaFloat, exact, "float path exact for 2^i*5^j");
    }


}
