
Instrument is the replication vehicle parametrized by protocol to achieve a claim's payoff

// (0) univ3pool        40bits     0bits      : first 5 bytes representing the Uniswap pool  (first 40 bits; little-endian), plus an incrementing number in the event of a collision
// (1) vegoid           8bits      40bits     : vegoid for the sfpm pool
// (2) tickSpacing      16bits     48bits     : tickSpacing for the univ3pool. Up to 16 bits

Instrument (panoptic) type {
	id: u256
}

struct Leg {
    uint256 legIndex; // 0..3 ---> \(j : 0 ... 3\)
    uint256 optionRatio;
    uint256 asset;
    uint256 isLong;
    uint256 tokenType;
    // riskPartner is ignored on input for makeTwoLegs; we set cross partners explicitly
    int24 strike; --->  \(i_K\)
    int24 width; // 0 => loan/credit   \(\iota \)
}


> Initially fixed and the same for all legs on the instrument
// (3) asset             1bit      0bits      : Specifies the asset (0: token0, 1: token1)
> Ideally
// (4) optionRatio       7bits     1bits      : number of contracts per leg

Then if asset is fixed for all legs (initially) is long is a sign multiplier \(\mathbb{I}_{\texttt{long}}\) and put/call (token/type) enter as subscripts \(Z = X|Y\) .Then our claim is:

\[
	\begin{aligned}
		o (\texttt{legIdx}) \, \leftarrow \,  \ell^{Z (j)}\, (i_k (j), \iota \, (j))
	\end{aligned}
\]

Then:

\[
	\begin{aligned}
		\bar L_{1/2}^{Z(j)} (i_k (j), \iota \, (j)) = N_{\sigma} \cdot \, \ell^{Z(j)}\, (i_k (j), \iota \, (j)) \\
	\end{aligned}
\]

// (5) isLong            1bit      8bits      : long==1 means liquidity is removed, long==0 -> liquidity is added
// (6) tokenType         1bit      9bits      : put/call: which token is moved when deployed (0 -> token0, 1 -> token1)
// (7) riskPartner       2bits     10bits     : normally its own index. Partner in defined risk position otherwise
// (8) strike           24bits     12bits     : strike price; defined as (tickUpper + tickLower) / 2

// (9) width            12bits     36bits     : width; defined as (tickUpper - tickLower) / tickSpacing


With this hypothesized mathematical structure we have the instrument \(I\)defined as:

\[
	\begin{aligned}
		I \, &=\,  \sum_{j=1}^{4} \mathbb{I}_{\texttt{long}} (j) \cdot  \bar L_{1/2}^{Z(j)} (i_k (j), \iota \, (j))  \\
			\\
			&= \, N_{\sigma} \, \sum_{j=1}^{4} \, \ell^{Z (j)}\, (i_k (j), \iota \, (j)) \\
			\\
			&= \, N_{\sigma} \, &\implies \, \sum_{j=1}^{4} \, \ell^{Z (j)}\, (i_k (j), \iota \, (j)) = 1
	\end{aligned}
\]


> \(\ell\) is a density/weight.
From [\( \iota (\Delta_{\texttt{tick}})\)](.spec/Iota.spec) and [\(m\)](.spec/DiscountFactor.spec)

Instrument (protocol) {
	id,
	marketId,
	assetId,
	"vegoid",
    ensemble:: Ensemble  
};

Ensemble {
	lowerTail: Actuator,
	lowerCore: Actuator,
	upperCore: Actuator,
	upperTail: Actuator
}


Actuator {
	AnchorSignal,
	Polarity,
    ResponseOrientation, --> tokenType put/call: which token is moved when deployed (0 -> token0, 1 -> token1)
	Bandwidth
};

> Note that (DiscountFactor(j), TickSpacing) -> Bandwidth. Since semantically we take DiscountFactor(j) to represent a subjective discount os a state \(p (t) \) and tickSpacing means semantically how much the protocol disperses/spaces log returns. The Iota is a hybrid domain term that is applied to a "leg" which represent a subjective discount factor "normalized" by the domain name we give to tickSpacing. Since Leg is already taken by "VarianceLeg" The original "legs" in panotptic which in our case form the Instrument are from now name "Nodes"


