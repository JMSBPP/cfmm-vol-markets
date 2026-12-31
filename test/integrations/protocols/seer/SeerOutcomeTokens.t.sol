// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import {Test} from "forge-std/Test.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {
    Seer, SeerDeployer, ISeerMarket, IRealityETH, IOutcomeToken, createAIIndexMarket, createUnemploymentMarket,
    outcomeToken, splitInto, LOW, HIGH, INVALID, QUESTIONS_OPEN, QUESTION_TIMEOUT, MIN_BOND
} from "./base/SeerDeployer.sol";

/// @notice Seer's own contracts, on the two markets of the AI / unemployment pool.
contract SeerOutcomeTokensTest is Test {
    uint256 constant AMOUNT = 1000e18;

    Seer seer;
    MockERC20 collateral;
    ISeerMarket aiIndex;
    ISeerMarket unemployment;
    address holder = makeAddr("holder");

    function setUp() public {
	collateral = new MockERC20("Savings xDAI (mock)", "sDAI", 18);
	seer = SeerDeployer.deploy(vm, address(collateral));
	aiIndex = createAIIndexMarket(seer);
	unemployment = createUnemploymentMarket(seer);
    }

    function hold(ISeerMarket market) internal {
	collateral.mint(holder, AMOUNT);
	vm.startPrank(holder);
	collateral.approve(address(seer.router), AMOUNT);
	splitInto(seer, market, AMOUNT);
	vm.stopPrank();
    }

    function answer(ISeerMarket market, uint256 value) internal {
	vm.warp(QUESTIONS_OPEN);
	seer.reality.submitAnswer{value: MIN_BOND}(market.questionsIds()[0], bytes32(value), 0);
	vm.warp(block.timestamp + QUESTION_TIMEOUT);
	market.resolve();
    }

    function redeem(ISeerMarket market, uint256 outcome) internal returns (uint256) {
	uint256 before = collateral.balanceOf(holder);
	uint256[] memory outcomes = new uint256[](1);
	uint256[] memory amounts = new uint256[](1);
	(outcomes[0], amounts[0]) = (outcome, AMOUNT);
	vm.startPrank(holder);
	outcomeToken(market, outcome).approve(address(seer.router), AMOUNT);
	seer.router.redeemPositions(address(collateral), address(market), outcomes, amounts);
	vm.stopPrank();
	return collateral.balanceOf(holder) - before;
    }

    function test__unit__EveryOutcomeIsItsOwnERC20() external view {
	assertEq(outcomeToken(aiIndex, HIGH).symbol(), "AI_UP");
	assertEq(outcomeToken(unemployment, HIGH).symbol(), "UNEMP_HIGH");
	assertEq(outcomeToken(aiIndex, INVALID).symbol(), "SER-INVALID");
	assertEq(outcomeToken(aiIndex, HIGH).decimals(), 18);
	assertNotEq(address(outcomeToken(aiIndex, HIGH)), address(outcomeToken(aiIndex, LOW)));
	assertNotEq(address(outcomeToken(aiIndex, HIGH)), address(outcomeToken(unemployment, HIGH)));
    }

    function test__unit__TokensAreBackedByCollateral() external {
	hold(aiIndex);
	for (uint256 outcome = LOW; outcome <= INVALID; outcome++) {
	    assertEq(outcomeToken(aiIndex, outcome).balanceOf(holder), AMOUNT);
	    assertEq(outcomeToken(aiIndex, outcome).totalSupply(), AMOUNT);
	}
	assertEq(collateral.balanceOf(holder), 0);
	assertEq(collateral.balanceOf(address(seer.conditionalTokens)), AMOUNT);
    }

    /// @dev 189.5 points, on a range of 130 to 300: UP pays 0.35
    function test__unit__AIIndexPaysInProportion() external {
	hold(aiIndex);
	answer(aiIndex, 189.5e18);
	assertApproxEqAbs(redeem(aiIndex, HIGH), 350e18, 1);
	assertApproxEqAbs(redeem(aiIndex, LOW), 650e18, 1);
	assertEq(redeem(aiIndex, INVALID), 0);
    }

    /// @dev 4%, on a range of 2.5% to 8%: High pays 1.5 / 5.5
    function test__unit__UnemploymentPaysInProportion() external {
	hold(unemployment);
	answer(unemployment, 4e18);
	assertApproxEqAbs(redeem(unemployment, HIGH), AMOUNT * 15 / 55, 1);
    }

    /// @dev Unlike the markets listed on Seer today, whose questions are already open to answers
    function test__unit__NobodyCanAnswerEarly() external {
	bytes32 question = aiIndex.questionsIds()[0];
	vm.warp(QUESTIONS_OPEN - 1);
	vm.expectRevert();
	seer.reality.submitAnswer{value: MIN_BOND}(question, bytes32(uint256(189.5e18)), 0);
	vm.warp(QUESTIONS_OPEN);
	seer.reality.submitAnswer{value: MIN_BOND}(question, bytes32(uint256(189.5e18)), 0);
    }
}
