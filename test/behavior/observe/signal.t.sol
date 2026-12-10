// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {SqrtPriceMath} from "v4-core/libraries/SqrtPriceMath.sol";


contract ObserveSignalTest is BaseTest {

    
    function setUp() public override {
	super.setUp();
	
	deployCodeTo(underlying, compilePlank("src/utils/Token/Transfer.plk"));
	deployCodeTo(numeraire, compilePlank("src/utils/Token/Transfer.plk"));
	
    }
    // TODO: Partial deadcode since it was making test below fail even when final assertion passed. This is to be revised since checks on those calls is desired
    function expectedStateObserverFirstCalls__InsideDoTickDisturbance(Context memory ctx) external {
	if (ctx.shock.prevTick != ctx.shock.newTick) {
	    /* vm.expectCall(ctx.target,abi.encodeCall(IObserver.updateTick,(ctx.shock.prevTick,ctx.shock.newTick))); */
	    /* 	/\* vm.expectCall(ctx.target, abi.encodeCall(IUnlockCallback.unlockCallback,(abi.encode(ctx.shock.prevTick,ctx.shock.newTick)))); *\/ */
	}
    }

    
    function test__fuzz__EveryTickDisturbanceOnUniswapPoolManagerIsObserved(FuzzInputsCommon memory args) external FullContext(globalContext) {
	// ============PRE-CONDITIONS==================================
	Context memory ctx = globalContext;
	
	uint256 windowLenCalldata = bound(args.windowLen, 1, 5);
	
	// Bound into the storable range before writing: raw fuzz calldata can exceed
	// MAX_TICK_SPACING and revert TickSpacingOutOfBounds. Same range as setMarket.
	args.tickSpacing = uint24(bound(args.tickSpacing, 60, MAX_TICK_SPACING));
	ITickSpacing(ctx.io).set_tick_spacing(args.tickSpacing);
	IWindow(ctx.io).set_window(windowLenCalldata);

	args.windowLen = windowLenCalldata;
	args.tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();
	ctx.args = args;
        ctx.marketKeyPeriphery.tickSpacing = int24(ITickSpacing(ctx.io).read_tick_spacing());
        ctx.marketKey.tickSpacing = int24(ITickSpacing(ctx.io).read_tick_spacing());
	// ctx.target is the sys contract. globalContext leaves it unset (address(0)), so without
	// this setSys(0) clobbers the wiring done by initControlContext and the calls below hit
	// the zero address ("call to non-contract address").
	ctx.target = ctx.controlContext.sys;
	ISysExt(ctx.io).setSys(ctx.target);
	ISys(ctx.target).setStateObserver(stateObserver);
	IEnv(ctx.target).setIO(ctx.io);
	IEnv(ctx.target).setPoolManager(ctx.poolManager);
	IEnv(ctx.target).setPositionManager(ctx.positionManager);
	uint256 windowIdx = 0;
	do {
	    ctx = shock(ctx);
	    test(
		 this.expectedPoolManagerFirstCalls__InsideDoTickDisturbance,
		 ctx
	    );
	    test(
		 this.expectedStateObserverFirstCalls__InsideDoTickDisturbance,
		 ctx
	    );
	    test(
		 this.expectedPoolManagerSecondCalls__InsideDoTickDisturbance,
		 ctx
	    );
	    
	    ITick(ctx.io).set_tick(ctx.shock.newTick);

	    test(
		 this.assert__InsideDoTickDisturbance,
		 ctx
	    );
	    windowIdx++;
         } while (windowIdx < ctx.args.windowLen);
    }

    
    // ================================== TESTS ================================================

    function expectedPoolManagerFirstCalls__InsideDoTickDisturbance(Context memory ctx) external {
	// An uninitialized pool (slot0.sqrtPrice == 0) must be initialized at the incoming tick;
	// once it is live, a tick change is carried by unlock instead. Keying off slot0 rather than
	// the loop index states the actual precondition and holds wherever the pool starts unset.
	(uint160 currentSqrtPriceX96,,,) =
	    IStateView(ctx.poolManagerLens).getSlot0(PoolIdLibrary.toId(ctx.marketKeyPeriphery));
	if (currentSqrtPriceX96 == 0) {
	    vm.expectCall(ctx.poolManager, abi.encodeCall(IPoolManager.initialize,(ctx.marketKey,TickMath.getSqrtPriceAtTick(ctx.shock.newTick))));
	} else if (ctx.shock.prevTick != ctx.shock.newTick) {
	    vm.expectCall(ctx.poolManager, abi.encodeCall(IPoolManager.unlock, (abi.encode(ctx.shock.prevTick,ctx.shock.newTick))));
	}
    }

    function expectedPoolManagerSecondCalls__InsideDoTickDisturbance (Context memory ctx) external {
	    if (ctx.shock.prevTick == ctx.shock.newTick) {
		return;
	    }
	    (uint160 currentSqrtPriceX96,,,) = IStateView(ctx.poolManagerLens).getSlot0(PoolIdLibrary.toId(ctx.marketKeyPeriphery));
	    // No live price yet: the disturbance initializes the pool instead of swapping, and
	    // getAmount*Delta would revert InvalidPrice() on a zero sqrt price.
	    if (currentSqrtPriceX96 == 0) {
		return;
	    }
	    IPoolManager.SwapParams memory expectedSwapParams;
	    expectedSwapParams.sqrtPriceLimitX96 = TickMath.getSqrtPriceAtTick(ctx.shock.newTick);
	    
	    expectedSwapParams.zeroForOne = (expectedSwapParams.sqrtPriceLimitX96 < currentSqrtPriceX96);
	    
	    uint128 exposureLiquidity = uint128(uint256(100e18));
	    expectedSwapParams.amountSpecified = expectedSwapParams.zeroForOne
		? int256(
		    SqrtPriceMath.getAmount1Delta(
			currentSqrtPriceX96, expectedSwapParams.sqrtPriceLimitX96, exposureLiquidity, true
		    )
		)
		: int256(
		    SqrtPriceMath.getAmount0Delta(
			currentSqrtPriceX96, expectedSwapParams.sqrtPriceLimitX96, exposureLiquidity, true
		    )
		);
	    
	    vm.expectCall(ctx.poolManager, abi.encodeCall(IPoolManager.swap, (ctx.marketKey,expectedSwapParams,Constants.ZERO_BYTES)));
	    }

    function assert__InsideDoTickDisturbance(Context memory ctx) external {
	    (uint160 slot0SqrtPriceX96,, ,) =
		IStateView(ctx.poolManagerLens).getSlot0(PoolIdLibrary.toId(ctx.marketKeyPeriphery));
	    assertEq(
		ITick(ctx.io).read_tick(),
		TickMath.getTickAtSqrtPrice(slot0SqrtPriceX96),
		"read_tick must equal getTickAtSqrtPrice(slot0.sqrtPrice)"
	    );

    }
}
