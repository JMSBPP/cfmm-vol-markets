// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {ReactiveTest} from "reactive-test-lib/base/ReactiveTest.sol";
import "@cfmm-vol-markets/BaseTest.t.sol";
import {ReactiveConstants} from "reactive-test-lib/constants/ReactiveConstants.sol";

contract ReactiveEnv is BaseTest , ReactiveTest {
    struct ReactiveContext {
	address reactive;
	address service;
	address callback;
    }
     struct SocketCfg {
	uint256 originChainId;
	address poolManager;
	uint256 swapTopic; // to be renamed
	bytes32 marketId;
        address sys; // to be remamed
        uint256 windowLen;
	address service;
	uint256 callbackChainId;
    }

     modifier LiveSocket(Context memory ctx, ReactiveContext memory _reactiveContext, uint256 time) {
	vm.warp(time);
	ctx.marketKey = abi.decode(IMarketLens(ctx.io).getMarketKey(), (PoolKey));
	deployCodeTo(socket, socketCode(serviceContractParametrizedSocketCfgFromCtx(ctx, address(sys))));
	_;
    }


     function encodeSocketCfg (SocketCfg memory socketCfg) internal returns(bytes memory res) {
	 res =  abi.encode(socketCfg.originChainId, socketCfg.poolManager, socketCfg.swapTopic, socketCfg.marketId, socketCfg.sys, socketCfg.windowLen, socketCfg.service, socketCfg.callbackChainId);
     }	
    function socketCode(SocketCfg memory socketCfg) internal returns (bytes memory res){
	res = bytes.concat(compilePlank("src/infrastructure/observer/socket.plk"), encodeSocketCfg(socketCfg));
    }	

 function defaultSocketCfgFromCtx (Context memory ctx) internal returns(SocketCfg memory socketCfg) {
     socketCfg = SocketCfg(ANVIL_CHAIN_ID, ctx.poolManager, SWAP_TOPIC,PoolId.unwrap(PoolIdLibrary.toId(ctx.marketKey)),ctx.controlContext.sys,ctx.args.windowLen, SYSTEM, ANVIL_CHAIN_ID);
    }

    function chainIdParametrizedSocketCfgFromAllCtx(Context memory ctx, uint256 _chainId) internal returns(SocketCfg memory socketCfg) {
	socketCfg = SocketCfg(_chainId, ctx.poolManager, SWAP_TOPIC,PoolId.unwrap(PoolIdLibrary.toId(ctx.marketKey)),ctx.controlContext.sys,ctx.args.windowLen, SYSTEM, _chainId);
    }

    function serviceContractParametrizedSocketCfgFromCtx(Context memory ctx, address service) internal returns(SocketCfg memory socketCfg) {
	socketCfg = SocketCfg(ANVIL_CHAIN_ID, ctx.poolManager, SWAP_TOPIC,PoolId.unwrap(PoolIdLibrary.toId(ctx.marketKey)),ctx.controlContext.sys,ctx.args.windowLen, service, ANVIL_CHAIN_ID);
    }

	
    function AnvilAndReactive(Context memory ctx, ReactiveContext memory _reactiveContext) external returns(uint256){
	registerChain(ctx.poolManager, ANVIL_CHAIN_ID);
	registerChain(ctx.io, ANVIL_CHAIN_ID);
	registerChain(ctx.controlContext.sys, ANVIL_CHAIN_ID);
	registerChain(ctx.controlContext.observer, ANVIL_CHAIN_ID);
	registerChain(_reactiveContext.callback, ANVIL_CHAIN_ID);
	registerChain(_reactiveContext.reactive, ReactiveConstants.REACTIVE_CHAIN_ID);
	registerChain(_reactiveContext.service, ReactiveConstants.REACTIVE_CHAIN_ID);
    }

	
	function defaultReactiveContext(Context memory ctx, address reactive) internal returns(ReactiveContext memory _reactiveContext) { _reactiveContext = ReactiveContext ({reactive: reactive,service: address(sys),callback: ctx.controlContext.sys }); }
    
    modifier ReactiveContextSync (Context memory ctx, ReactiveContext memory _reactiveContext,function (Context memory, ReactiveContext memory) external returns (uint256) chainIdsDispatcher) {
	chainIdsDispatcher(ctx, _reactiveContext);
	_;
    }

    address socket = makeAddr("socket");

    function setUp() public virtual override(BaseTest, ReactiveTest) {
	BaseTest.setUp();
	ReactiveTest.setUp();

    }
    
}
