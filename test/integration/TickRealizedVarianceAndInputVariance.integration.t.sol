// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;
import "@cfmm-vol-markets/BaseTest.t.sol";
import {ReactiveEnv} from "@reactive-integration/base/ReactiveEnv.t.sol";
import {CallbackResult} from "reactive-test-lib/interfaces/IReactiveInterfaces.sol";
import {console2} from "forge-std/console2.sol";
import {IInputVariance} from "@type-interfaces/Variance/IInputVariance.sol";
import {IObserver} from "@type-interfaces/sys/IObserver.sol";
import {ITickRealizedVariance} from "@type-interfaces/Variance/ITickRealizedVariance.sol";
import {ITick} from "@type-interfaces/cfmm_types/ITick.sol";
import {ITickSpacing} from "@type-interfaces/cfmm_types/ITickSpacing.sol";
import {NoFeeVarianceClaimBuilderPermissions} from "@uniswap-v4-integration/Permissions.sol";


uint256 constant NOV_28_26 = 1795874748;
uint256 constant INIT_TIMESTAMP = NOV_28_26;
uint256 constant TEN_SECONDS_TIME_DELTA = 10;
uint24 constant UNIT_TICK_SPACING = 1;

uint256 constant DEFAULT_INPUT_VARIANCE_BASE = 10000000000;

function applyVariance(int24 tickVal, uint8 val, uint24 tickSpacing) pure returns(int24) {
    uint88 opinionatedVariance = uint88(DEFAULT_INPUT_VARIANCE_BASE*val);
    int256 partialProduct =  int256(int88(opinionatedVariance/tickSpacing)*tickVal);

    if (partialProduct > type(int256).max) {
	return tickVal;
    }

    else {
	return int24(partialProduct);
    }
}

contract TickRealizedVarianceAndInputVarianceIntegrationTest is BaseTest, ReactiveEnv {
        address controller;
        address inputVarianceImpl;

	function setUp() public override (BaseTest, ReactiveEnv) {
	    ReactiveEnv.setUp();
	    deployCodeTo(underlying, compilePlank("src/utils/Token/Transfer.plk"));
	    deployCodeTo(numeraire, compilePlank("src/utils/Token/Transfer.plk"));

	    (bool succ, address _tmp,) = deployHook(
						    compilePlank("src/sys/controller.plk"),
						    CREATE2_FACTORY,
						    NoFeeVarianceClaimBuilderPermissions
	    );
	    if (succ) { controller = _tmp;}

	    inputVarianceImpl = makeAddr("cfmm_vol_markets.inputVariance");
	    deployCodeTo(inputVarianceImpl, compilePlank("src/Variance/InputVariance.plk"));
	}


	function ComparisonOnObservedTickRealizedVarianceAndTickInputVariance (Context memory ctx)
	    external
	    FullContext(ctx)
	    ReactiveContextSync(ctx, defaultReactiveContext(ctx, socket), this.AnvilAndReactive)
	    InitializedMarket(ctx)
	    LiveSocket(ctx, defaultReactiveContext(ctx, socket), INIT_TIMESTAMP) {
	    ctx.controlContext.observer.call(
									 abi.encodeWithSelector(IObserver.syncStateObserverWrtSys.selector, vm.getBlockTimestamp()));

	    uint256 windowIdx = 0;
	    IInputVariance.VarianceContractInputTerms memory threeHourThirtyBpsVarianceContractInputTerms
	    = IInputVariance.VarianceContractInputTerms ({
		expiration: IInputVariance.Expiration ({
	                               periodCount: 3,
				       timePeriod: IInputVariance.TimePeriods.Hours
		    }),
		       target: 30
		});
	    IInputVariance(inputVarianceImpl).postInputVarianceContractTerms(threeHourThirtyBpsVarianceContractInputTerms);


		do {
		    ctx = shock(ctx);
		    uint256 currentTime =  vm.getBlockTimestamp();
		    int24 currentTick =  ITick(ctx.io).read_tick();
		    uint24 tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
		    vm.assume(ctx.shock.newTick !=  currentTick);
		    uint256 nextTime = vm.getBlockTimestamp()+TEN_SECONDS_TIME_DELTA;
		    vm.warp(nextTime);
        	    CallbackResult[] memory results = triggerAndReact(
							      ctx.io,
							      abi.encodeCall(
									     ITick.set_tick,
									     (ctx.shock.newTick)
							      ),
							      ANVIL_CHAIN_ID
		      );
		      windowIdx++;
		      uint88 inputTickVariance = IInputVariance(inputVarianceImpl).getTickInputVariance();

		      console2.log("inputTickVariance:", inputTickVariance);
		      uint88 observedTickRealizedVariance  = uint88(ITickRealizedVariance(ctx.controlContext.observer).readTickRealizedVariance());
		      console2.log("observedRealizedTickVariance : ", observedTickRealizedVariance);
		      console2.log("TickVarianceDiff:", int88(observedTickRealizedVariance) - int88(inputTickVariance));
		} while (windowIdx <= ctx.args.windowLen - 1);
	}

	function test__fuzz__ComparisonOnObservedTickRealizedVarianceAndTickInputVariance (FuzzInputsCommon memory args) external {
	    	Context memory ctx = globalContext;
		ctx = setMarket(args);
		test(
		     this.ComparisonOnObservedTickRealizedVarianceAndTickInputVariance,
		     ctx
		);
	}


}
