// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {Test} from "forge-std/Test.sol";
import {console2} from "forge-std/console2.sol";


import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";


import {SfpmBytecodeDeployer} from "@panoptic-integration/base/SfpmBytecodeDeployer.sol";
import {NoFeeVarianceClaimBuilderPermissions} from "@uniswap-v4-integration/Permissions.sol";
import {HookDeployer} from "@uniswap-v4-integration/base/HookDeployer.sol";

import {IObserver} from "@type-interfaces/sys/IObserver.sol";
import {ICommander} from "@type-interfaces/sys/ICommander.sol";


import {ITick, MIN_TICK, MAX_TICK, normTickVal, usableMin, usableMax} from "@type-interfaces/cfmm_types/ITick.sol";
import {ITickSpacing, MAX_TICK_SPACING} from "@type-interfaces/cfmm_types/ITickSpacing.sol";

import {IInputVariance} from "@type-interfaces/Variance/IInputVariance.sol";

import {IWindow} from "@type-interfaces/time/IWindow.sol";
import {IApp} from "@app/IApp.sol";
import {IPoolManager} from "v4-core/interfaces/IPoolManager.sol";
import {PoolKey} from "v4-core/types/PoolKey.sol";
import {Currency} from "v4-core/types/Currency.sol";
import {IHooks} from "v4-core/interfaces/IHooks.sol";

import {Deployers} from "v4-core-test/utils/Deployers.sol";
import {Constants} from "v4-core-test/utils/Constants.sol";

import {StateView} from "v4-periphery/lens/StateView.sol";
import {IStateView} from "v4-periphery/interfaces/IStateView.sol";
import {IPoolManager as IPoolManagerPeriphery, PoolId} from "v4-periphery/interfaces/IStateView.sol";

import {PoolKey as PoolKeyPeriphery} from "v4-periphery/lens/ReservesLens.sol";
import {Currency as CurrencyPeriphery} from "v4-periphery/PositionDescriptor.sol";
import {IHooks as IHooksPeriphery} from "v4-periphery/libraries/PathKey.sol";
import {PoolIdLibrary} from "v4-periphery/lens/ReservesLens.sol";
import {TickMath} from "v4-core/libraries/TickMath.sol";
import {FixedPointMathLib} from "solady/utils/FixedPointMathLib.sol";
import {SafeCastLib} from "solady/utils/SafeCastLib.sol";
import {FullMath} from "v4-core/libraries/FullMath.sol";
import { UD60x18 ,ud } from "@prb/math/UD60x18.sol";

import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {TickPath, GBMParams, newTickPath, nextGBM, tickOnPath, localVarianceFromGBM} from "@test/utils/RandomPathGenerator.sol";

import {SafeCastLib} from "solady/utils/SafeCastLib.sol";
import {IEnv} from "@app/IEnv.sol";
import {ISysExt} from "@type-interfaces/sys/ISysExt.sol";
import {ISys} from "@type-interfaces/sys/ISys.sol";

uint256 constant INIT_SEED = 42;
/// @dev Default \(\sigma_{GBM}\) when the context does not set one: 0.5 of log-price per step
Float constant GBM_VOLATILITY = FloatLib.HALF;
uint160 constant DEFAULT_INIT_PRICE = Constants.SQRT_PRICE_1_1;
uint8 constant VEGOID_DEFAULT = 8;

function  emptyMarketKey() pure returns (PoolKey memory marketKey) {
    marketKey = PoolKey(Currency.wrap(address(0x00)),Currency.wrap(address(0x00)),uint24(0),int24(0),IHooks(address(0x00)));
}
function emptyMarketKeyPeriphery () pure returns (PoolKeyPeriphery memory marketKeyPeriphery) {
    marketKeyPeriphery = PoolKeyPeriphery(CurrencyPeriphery.wrap(address(0x00)),CurrencyPeriphery.wrap(address(0x00)),uint24(0),int24(0),IHooksPeriphery(address(0x00)));
}


function isTokenZero(PoolKey memory key, address _asset) pure returns(bool) {
    return Currency.unwrap(key.currency0) == _asset;
}

