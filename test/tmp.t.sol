// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {Test} from "forge-std/Test.sol";
import {console2} from "forge-std/console2.sol";
import {UD60x18, ud} from "@prb/math/UD60x18.sol";


interface ITmp {
    function updateParams(address[] memory,bytes32[] memory,bytes32[] memory,bytes32[] memory,bytes32[] memory,uint256) external;
}

contract tmpTest is Test {
    function setUp() public {}
    function test_encode() public {
	address[] memory _tmp = new address[](1);
	_tmp[0] = makeAddr("mock");
	// updateParams(address[],bytes32[],bytes32[],bytes32[],bytes32[],UD60x18)
	bytes4 sel = 0xdcd155c2;
        bytes32[] memory tauHex = new bytes32[](1);
        bytes32[] memory thetaHex = new bytes32[](1);
        bytes32[] memory psiHex = new bytes32[](1);
        bytes32[] memory rhoHex = new bytes32[](1);
	tauHex[0] = bytes32(uint256(51));
	thetaHex[0] =  bytes32(uint256(81));
	psiHex[0] = bytes32(uint256(91));
	rhoHex[0] = bytes32(uint256(103));
	console2.logBytes(abi.encodeCall(ITmp.updateParams, (_tmp, tauHex,thetaHex, psiHex, rhoHex, 53)));

	console2.log(UD60x18.unwrap(ud(0.01e18)));
    }

}
