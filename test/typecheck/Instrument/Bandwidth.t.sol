// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {usableMin, usableMax} from "@type-interfaces/cfmm_types/ITick.sol";
import {ITickSpacing} from "@type-interfaces/cfmm_types/ITickSpacing.sol";

uint24 constant MIN_BANDWIDTH = uint24(1); 
interface IBandwidthHarness {
    function uniformBandwith(uint8,uint24) external returns(uint24);
    function maxBandwidth(uint24) external returns(uint24);
    function minBandwidth() external returns(uint24);
}
contract BandwidthTest is BaseTest {
    address bandwidthHarness = makeAddr("cfmm-vol-markets.bandwidthHarness");
    function setUp() public override {
	super.setUp();
	deployCodeTo(bandwidthHarness, compilePlank("test/harness/Instrument/BandwidthHarness.plk"));
    }

    function MaxBandwidth (Context memory ctx) external
	FullContext(ctx)
    {
	/// TODO: This must be changed to be read by the state observer
	uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	
	uint24 expectedMaxBandwidth = SafeCastLib.toUint24(FixedPointMathLib.rawDiv(
							       FixedPointMathLib.abs(int256(usableMin(int24(tickSpacing)) - usableMax(int24(tickSpacing)))),
							       uint256(tickSpacing)
							   ));
	uint24 resMaxBandwidth = IBandwidthHarness(bandwidthHarness).maxBandwidth(tickSpacing);
	uint24 resMinBandwidth = IBandwidthHarness(bandwidthHarness).minBandwidth();
	assertEq(resMaxBandwidth, expectedMaxBandwidth);
	assertEq(resMinBandwidth,MIN_BANDWIDTH);
    }

    function UniformBandwidth (Context memory ctx) external
	FullContext(ctx) {
	  uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	  uint24 maxBandwidth = IBandwidthHarness(bandwidthHarness).maxBandwidth(tickSpacing);
	  uint24 expectedUniformBandwidth = SafeCastLib.toUint24(
								FixedPointMathLib.rawDiv(
											 uint256(maxBandwidth),
											 uint256(ENSEMBLER_NUMBER_ACTUATORS)
								)
	  );
	  uint24 resUniformBandwidth = IBandwidthHarness(bandwidthHarness).uniformBandwith(ENSEMBLER_NUMBER_ACTUATORS,tickSpacing);
	  assertEq(resUniformBandwidth,expectedUniformBandwidth);
	  assertBetween(uint256(resUniformBandwidth), uint256(MIN_BANDWIDTH), uint256(maxBandwidth));     
    }

    function test__fuzz__UniformBandwidth(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.UniformBandwidth,
	      ctx
	 );
    }

    function test__fuzz__MaxBandwidth(FuzzInputsCommon memory args) external {
	 Context memory ctx = globalContext;
	 ctx = setMarket(args);
	 test(
	      this.MaxBandwidth,
	      ctx
	 );
    }
}
