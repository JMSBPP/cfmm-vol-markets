// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import {Vm} from "forge-std/Vm.sol";
import {IERC20Metadata} from "@openzeppelin/contracts/token/ERC20/extensions/IERC20Metadata.sol";

// Seer's own files are pinned to solc 0.8.20 and cannot be imported next to Uniswap V4 (0.8.26). These follow
// lib/seer/contracts/src: Interfaces.sol, Market.sol, MarketFactory.sol, Router.sol and RealityETH-3.0.sol.

interface IOutcomeToken is IERC20Metadata {}

interface ISeerMarket {
    function wrappedOutcome(uint256 index) external view returns (IOutcomeToken wrapped1155, bytes memory data);
    function questionsIds() external view returns (bytes32[] memory);
    function resolve() external;
}

interface ISeerMarketFactory {
    struct CreateMarketParams {
	string marketName;
	string[] outcomes;
	string questionStart;
	string questionEnd;
	string outcomeType;
	uint256 parentOutcome;
	address parentMarket;
	string category;
	string lang;
	uint256 lowerBound;
	uint256 upperBound;
	uint256 minBond;
	uint32 openingTime;
	string[] tokenNames;
    }
    function createScalarMarket(CreateMarketParams calldata params) external returns (address);
}

interface ISeerRouter {
    function splitPosition(address collateralToken, address market, uint256 amount) external;
    function redeemPositions(
	address collateralToken, address market, uint256[] calldata outcomeIndexes, uint256[] calldata amounts
    ) external;
}

interface IRealityETH {
    function submitAnswer(bytes32 questionId, bytes32 answer, uint256 maxPrevious) external payable;
}

struct Seer {
    address collateral;
    address conditionalTokens;
    IRealityETH reality;
    ISeerMarketFactory marketFactory;
    ISeerRouter router;
}

/// @dev Outcomes of a scalar market
uint256 constant LOW = 0;
uint256 constant HIGH = 1;
uint256 constant INVALID = 2;

/// @dev 1 November 2027, once October is over
uint32 constant QUESTIONS_OPEN = 1_825_027_200;
/// @dev As on Gnosis
uint32 constant QUESTION_TIMEOUT = 302_400;
uint256 constant MIN_BOND = 10e18;

/// @dev Deploys Seer without a fork. What Seer builds on comes from `.bytecode/seer` (scripts/export-seer-bytecode.sh),
/// and Seer itself from the build that it publishes in lib/seer.
library SeerDeployer {
    error SeerDeploymentFailed(string name);

    function deploy(Vm vm, address collateral) internal returns (Seer memory seer) {
	address conditionalTokens = create(exported(vm, "ConditionalTokens"), "ConditionalTokens");
	address wrapped1155Factory = create(exported(vm, "Wrapped1155Factory"), "Wrapped1155Factory");
	address reality = create(exported(vm, "RealityETH_v3_0"), "RealityETH_v3_0");
	address market = create(published(vm, "Market"), "Market");
	address realityProxy = create(
	    abi.encodePacked(published(vm, "RealityProxy"), abi.encode(conditionalTokens, reality)), "RealityProxy"
	);
	seer.collateral = collateral;
	seer.conditionalTokens = conditionalTokens;
	seer.reality = IRealityETH(reality);
	// No arbitrator: nobody disputes an answer here
	seer.marketFactory = ISeerMarketFactory(create(abi.encodePacked(
	    published(vm, "MarketFactory"),
	    abi.encode(market, address(0), reality, wrapped1155Factory, conditionalTokens, collateral, realityProxy, QUESTION_TIMEOUT)
	), "MarketFactory"));
	seer.router = ISeerRouter(create(
	    abi.encodePacked(published(vm, "GnosisRouter"), abi.encode(conditionalTokens, wrapped1155Factory)), "GnosisRouter"
	));
    }

    function exported(Vm vm, string memory name) private view returns (bytes memory) {
	return vm.parseBytes(vm.readFile(string.concat(".bytecode/seer/", name, ".bytecode")));
    }

    function published(Vm vm, string memory name) private view returns (bytes memory) {
	return vm.parseJsonBytes(
	    vm.readFile(string.concat("lib/seer/contracts/deployments/gnosis/", name, ".json")), ".bytecode"
	);
    }

    function create(bytes memory initCode, string memory name) private returns (address deployed) {
	assembly { deployed := create(0, add(initCode, 0x20), mload(initCode)) }
	if (deployed == address(0)) revert SeerDeploymentFailed(name);
    }
}

function createScalarMarket(
    Seer memory seer, string memory question, string[2] memory names, uint256 lowerBound, uint256 upperBound
) returns (ISeerMarket) {
    ISeerMarketFactory.CreateMarketParams memory params;
    params.marketName = question;
    params.outcomes = new string[](2);
    params.tokenNames = new string[](2);
    for (uint256 i = 0; i < 2; i++) (params.outcomes[i], params.tokenNames[i]) = (names[i], names[i]);
    params.category = "misc";
    params.lang = "en_US";
    params.lowerBound = lowerBound;
    params.upperBound = upperBound;
    params.minBond = MIN_BOND;
    params.openingTime = QUESTIONS_OPEN;
    return ISeerMarket(seer.marketFactory.createScalarMarket(params));
}

/// @dev Question and range of the market on Seer: 0xc0f82b876905fdf6c4a030798fa45fbfe8ffd211 on Gnosis
function createAIIndexMarket(Seer memory seer) returns (ISeerMarket) {
    return createScalarMarket(
	seer,
	"According to epoch.ai, what will be the highest Epoch Capabilities Index score of any publicly available AI model at 23:59 UTC on October 31, 2027? [points]",
	["AI_DOWN", "AI_UP"], 130e18, 300e18
    );
}

/// @dev Question and range of the market on Seer: 0x1ab27aa4e5b72c13ddb17450c61eab83bcfb477f on Gnosis
function createUnemploymentMarket(Seer memory seer) returns (ISeerMarket) {
    return createScalarMarket(
	seer, "What will the US unemployment rate be in October 2027 according to BLS? [%]",
	["UNEMP_LOW", "UNEMP_HIGH"], 2.5e18, 8e18
    );
}

function outcomeToken(ISeerMarket market, uint256 outcome) view returns (IOutcomeToken token) {
    (token,) = market.wrappedOutcome(outcome);
}

/// @dev One of each outcome per unit of collateral. The caller must have approved the router.
function splitInto(Seer memory seer, ISeerMarket market, uint256 amount) {
    seer.router.splitPosition(seer.collateral, address(market), amount);
}
