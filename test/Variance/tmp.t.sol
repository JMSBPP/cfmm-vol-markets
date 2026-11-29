// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {VolatilityOracleTest} from "volatility-oracle-plugin/AlgebraVolatilityOracleTest.sol";
import {Test} from "forge-std/Test.sol";
import {console2} from "forge-std/console2.sol";
contract tmp is VolatilityOracleTest {
    function setUp() public {}

    function test_placeholder() external {
	console2.log("VolatilityOracleCodeSize:", address(new VolatilityOracleTest()).code.length);
 }
}
 
