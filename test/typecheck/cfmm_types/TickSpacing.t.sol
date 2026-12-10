// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;
import {PlankTestBase} from "@plank-integration/base/PlankTestBase.sol";
import {SafeCastLib} from "solady/utils/SafeCastLib.sol";
import {Deployers} from "v4-core-test/utils/Deployers.sol";
import {SfpmBytecodeDeployer} from "@panoptic-integration/base/SfpmBytecodeDeployer.sol";
import "@type-interfaces/cfmm_types/ITickSpacing.sol";

interface IEnv {
    function setPoolManager(address) external;
    function setPositionManager(address) external;
}

// TODO: This needs to use BaseTest
contract TickSpacingTest is PlankTestBase, Deployers {
    address main;
    address poolManager;
    address positionManager;
    
    function setUp() public {
	deployFreshManager();
	poolManager = address(manager);
	positionManager = SfpmBytecodeDeployer.deploy(
	    vm, manager, 2100000000000000000000, 2100000000000000000000, 10000
	);
	main = deployPlank("src/Main.plk");
	IEnv(main).setPoolManager(poolManager);
	IEnv(main).setPositionManager(positionManager);
	vm.makePersistent(main);
    }

    modifier whenSet_tick_spacingIsCalled() {
        _;
    }

    function test_WhenTheTickSpacingCalldataIsBetweenMIN_TICK_SPACINGAndMAX_TICK_SPACING(uint24 tickSpacing)
        external
        whenSet_tick_spacingIsCalled
    {
        uint24 tickSpacingCalldata = uint24(bound(uint256(tickSpacing),uint256(MIN_TICK_SPACING),uint256(MAX_TICK_SPACING)));
        // It should set tickSpacingVal to tickSpacingCalldata.
	ITickSpacing(main).set_tick_spacing(tickSpacingCalldata);
	uint24 tickSpacingStoredVal = SafeCastLib.toUint24(uint256(vm.load(main,TICK_SPACING_SLOT)));
	assertEq(tickSpacingStoredVal,tickSpacingCalldata);

    }

    function test_WhenTheTickSpacingCalldataIsGreaterThanMAX_TICK_SPACING(uint24 tickSpacing) external whenSet_tick_spacingIsCalled {
        uint24 tickSpacingCalldata = uint24(bound(uint256(tickSpacing),uint256(MAX_TICK_SPACING + 1),uint256(type(uint24).max)));
	
        // It should set the tickSpacingVal to MAX_TICK_SPACING.
	 ITickSpacing(main).set_tick_spacing(tickSpacingCalldata);
	uint24 tickSpacingStoredVal = SafeCastLib.toUint24(uint256(vm.load(main,TICK_SPACING_SLOT)));
	assertEq(tickSpacingStoredVal,MAX_TICK_SPACING);
	// TODO: Below is unimplemented/untested
        // It should log "tickSpacingCalldata out of bounds:: set to MAX_TICK_SPACING".
    }

    function test_WhenTheTickSpacingCalldataIsZero(uint24 tickSpacing) external whenSet_tick_spacingIsCalled {
	uint24 tickSpacingCalldata = uint24(bound(uint256(tickSpacing),uint256(type(uint24).min),uint256(MIN_TICK_SPACING)));
	// It should set the tickSpacingVal to MIN_TICK_SPACING.
	ITickSpacing(main).set_tick_spacing(tickSpacingCalldata);
	uint24 tickSpacingStoredVal = SafeCastLib.toUint24(uint256(vm.load(main,TICK_SPACING_SLOT)));
	assertEq(tickSpacingStoredVal,MIN_TICK_SPACING);
	// TODO: Below is unimplemented/untested

	// It should log "tickSpacingCalldata out of bounds:: set to MIN_TICK_SPACING".
    }

    function test_ReadTickSpacingLoadsTickSpacingFromStorage(uint24 tickSpacing) external {
	ITickSpacing(main).set_tick_spacing(tickSpacing);
	uint24 tickSpacingStoredVal = SafeCastLib.toUint24(uint256(vm.load(main,TICK_SPACING_SLOT)));
	assertEq(tickSpacingStoredVal, ITickSpacing(main).read_tick_spacing());
    }
}