Considering the above. It has been found that the simplest way to get volatility exposure is a combination of put and call spread;

Let's create it and start connecting pieces

 function test_success_MintBurnCallSpread() public {
        swapperc = new SwapperC();
        vm.startPrank(Swapper);
        token0.mint(Swapper, type(uint128).max);
        token1.mint(Swapper, type(uint128).max);
        token0.approve(address(swapperc), type(uint128).max);
        token1.approve(address(swapperc), type(uint128).max);
        vm.startPrank(Seller);
        {
            poolId = uint40(uint256(PoolId.unwrap(poolKey.toId()))) + uint64(uint256(vegoid) << 40);
            poolId += uint64(uint24(uniPool.tickSpacing())) << 48;
        }
        $posIdList.push(TokenId.wrap(0).addPoolId(poolId).addLeg(0, 1, 1, 0, 0, 0, 35, 1));
        mintOptions(
            pp,
            $posIdList,
            2_000_000,
            0,
            Constants.MAX_POOL_TICK,
            Constants.MIN_POOL_TICK,
            true
        );
        {
            poolId = uint40(uint256(PoolId.unwrap(poolKey.toId()))) + uint64(uint256(vegoid) << 40);
            poolId += uint64(uint24(uniPool.tickSpacing())) << 48;
        }
        // mint OTM position
        $posIdList[0] = TokenId.wrap(0).addPoolId(poolId).addLeg(0, 1, 1, 0, 0, 1, 15, 1).addLeg(
            1,
            1,
            1,
            1,
            0,
            0,
            35,
            1
        );
        vm.startPrank(Bob);
        mintOptions(
            pp,
            $posIdList,
            1_000_000,
            type(uint24).max,
            Constants.MAX_POOL_TICK,
            Constants.MIN_POOL_TICK,
            true
        );
        burnOptions(
            pp,
            $posIdList[0],
            new TokenId[](0),
            Constants.MAX_POOL_TICK,
            Constants.MIN_POOL_TICK,
            true
        );
    }
    function test_success_MintBurnPutSpread() public {
        swapperc = new SwapperC();
        vm.startPrank(Swapper);
        token0.mint(Swapper, type(uint128).max);
        token1.mint(Swapper, type(uint128).max);
        token0.approve(address(swapperc), type(uint128).max);
        token1.approve(address(swapperc), type(uint128).max);
        vm.startPrank(Seller);
        {
            poolId = uint40(uint256(PoolId.unwrap(poolKey.toId()))) + uint64(uint256(vegoid) << 40);
            poolId += uint64(uint24(uniPool.tickSpacing())) << 48;
        }
        $posIdList.push(TokenId.wrap(0).addPoolId(poolId).addLeg(0, 1, 1, 0, 1, 0, -35, 1));

        mintOptions(
            pp,
            $posIdList,
            2_000_000,
            0,
            Constants.MAX_POOL_TICK,
            Constants.MIN_POOL_TICK,
            true
        );

        // mint OTM position
        $posIdList[0] = TokenId.wrap(0).addPoolId(poolId).addLeg(0, 1, 1, 0, 1, 1, -15, 1).addLeg(
            1,
            1,
            1,
            1,
            1,
            0,
            -35,
            1
        );

        vm.startPrank(Bob);

        mintOptions(
            pp,
            $posIdList,
            1_000_000,
            type(uint24).max,
            Constants.MAX_POOL_TICK,
            Constants.MIN_POOL_TICK,
            true
        );

        burnOptions(
            pp,
            $posIdList[0],
            new TokenId[](0),
            Constants.MAX_POOL_TICK,
            Constants.MIN_POOL_TICK,
            true
        );
    }


$posIdList.push(TokenId.wrap(0).addPoolId(poolId).addLeg(0, 1, 1, 0, 0, 0, 35, 1));


TokenId
addLeg
-->  uint256 legIndex,
     uint256 _optionRatio,
     uint256 _asset,
     uint256 _isLong,
     uint256 _tokenType,
     uint256 _riskPartner,
     int24 _strike,
     int24 _width











