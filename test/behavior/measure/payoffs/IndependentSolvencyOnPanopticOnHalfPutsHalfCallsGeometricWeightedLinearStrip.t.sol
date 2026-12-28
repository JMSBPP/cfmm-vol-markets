// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {IInstrumentHarness} from "@test/typecheck/Instrument/Instrument.t.sol";
// TODO: This test has a more generic name


contract PayoffsMeasureTest is BaseTest {
    function setUp() public override {
	super.setUp();
       deployCodeTo(panopticInstrumentHarness, compilePlank("test/harness/Instrument/InstrumentHarness.plk"));
    }
    // TODO: This name needs to change to a custom name; variance related
    function PayoffIndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip
	(Context memory ctx) external FullContext(ctx) {
	
	(IInstrumentHarness.PanopticInstrumentCfgRes memory resInstrumentCfgOnPanoptic,uint256 InstrumentCfgdId) = IInstrumentHarness(panopticInstrumentHarness).InstrumentCfgOnPanoptic();

        uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	uint24 uniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS, tickSpacing);
	uint256 resInstrumentId = IInstrumentHarness(panopticInstrumentHarness).independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip( uniformBandwidth, tickSpacing);
        uint256 windowIdx = 0;
	do {
	    ctx = shock(ctx);
	    ITick(ctx.io).set_tick(ctx.shock.newTick);
	    // Is there a way to track the premium from the tokenId ?
	    windowIdx++;
	} while (windowIdx <= LOCKED_WINDOW_LEN);
	
    }
}
