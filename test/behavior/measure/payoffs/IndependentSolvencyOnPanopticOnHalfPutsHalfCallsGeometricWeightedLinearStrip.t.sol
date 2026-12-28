// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";

import {IInstrumentHarness,IBandwidthHarness} from "@test/typecheck/Instrument/Instrument.t.sol";
// TODO: This test has a more generic name

interface IInstrumentExecutionHarness {
    function postInstrument(uint256) external;

}

contract PayoffsMeasureTest is BaseTest {
    address panopticInstrumentHarness = makeAddr("cfmm-vol-markets.panopticInstrumentHarness");
    address bandwidthHarness = makeAddr("cfmm-vol-markets.bandwidthHarness");
    function setUp() public override {
	super.setUp();
	deployCodeTo(bandwidthHarness, compilePlank("test/harness/Instrument/BandwidthHarness.plk"));
       deployCodeTo(panopticInstrumentHarness, compilePlank("test/harness/Instrument/InstrumentHarness.plk"));
    }
    // TODO: This name needs to change to a custom name; variance related
    function PayoffIndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip
	(Context memory ctx) external FullContext(ctx) GBM(ctx) {
	ctx = globalContext;
	(IInstrumentHarness.PanopticInstrumentCfgRes memory resInstrumentCfgOnPanoptic,uint256 InstrumentCfgdId) = IInstrumentHarness(panopticInstrumentHarness).InstrumentCfgOnPanoptic();

        uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	uint24 uniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS, tickSpacing);
	uint256 resInstrumentId = IInstrumentHarness(panopticInstrumentHarness).independentSolvencyAllLongsHalfPutsHalfCallsGeometricLinearStrikeStrip( uniformBandwidth, tickSpacing);
	// TODO: In charge of deploying the factory and calling everything to mint the position. It must return whatever needed to ask for the premia with those args
	IApp(panopticInstrumentHarness).setSys(ctx.controlContext.sys);
	IInstrumentExecutionHarness(panopticInstrumentHarness).postInstrument(resInstrumentId);
        uint256 windowIdx = 0;
	do {
	    ctx = shock(ctx);
	    ITick(ctx.io).set_tick(ctx.shock.newTick);
	    // Is there a way to track the premium from the tokenId ?
	    // TODO: One needs to deploy the factory and then deploy a pool, from the pool call dispatch
	    // Then look at the logs once success and see what args are needed to query the pnl. (stream of fees) intuitivily these seem to be the (addr, addr) pool adddress and owner address
	    
	    windowIdx++;
	} while (windowIdx <= LOCKED_WINDOW_LEN);
    }

    function test__fuzz__PayoffIndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.PayoffIndependentSolvencyOnPanopticOnHalfPutsHalfCallsGeometricWeightedLinearStrip,
	      ctx
	 );
    }
}