function isTokenOne(PoolKey memory key, address _asset) pure returns(bool) {
    return Currency.unwrap(key.currency1) == _asset;
}


uint8 constant ENSEMBLER_NUMBER_ACTUATORS  = uint8(4);

uint256 constant LOCKED_WINDOW_LEN = 5;
UD60x18 constant LOW_IMPLIED_VARIANCE = UD60x18.wrap(825272784893893846); 
    uint256 constant ONE_DAY_WINDOW = 86400;

   
    uint256 constant Q96 = 1 << 96;
    uint256 constant UD60X18_BASE = 1e18;

    // Plank `LN_10001_UD60x18()` (src/utils/numerics/UD60x18.plk).
    // Single power, NOT squared: Premia `getVolatility` returns an annualized
    // VOLATILITY (`(w / timeToMaturity).sqrt()`), which is linear in the
    // log-return gamma = delta_i * ln(1.0001). The squared factor belongs to a
    // VARIANCE (the realized u88 leg).
    uint256 constant LN_10001 = 99_995_000_333_302;
    // Smallest tick whose price is still representable as a NON-ZERO UD60x18 word.
    //   floor(1.0001^t * 1e18) >= 1  <=>  t >= -ln(1e18)/ln(1.0001) = -414486.04
    // Verified empirically against the Premia reference: -414487 -> word 0,
    // -414486 -> word 1. Below this, Premia reverts VolatilityOracle__StrikeIsZero
    // and the observer surfaces FailedToQueryImpliedVarianceOnPremia. Both Plank
    // and the Solidity helper agree on the underflow; it is a genuine UD60x18
    // representability limit, not a conversion bug.
 
   int24 constant MIN_PRICE_REPRESENTABLE_TICK = -414486;
 
interface IMarketBuilder {
    function setPair(address,address,bool) external;
}

interface IMarketLens {
    function getMarketKey() external returns(bytes memory);
}




struct FuzzInputsCommon {
    uint256 windowLen; // \(T\)
    uint24 tickSpacing;  // \(\Delta_i\)
    UD60x18 inputVarianceVal; // \(\sigma_K\)
    int24 tickStrike;  // \(i_K\)
    uint24 premiumRate; // \(\phi\)
}
    


    /* IInputVariance.VarianceContractInputTerms varianceContractInputTerms;} */

function emptyVarianceContractInputTerms () pure returns(IInputVariance.VarianceContractInputTerms memory) {
    return IInputVariance.VarianceContractInputTerms({
	expiration: IInputVariance.Expiration({
	    periodCount: 0,
	    timePeriod: IInputVariance.TimePeriods.Seconds
	    }),
	target: uint256(0x00)
	});
}

function emptyArgs () pure returns(FuzzInputsCommon memory args) {args.windowLen = 0; args.tickSpacing = uint24(0); args.inputVarianceVal = ud(0); args.tickStrike = int24(0); args.premiumRate = uint24(0);}

/* args.varianceContractInputTerms = emptyVarianceContractInputTerms();} */

struct TickDisturbance {int24 prevTick;int24 newTick;}    

function emptyTickDisturbance () pure returns(TickDisturbance memory resTickDisturbance) {
    resTickDisturbance = TickDisturbance(int24(0),int24(0));
}


struct ControlContext {
    address sys;
    address observer;
    address commander;
}

enum StochasticProcessType {
    NONE,
    GBM,
    CEV
}

struct Context {
    address io;
    address poolManager;
    address poolManagerLens;
    address positionManager;
    address target;
    bool doneIterating;
    ControlContext controlContext;
    FuzzInputsCommon args;
    TickDisturbance shock;
    StochasticProcessType processTag;
    // \(\sigma_{GBM}\) of the log-price per step
    Float gbmVolatility;
    // \(\sigma_{loc}^2\) in ticks^2 per step, indexed by StochasticProcessType
    Float[3] localVariance;
    PoolKey marketKey;
    PoolKeyPeriphery marketKeyPeriphery;
    bytes additionalContext;
}

function emptyControlContext () pure returns (ControlContext memory controlCtx){
    controlCtx = ControlContext(address(0x00), address(0x00), address(0x00));
}

