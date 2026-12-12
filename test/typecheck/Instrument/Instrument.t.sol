// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {TokenId, TokenIdLibrary} from "panoptic-types/TokenId.sol";
import {IBandwidthHarness} from "./Bandwidth.t.sol";
import {usableMin, normTickVal} from "@type-interfaces/cfmm_types/ITick.sol";

interface IInstrumentHarness {
    function singleBandwidthInstrument(uint24) external returns(uint256);
    function linearStrikeStripAllocationPolicy(uint24,uint24) external returns(uint256);

    
    function lowerTailInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function lowerCoreInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function upperCoreInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function upperTailInstrumentEnsembleBandwidth(uint256) external returns(uint24);

    function lowerTailInstrumentEnsembleAnchorSignal(uint256,uint24) external returns(int24);
    function lowerCoreInstrumentEnsembleAnchorSignal(uint256,uint24) external returns(int24);
    function upperCoreInstrumentEnsembleAnchorSignal(uint256,uint24) external returns(int24);
    function upperTailInstrumentEnsembleAnchorSignal(uint256,uint24) external returns(int24);

}

contract InstrumentTest is BaseTest {
    using TokenIdLibrary for TokenId;
    address bandwidthHarness = makeAddr("cfmm-vol-markets.bandwidthHarness");
    address panopticInstrumentHarness = makeAddr("cfmm-vol-markets.panopticInstrumentHarness");
    function setUp() public override{
	super.setUp();
	deployCodeTo(bandwidthHarness, compilePlank("test/harness/Instrument/BandwidthHarness.plk"));
	deployCodeTo(panopticInstrumentHarness, compilePlank("test/harness/Instrument/InstrumentHarness.plk"));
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

	    int24 strikeOnActuator = normTickVal(usableMin(int24(tickSpacing)) + int24(resUniformBandwidth)*int24(tickSpacing)*int24(uint24(actuatorIdx + 1)), tickSpacing);
	    panopticInstrumentRef = panopticInstrumentRef.addStrike(strikeOnActuator,actuatorIdx);
	    assertEq(strikeOnActuator, panopticInstrumentRef.strike(actuatorIdx));
	   if (actuatorIdx == 0) {
	       int24 expectedActuatorStrike = panopticInstrumentRef.strike(actuatorIdx);
	       console2.log("i_K:",expectedActuatorStrike);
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

    

    function DensityAsOptionRatioOnPanopticWithUniformBandwidth(Context memory ctx) external FullContext(ctx) {
	TokenId panopticInstrumentRef;
	uint256 actuatorIdx = 0;
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();

	uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
        uint256 panoticInstrument = IInstrumentHarness(panopticInstrumentHarness).singleBandwidthInstrument(resUniformBandwidth);


    }

    function test__fuzz__DensityAsOptionRatioOnPanopticWithUniformBandwidth(FuzzInputsCommon memory args) external {
	 vm.skip(true);
         Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.DensityAsOptionRatioOnPanopticWithUniformBandwidth,
	      ctx
	 );

    }
}
