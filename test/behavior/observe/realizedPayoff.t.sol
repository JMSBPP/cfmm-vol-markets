// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import "@cfmm-vol-markets/BaseTest.t.sol";


import {ISemiFungiblePositionManager}
from "panoptic-v2-core/contracts/interfaces/ISemiFungiblePositionManager.sol";
import {SwapMath} from "v4-core/libraries/SwapMath.sol";

uint24 constant LOCKED_TICK_SPACING = 60;
uint256 constant LOCKED_WINDOW_LEN = 5;
uint8 constant DEFAULT_VEGOID = 2;
uint256 constant CALL = 0;
uint256 constant SHORT = 0;

interface IController {
    function setController(address) external;
}
interface IPremiumReader {
    function assetPremiumTrackedOnOptionClearingHouseWithInstrument(address) external returns (uint128);
    function assetPremium(address) external returns(uint128);
}

interface IPremiumRateSetter {
    function setPremiumRate(uint24) external;
}

interface IPremiumRate {
    function readPremiumRate() external returns (uint24);
}

interface IInstrumentEngine {
    function startReplication() external;
}

contract ObserveRealizedPayoffTest is BaseTest {
    using PoolIdLibrary for PoolKey;


    // todo: This is to be replaced by premiumController
    address noFeeVarianceClaimController;
 
    function setUp() public override {
	super.setUp();
        deployCodeTo(underlying, compilePlank("src/utils/Token/Transfer.plk"));
        deployCodeTo(numeraire, compilePlank("src/utils/Token/Transfer.plk"));
        (bool succ, address _tmp,) = deployHook(
            compilePlank("src/sys/controller.plk"),
            CREATE2_FACTORY,
            NoFeeVarianceClaimBuilderPermissions
        );
        if (succ) {
            noFeeVarianceClaimController = _tmp;
	    IController(globalContext.io).setController(noFeeVarianceClaimController);
	    IEnv(noFeeVarianceClaimController).setPoolManager(globalContext.poolManager);
        }
    }

    
    modifier FixedTickSpacing(Context memory ctx){
	ITickSpacing(ctx.io).set_tick_spacing(LOCKED_TICK_SPACING);
	ctx.args.tickSpacing = LOCKED_TICK_SPACING;
	_;
    }

    modifier FixedWindowLen(Context memory ctx) {
	IWindow(ctx.io).set_window(LOCKED_WINDOW_LEN);
	ctx.args.windowLen = LOCKED_WINDOW_LEN;
	_;
    }

    struct Instrument {
	uint128 exposure;
	int24 lowerBound;
	int24 upperBound;
    }
	
    function FullRangeInstrument () internal pure returns (Instrument memory instrument)

    {
	instrument = Instrument(0,int24(-27060),int24(27060));
    }
    // \(\forall \phi : \Phi \mid \cdots \)
    function ForAllPremiumRatesOnReplicationStartedObserverTracksPanopticRealizedPayoff(Context memory ctx) external FullContext(ctx) FixedTickSpacing(ctx) FixedWindowLen(ctx) {
	uint256 windowIdx = 0;
	do {
	    ctx = shock(ctx);
            ITick(ctx.io).set_tick(ctx.shock.newTick);
	  (uint128 optionClearingHouseReturnedPremium0, uint128 optionClearingHouseReturnedPremium1) = ISemiFungiblePositionManager(ctx.positionManager)
                .getAccountPremium(
				   abi.encode(ctx.marketKey),
                    ctx.io,
                    CALL,
				   FullRangeInstrument().lowerBound,
				   FullRangeInstrument().upperBound,
                    ctx.shock.newTick,
                    SHORT,
                    DEFAULT_VEGOID
                );
	  (,,, uint24 lpFee) = IStateView(ctx.poolManagerLens).getSlot0(ctx.marketKey.toId());
            assertEq(IPremiumRate(ctx.io).readPremiumRate(), lpFee);
	    // TODO: This is tmp as the commented assertions are the intended ones
	    if ((ctx.shock.prevTick != ctx.shock.newTick) && (lpFee > 0)) {
		if (optionClearingHouseReturnedPremium0 == 0) {
		   assertGt(optionClearingHouseReturnedPremium1,0);

		} else if (optionClearingHouseReturnedPremium1 == 0) {
		    assertGt(optionClearingHouseReturnedPremium0, 0);
		}
	    }
	    windowIdx++;
	} while (windowIdx <= LOCKED_WINDOW_LEN);
	    /* assertEq(IPremiumReader(ctx.io).assetPremiumTrackedOnOptionClearingHouseWithInstrument(Currency.unwrap(ctx.marketKey.currency0)),optionClearingHouseReturnedPremium0); */
	    /* assertEq(IPremiumReader(ctx.io).assetPremiumTrackedOnOptionClearingHouseWithInstrument(Currency.unwrap(ctx.marketKey.currency1)),optionClearingHouseReturnedPremium1); */
   }

    
    // Premium --> Instrument
    // TODO: This needs refactoring considering the BaseTest newest available helpers
    function test__fuzz__ForAllPremiumRatesOnReplicationStartedObserverTracksPanopticRealizedPayoff(FuzzInputsCommon memory args)
	external
    {
	Context memory ctx = globalContext;
	args.premiumRate = uint24(bound(args.premiumRate, 0, SwapMath.MAX_SWAP_FEE - 1));
	IPremiumRateSetter(ctx.io).setPremiumRate(args.premiumRate);
	args.premiumRate = IPremiumRate(ctx.io).readPremiumRate();
	// FixedTickSpacing (below) writes LOCKED_TICK_SPACING to storage; seed the same value
	// here so marketKey.tickSpacing matches storage rather than reading an unset 0,
	// which reverts TickSpacingNotOnStorage.
	ITickSpacing(ctx.io).set_tick_spacing(LOCKED_TICK_SPACING);
	args.tickSpacing = ITickSpacing(ctx.io).read_tick_spacing();

	// Wire the market environment, then refresh the market key from storage. FullContext (on
	// the property below) only runs inside test(), so before this the stored positionManager is
	// address(0) (initializeAMMPool yields market id 0 -> startReplication MarketNotAssigned),
	// and globalContext carries an empty pair, so a key copied earlier has zero currencies and
	// toId() addresses a pool that was never initialized (slot0 reads back 0).
	IMarketBuilder(ctx.io).setPair(underlying, numeraire, true);
	IEnv(ctx.io).setPoolManager(ctx.poolManager);
	IEnv(ctx.io).setPositionManager(ctx.positionManager);
	ctx.marketKey = abi.decode(IMarketLens(ctx.io).getMarketKey(), (PoolKey));
	ctx.marketKeyPeriphery = abi.decode(IMarketLens(ctx.io).getMarketKey(), (PoolKeyPeriphery));

	ctx.marketKey.tickSpacing = int24(args.tickSpacing);
	ctx.marketKey.hooks =  IHooks(noFeeVarianceClaimController);
	ctx.marketKey.fee = args.premiumRate;
	ctx.marketKeyPeriphery.tickSpacing = int24(args.tickSpacing);
	ctx.marketKeyPeriphery.fee = args.premiumRate;
	ctx.marketKeyPeriphery.hooks = IHooksPeriphery(noFeeVarianceClaimController);
	
	int24 initTick = TickMath.getTickAtSqrtPrice(DEFAULT_INIT_PRICE);
        ITick(ctx.io).set_tick(initTick);
	
        IInstrumentEngine(ctx.io).startReplication();
	ctx.args = args;
	test(
		 this.ForAllPremiumRatesOnReplicationStartedObserverTracksPanopticRealizedPayoff,
		 ctx
        );
    }
    

}
