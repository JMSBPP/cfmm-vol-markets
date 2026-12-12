// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {TokenId, TokenIdLibrary} from "panoptic-types/TokenId.sol";
import {IBandwidthHarness} from "./Bandwidth.t.sol";

interface IInstrumentHarness {
    function singleBandwidthInstrument(uint24) external returns(uint256);
    function lowerTailInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function lowerCoreInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function upperCoreInstrumentEnsembleBandwidth(uint256) external returns(uint24);
    function upperTailInstrumentEnsembleBandwidth(uint256) external returns(uint24);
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
	uint256 panoticInstrument = IInstrumentHarness(panopticInstrumentHarness).singleBandwidthInstrument(resUniformBandwidth);

	do {
	    int24 resUniformBandwidthOnRef = int24(int16(int24(resUniformBandwidth)) & 0xfff);
	    panopticInstrumentRef = panopticInstrumentRef.addWidth(int24(resUniformBandwidthOnRef),actuatorIdx);
	    assertEq(panopticInstrumentRef.width(actuatorIdx), int24(resUniformBandwidth));
	    
	    if (actuatorIdx == 0) {
		assertEq(panopticInstrumentRef.width(actuatorIdx), int24(IInstrumentHarness(panopticInstrumentHarness).lowerTailInstrumentEnsembleBandwidth(panoticInstrument)));
	    }

	    if (actuatorIdx == 1) {
		assertEq(panopticInstrumentRef.width(actuatorIdx), int24(IInstrumentHarness(panopticInstrumentHarness).lowerCoreInstrumentEnsembleBandwidth(panoticInstrument)));

	    }

	    if (actuatorIdx == 2) {
	       assertEq(panopticInstrumentRef.width(actuatorIdx), int24(IInstrumentHarness(panopticInstrumentHarness).upperCoreInstrumentEnsembleBandwidth(panoticInstrument)));

	    }

	    if (actuatorIdx == 3) {
	      assertEq(panopticInstrumentRef.width(actuatorIdx), int24(IInstrumentHarness(panopticInstrumentHarness).upperTailInstrumentEnsembleBandwidth(panoticInstrument)));
	    }
	    
	    actuatorIdx++;
	} while(actuatorIdx<=3);
	assertEq(TokenId.unwrap(panopticInstrumentRef),panoticInstrument);
    }

    function test__fuzz__SingleBandwidthUniformInstrumentOnPanoptic(FuzzInputsCommon memory args) external {
         Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.SingleBandwidthUniformInstrumentOnPanoptic,
	      ctx
	 );
    }
}