function empty () pure returns (Context memory ctx) {
    ctx = Context(address(0x00),address(0x00),address(0x00),address(0x00),address(0x00),false,emptyControlContext(),emptyArgs(),emptyTickDisturbance(),StochasticProcessType.NONE , FloatLib.ZERO, [FloatLib.ZERO, FloatLib.ZERO, FloatLib.ZERO], emptyMarketKey(),emptyMarketKeyPeriphery (), bytes(""));
}


uint256 constant ANVIL_CHAIN_ID = 31337;
address constant SYSTEM = 0x8888888888888888888888888888888888888888;
// cast keccak "Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)"
uint256 constant SWAP_TOPIC = 0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f;

error LocalVarianceNotImplemented(StochasticProcessType processTag);

/// @dev \(\sigma_{loc}^2\) at the state before the disturbance. Constant for GBM; CEV will read `shock.prevTick`.
function localVariance(Context memory ctx, TickDisturbance memory) pure returns (Float) {
    if (ctx.processTag != StochasticProcessType.GBM) revert LocalVarianceNotImplemented(ctx.processTag);
    return ctx.localVariance[uint8(ctx.processTag)];
}

contract BaseTest is PlankTestBase, Deployers, HookDeployer {
        address main = makeAddr("cfmm-vol-markets.main");
	address system = makeAddr("cfmm-vol-markets.sys");
	address stateObserver = makeAddr("cfmm-vol-markets.stateObserver");
	address commander = makeAddr("cfmm-vol-markets.commander");
	address poolManager;
	address positionManager;
	address poolManagerLens;
	address underlying = makeAddr("cfmm.vol-markets.underlying");
	address numeraire =  makeAddr("cfmm.vol-markets.numeraire");
	
	Context globalContext;
	ControlContext controlContext;
	TickPath tickPath;

	function initControlContext () public returns(ControlContext memory _controlCtx) {
	    deployCodeTo(system, compilePlank("src/sys/sys.plk"));
	    deployCodeTo(stateObserver, compilePlank("src/sys/observer.plk"));
	    deployCodeTo(commander, compilePlank("src/sys/commander.plk"));
	    _controlCtx = ControlContext(system, stateObserver, commander);
	    ISysExt(globalContext.io).setSys(_controlCtx.sys);
	    ISys(_controlCtx.sys).setStateObserver(_controlCtx.observer);
	    ISysExt(_controlCtx.observer).setSys(_controlCtx.sys);
	    // ISysSetter(_controlCtx.commander).setSys(_controlCtx.sys);
	    IEnv(_controlCtx.sys).setIO(globalContext.io);
	    IEnv(_controlCtx.sys).setPoolManager(globalContext.poolManager);
	    IEnv(_controlCtx.sys).setPositionManager(globalContext.positionManager);
	    
	}
	
	modifier TickAlignmentContext (Context memory ctx) {
	    
	    IEnv(ctx.target).setIO(ctx.io);
	    _;
	}

	function initContextIntegrations () public returns(Context memory ctx) {
	    deployCodeTo(main, compilePlank("src/Main.plk"));
	    globalContext.io = main;
	    deployFreshManager();

	    globalContext.poolManager = address(manager);
	    globalContext.positionManager = SfpmBytecodeDeployer.deploy(
	    vm, manager, 2100000000000000000000, 2100000000000000000000, 10000);
	    globalContext.poolManagerLens = address(new StateView(IPoolManagerPeriphery(address(manager))));
	    ctx = globalContext;

	}

	modifier InitializedMarket (Context memory ctx) {
	    	int24 initTick = TickMath.getTickAtSqrtPrice(DEFAULT_INIT_PRICE);
		ITick(ctx.io).set_tick(initTick);
	    _;
	}
 
	modifier FullContext (Context memory ctx) {
	    IEnv(ctx.io).setPair(underlying,numeraire,true);
	    IEnv(ctx.io).setPoolManager(ctx.poolManager);
	    IEnv(ctx.io).setPositionManager(ctx.positionManager);
	    PoolKey memory marketKey = abi.decode(IEnv(ctx.io).getMarketKey(), (PoolKey));
	    PoolKeyPeriphery memory marketKeyPeriphery = abi.decode(IEnv(ctx.io).getMarketKey(), (PoolKeyPeriphery));
	    globalContext.marketKey = marketKey;
            globalContext.marketKeyPeriphery = marketKeyPeriphery;
	    _;
	}

	modifier GBM(Context memory ctx) {
	    globalContext = ctx;
	    globalContext.processTag = StochasticProcessType.GBM;
	    if (FloatLib.isZero(ctx.gbmVolatility)) globalContext.gbmVolatility = GBM_VOLATILITY;
	    globalContext.localVariance[uint8(StochasticProcessType.GBM)] = localVarianceFromGBM(globalContext.gbmVolatility);
	    // reproducible, but different for each fuzzed market
	    tickPath = newTickPath(uint256(keccak256(abi.encode(INIT_SEED, ctx.args))), ITick(ctx.io).read_tick());
	    _;
	}
	
	modifier FixedImpliedVariance (Context memory ctx, UD60x18 inputVariance ,uint256 windowLen) {
	    IWindow(ctx.io).set_window(windowLen);
	    uint256 expirationWindowData = IObserver(ctx.controlContext.observer).windowDelta(IWindow.WindowDeltaType.Seconds);
	    ICommander(ctx.controlContext.commander).inputVariance(inputVariance, expirationWindowData);


	    _;
	}
	modifier FixedWindow(Context memory ctx, uint256 windowLen) {
	    IWindow(ctx.io).set_window(windowLen);
	    _;
	}
	function setWindow (FuzzInputsCommon memory args) internal returns (Context memory ctx) {
	    	    ctx = globalContext;
	            ctx.args.windowLen = bound(args.windowLen, 1, 5);
		    IWindow(ctx.io).set_window(ctx.args.windowLen);
	}

        function setMarket (FuzzInputsCommon memory args) internal returns (Context memory ctx){
	            ctx = globalContext;
	            ctx.args.windowLen = bound(args.windowLen, 1, 5);
		    IWindow(ctx.io).set_window(ctx.args.windowLen);
		    ctx.args.tickSpacing = uint24(bound(args.tickSpacing, 60, MAX_TICK_SPACING));
		    ITickSpacing(ctx.io).set_tick_spacing(ctx.args.tickSpacing);
		    ctx.marketKey.tickSpacing = int24(ITickSpacing(ctx.io).read_tick_spacing());
	}

	function setMarketFixedTickSpacing(FuzzInputsCommon memory args, uint24 tickSpacing)
	    internal
	    returns(Context memory ctx) {
	       ctx = globalContext;
	       ctx.args.windowLen = bound(args.windowLen, 1, 5);
	       IWindow(ctx.io).set_window(ctx.args.windowLen);
	       ctx.args.tickSpacing = tickSpacing;
	       ITickSpacing(ctx.io).set_tick_spacing(ctx.args.tickSpacing);
	       ctx.marketKey.tickSpacing = int24(ITickSpacing(ctx.io).read_tick_spacing());
	}

	error FailedToDeployUniswapV4Hook();
	function setUp() public virtual {
	   initContextIntegrations();
	    globalContext.controlContext = initControlContext();

	   
	}

        modifier SaveContext(Context memory ctx) {
	    address[] memory contextToPersist = new address[](7);
	    contextToPersist[0] = ctx.io;
	    contextToPersist[1] = ctx.poolManager;
	    contextToPersist[2] = ctx.positionManager;
	    // todo: We can eventually need to persist the token addresses on the marketKey
	    contextToPersist[3] = ctx.controlContext.sys;
	    contextToPersist[4] = ctx.controlContext.observer;
	    vm.makePersistent(contextToPersist);
	    _;
	}

	function deployUniswapV4Hook(string memory path) internal returns(address hookDeployed) {
	    (bool succ, address _tmp,) = deployHook(
					       compilePlank(path),
					       CREATE2_FACTORY,
					       NoFeeVarianceClaimBuilderPermissions
	    );
	    if (succ) { hookDeployed = _tmp;}
	    if (hookDeployed == address(0x00)) { revert FailedToDeployUniswapV4Hook();}
	    return hookDeployed;
	}


       /// @dev Drift and volatility of the log-price for each step of the path
       function GBMParamsOnContext (Context memory ctx) internal pure returns(GBMParams memory) {
	   return GBMParams({drift: FloatLib.ZERO, volatility: ctx.gbmVolatility});
        }

       function shock(Context memory ctx) internal returns(Context memory resCtx){
	    resCtx = ctx;
	    // This is the case of constant variance
	    int24 tickOnRun;
	    if (ctx.processTag == StochasticProcessType.GBM) {
		tickPath = nextGBM(tickPath, GBMParamsOnContext(ctx));
		tickOnRun = tickOnPath(tickPath);
	    }
	    // TODO: The case for CEV
	    else {
		int256 tickSeed = vm.randomInt();
		tickOnRun = SafeCastLib.toInt24(bound(int256(tickSeed),int256(MIN_TICK),int256(MAX_TICK)));
	    }

	    int24 newTick = normTickVal(tickOnRun, ITickSpacing(ctx.io).read_tick_spacing());
	    int24 prevTick =  ITick(ctx.io).read_tick();
	    resCtx.shock = TickDisturbance(prevTick,newTick);
	    
    }

    /* function beforeShock */
    /* function afterShock()	 */
    /* 	function shockPath(Context memory ctx, function (bytes memory) external returns(bytes memory)) internal { */
    /* 	uint256 windowIdx = 0; */
    /* 	do { */
	    
    /* 	    windowIdx++; */
    /* 	} while (windowIdx <= ctx.args.windowLen); */
	
    /* } */

    function genTickStrike (Context memory ctx) internal returns(Context memory){ 
	Context memory resCtx = ctx;
		   // Restrict to strikes the UD60x18 -> Premia pipeline can represent. Kept
       // local to this test: `genTickStrike` spans the full usable tick range,
       // which is wider than a non-zero UD60x18 price.
       int24 lo = usableMin(int24(ctx.args.tickSpacing));
       if (lo < MIN_PRICE_REPRESENTABLE_TICK) {
	   lo = MIN_PRICE_REPRESENTABLE_TICK;
       }
	resCtx.args.tickStrike = int24(bound(vm.randomInt(), int256(lo), int256(usableMax(int24(resCtx.args.tickSpacing)))));
	return resCtx;
    }

    ///@dev error to supply
    error RevertWithFailureStatus(bool status);
    error DifferentialTestAssertionFailed();

    // slot where HEVM stores a bool representing whether or not an assertion has failed
    bytes32 HEVM_FAILED_SLOT = bytes32("failed");

    // hash of the bytes surfaced by `revert RevertWithFailureStatus(false)`
    bytes32 PASSING_HASH = keccak256(
        abi.encodeWithSelector(RevertWithFailureStatus.selector, false)
    );

    ///@dev reverts after function body with HEVM failure status, which clears all state changes
    ///     but still surfaces assertion failure status.
    modifier stateless() {
        _;
        revert RevertWithFailureStatus(readHevmFailureSlot());
    }

    ///@dev revert if the supplied bytes do not match the expected "passing" revert bytes
    function assertPass(bytes memory reason) internal view {
        // hash the reason and compare to the hash of the passing revert bytes
        if (keccak256(reason) != PASSING_HASH) {
            revert DifferentialTestAssertionFailed();
        }
    }

    ///@dev read the failure slot of the HEVM using the vm.load cheatcode
    ///     Returns true if there was an assertion failure. recorded.
    function readHevmFailureSlot() internal view returns (bool) {
        return vm.load(address(vm), HEVM_FAILED_SLOT) == bytes32(uint256(1));
    }

    function test(function(Context memory) external fn, Context memory context)
        internal
    {
        try fn(context) { }
        catch (bytes memory reason) {
            assertPass(reason);
        }
    }

    // additional helpers
    function assertBetween(uint256 actual, uint256 min, uint256 max) internal pure {
	assertGe(actual, min, "Value below lower bound");
	assertLe(actual, max, "Value above upper bound");
    }

       
}

