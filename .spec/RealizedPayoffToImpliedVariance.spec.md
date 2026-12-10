# LYRA

----------------------------------------------
|                 lyra-finance/v1              |
|----------------------------------------------|
|  struct InputBSLyraCalldata {                |
|    uint timeToExpirySec;                     |
|    uint volatilityDecimal;                   |
|    uint spotDecimal;                         |
|    uint strikePriceDecimal;                  |
|    int rateDecimal;                          | 
|    }   ---------------------------           |
|                                   |          |
|              ((uint,uint) optionPrices , uint vega, (int, int) delta ) |
 ----------------------------------------------| 
| contracts/periphery/LyraAdapter.sol          | 
| contracts/periphery/LyraAdapter.sol          |
| contracts/periphery/GWAVOracle.sol           |
| contracts/OptionGreekCache.sol:              | 
| contracts/OptionGreekCache.sol:              |
 ----------------------------------------------|



#  PREMIA
## VARIANCE

struct InputImpliedVariancePremiumCalldata {
	address asset;
    UD60x18 spot;
    UD60x18 strike;
    UD60x18 timeToMaturity;
} ---------------------------
							|				      struct Update {
                            |                            uint256 updatedAt;
                            |                            bytes32 tau;
                            |                            bytes32 theta;
                            |                            bytes32 psi;
                            |                            bytes32 rho;
                            |                        }
                            | 
                       (UD60x18 volAnnualized) ----> \(\Delta \sigma_{\texttt{IV}} = \)
                            |
## BS                             --------------------------------                                 
--------------------------------------------------------         |
|               Premia/v3-core                           |       |
 --------------------------------------------------------|       |
|    struct InputBSPremiaCalldata{                       |       |
|        InputImpliedVariancePremiumCalldata input ,     |       |            
|        UD60x18 volAnnualized,                          |<------
|     }    -------------------------------------         |
|                  |                            |        |
|     |            |                            |        |
|     |     ((SD59x18,SD59x18) d1d2)            |        |       
|     |                                 (SD59x18 optionDelta)
|   ((UD60x18,UD60x18) optionPrices)                     |
|--------------------------------------------------------
| test/libraries/OptionMath.t.                           |
| test/libraries/OptionMathMock.sol                      |
| test/vault/strategies/underwriter/UnderwriterVaultMock.sol
| contracts/libraries/OptionMathExternal.sol             |
| contracts/libraries/OptionMath.sol                     |
| contracts/vault/strategies/underwriter/UnderwriterVault.sol
| contracts/vault/strategies/underwriter/UnderwriterVault.sol
------------------------------------------------------------


# GNOME

## BS
 --------------------------------------------------------- 
|         Gnome101/Pm-AMM-Hook                           |
 ---------------------------------------------------------	  
|	  struct InputBSGnomeCalldata {
|	     uint256 \(L_{\texttt{BS}}\)
|		 uint256 \(R_X\) 
|	     uint256 \(R_Y\)
|		 uint256 T
|	  }  -----------------
|                          |
|	            blackScholesInvariant
|     // -----------------------------------
|    // 3) The Black–Scholes–like Invariant
|    // F(L, Xv, Yv, T) = (Yv - Xv)*Phi( (Yv - Xv)/(L*sqrt(T)) )
|    //                   + L*sqrt(T)*phi( (Yv - Xv)/(L*sqrt(T)) )
|    //                   - Yv
|    // -----------------------------------
|    function blackScholesInvariant(uint256 L, uint256 Xv, uint256 Yv, uint256 T) internal pure returns (|       int256) {
|    function solveForYvNew(uint256 L, uint256 Xv_new, uint256 Yv_initialGuess, uint256 T)
 -----------------------------------------------------------------	
|	src/Hook.sol                                                  |
 ------------------------------------------------------------------ 
 

# MARIGRAPH


## VARIANCE


	struct InputRealizedVarianceMarigraphCalldata {
	    uint256[] storage prices,
        uint256[] storage timestamps, ------------------------------------------------------------
        uint256 head,                                                                               | 
        uint256 window                                                                              |  
	} -------------------------------------------                                                   |
	                                             |                                                  |
											(uint128 realizedVariance)	                            |
                                                                |                                   |
                                                                |                                   | 
    struct InputImpliedVarianceMarigraphCalldata {              |                                   |
	   -                                                        |                                   |
	  |    uint128[] calldata tickLiquidity,                    |                                   |
  ----|                                                         |-------> (int128 riskMeasure)      |
 |    |    int24[] calldata tickRanges,                         |                 ^                 |
 |     -                                                        |                 |                 |
 |          uint256 currentPrice                                |                 |                 |
 |	   } ---------------------------------------------          |                 |                 |
 |	            |                                   |           |                 |                 |
 |				|								(uint128 impliedVariance)         |                 |
 |              |                                                                 |                 |
 |           (int128 skew) -------------------------------------------------------                  | 
 |                                                                                 -----------------
 |                                                                                 |
 |                                                                                 V
  ------- (int128 termStructure)                                              VolSmile {
                                                                                   daysToExpiry;
                                                                                   atmIV;
                                                                                   put25IV;
                                                                                   put10IV;
                                                                                   call25IV;
                                                                                   call10IV; 
                                                                                }
 	   marigraph/contracts/libraries/VolatilityMath.sol
	   marigraph/contracts/VolatilityOracle.sol
       marigraph/contracts/hooks/VolatilityHook.sol



# VIXDEX

## VARIANCE

    struct InputImpliedVariance{
	  uint160 volume;
	  uint160 tickLiquidity;
	  uint160 fee
	} -------------------------------  (uint160 impliedVariance)


vixdex/hooks/src/Vix.sol
vixdex/hooks/src/lib/ImpliedVolatility.sol



# univ4-risk-neutral-hook



## VARIANCE
univ4-risk-neutral-hook/src/Hook/univ4-risk-neutral-hook.sol
univ4-risk-neutral-hook/src/Math/implied volatility_solidity.sol
univ4-risk-neutral-hook/src/Math/implied volatility_backend.sol


ClaimMarket (uniswapV4){
	hook
}     |                        -> ClaimMarket (premiaLabs) {
      |-------------------------------> oracleAdapter       
			                          }     |
   (asset,numeraire)                        |
         |                -------------------
         |                |
		 ------	          |
		       |          |              
               v          |
	initialize(   )       |
                |      / -
                |     / 
                \    /
	 upsertPair(   _)    
			    |
                 ----> who is the denominator ? 	
                |
                 ---->
    enum PricingPath {
        // There is no path calculated
        NONE,
        // Will use the ETH/USD feed
        ETH_USD,
        // Will use a token/USD feed
        TOKEN_USD,
        // Will use a token/ETH feed
        TOKEN_ETH,
        // Will use tokenIn/USD and tokenOut/USD feeds
        TOKEN_USD_TOKEN,
        // Will use tokenIn/ETH and tokenOut/ETH feeds
        TOKEN_ETH_TOKEN,
        // Will use tokenA/USD, tokenB/ETH and ETH/USD feeds
        A_USD_ETH_B,
        // Will use tokenA/ETH, tokenB/USD and ETH/USD feeds
        A_ETH_USD_B,
        // Will use a token/USD, BTC/USD, WBTC/BTC feeds
        TOKEN_USD_BTC_WBTC
    } 
	 REQUIRE (No PrincingPath NONE)  --------------> Market/Pool deployed
                           
UnderWriterVault  {
	    /// @notice Get the variables needed in order to compute the quote for a trade
    function _getQuoteInternal(
        UnderwriterVaultStorage.Layout storage l,
        QuoteArgsInternal memory args,
        bool revertIfPoolNotDeployed
    ) internal view returns (QuoteInternal memory quote) {
        _revertIfZeroSize(args.size);
        _revertIfNotTradeableWithVault(l.isCall, args.isCall);
        _revertIfOptionInvalid(args.strike, args.maturity);
        QuoteVars memory vars;
        if (args.isBuy) {
            (UD60x18 totalAssets, UD60x18 totalLockedAssets) = _computeAssetsAfterSettlementOfExpiredOptsions(l);
            _revertIfInsufficientFunds(
                args.strike,
                args.size,
                totalAssets - totalLockedAssets - _getLockedSpreadInternal(l).totalLockedSpread
            );
            // Compute C-level
            // If utilisation is a function of premium, and we want to use that to compute the premium we get an
            // implicit equation. For this function, there is no explicit solution enabling us to include premiums.
            // Therefore, this is the current approximation we are using.
            UD60x18 utilisationAfter = (totalLockedAssets + l.collateral(args.size, args.strike)) / totalAssets;
            vars.cLevel = OptionMathExternal.computeCLevelGeoMean({
                utilisationBefore: totalLockedAssets / totalAssets,
                utilisationAfter: utilisationAfter,
                duration: ud((_getBlockTimestamp() - l.lastTradeTimestamp) * WAD) / ud(ONE_HOUR * WAD),
                alpha: l.alphaCLevel,
                minCLevel: l.minCLevel,
                maxCLevel: l.maxCLevel,
                decayRate: l.hourlyDecayDiscount
            });
        } else {
            _revertIfInsufficientShorts(l, args.maturity, args.strike, args.size);
            _revertIfSellIsDisabled(l.enableSell);
            vars.cLevel = ONE;
        }
        vars.spot = _getSpotPrice();
        vars.tau = ud((args.maturity - _getBlockTimestamp()) * WAD) / ud(ONE_YEAR * WAD);
        // Compute time until maturity and check bounds
        if (args.isBuy) _revertIfOutOfDTEBounds(vars.tau * ud(365 * WAD), l.minDTE, l.maxDTE);
        vars.sigma = IVolatilityOracle(IV_ORACLE).getVolatility(l.base, vars.spot, args.strike, vars.tau);
        vars.riskFreeRate = IVolatilityOracle(IV_ORACLE).getRiskFreeRate();
        if (args.isBuy) {
            // Compute delta and check bounds
            vars.delta = OptionMathExternal
                .optionDelta(vars.spot, args.strike, vars.tau, vars.sigma, vars.riskFreeRate, l.isCall)
                .abs();
            _revertIfOutOfDeltaBounds(vars.delta.intoUD60x18(), l.minDelta, l.maxDelta);
        }
        vars.price = OptionMathExternal.blackScholesPrice(
            vars.spot,
            args.strike,
            vars.tau,
            vars.sigma,
            vars.riskFreeRate,
            l.isCall
        );
        vars.price = l.isCall ? vars.price / vars.spot : vars.price;
        // Compute output variables
        quote.premium = vars.price * args.size;
        quote.premium = l.truncate(quote.premium); // Round down to align with token
        // If buy-to-close, then use avg premium as upper bound for how much we will pay
        // If fair value, is cheaper then use that
        quote.spread = args.isBuy
            ? (vars.cLevel - ONE) * quote.premium
            : (vars.price - PRBMathExtra.min(l.avgPremium[args.maturity][args.strike], vars.price)) * args.size;
        quote.spread = l.truncate(quote.spread); // Round down to align with token
        quote.pool = _getPoolAddress(l, args.strike, args.maturity);
        if (revertIfPoolNotDeployed && quote.pool == address(0)) revert Vault__OptionPoolNotListed();
        // This is to deal with the scenario where user request a quote for a pool not yet deployed
        // Instead of calling `takerFee` on the pool, we call `_takerFeeLowLevel` directly on `POOL_DIAMOND`.
        // This function doesnt require any data from pool storage and therefore will succeed even if pool is not deployed yet.
        // This only applies in buy case (sell case we already have the shorts no minting necessary)
        if (args.isBuy)
            quote.mintingFee = IPool(POOL_DIAMOND)._takerFeeLowLevel(
                args.taker,
                args.size,
                ZERO,
                true,
                false,
                args.strike,
                l.isCall
            );
    }
    /// @notice Truncates the trade size (18 decimals) by the number of significant digits in the strike price
    function _truncateTradeSize(UD60x18 size, UD60x18 strike) internal pure returns (UD60x18) {
        return OptionMath.truncate(size, 18 - OptionMath.countSignificantDigits(strike));
    }
    /// @inheritdoc IVault
    function getQuote(
        IPoolFactory.PoolKey calldata poolKey,
        UD60x18 size,
        bool isBuy,
        address taker
    ) external view returns (uint256 premium) {
        UnderwriterVaultStorage.Layout storage l = UnderwriterVaultStorage.layout();
        // Truncate the size to mitigate the risk of possible rounding errors accumulating in the system
        size = _truncateTradeSize(size, poolKey.strike);
        QuoteInternal memory quote = _getQuoteInternal(
            l,
            QuoteArgsInternal({
                strike: poolKey.strike,
                maturity: poolKey.maturity,
                isCall: poolKey.isCallPool,
                size: size,
                isBuy: isBuy,
                taker: taker
            }),
            false
        );
        premium = UnderwriterVaultStorage.layout().toTokenDecimals(
            isBuy ? quote.premium + quote.spread + quote.mintingFee : quote.premium - quote.spread
        );
    }
	struct Layout {
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Vault Specification
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // ERC20 token address for the base asset
        address base;
        // ERC20 token address for the quote asset
        address quote;
        // Base precision
        uint8 baseDecimals;
        // Quote precision
        uint8 quoteDecimals;
        // Address for the oracle adapter to get spot prices for base/quote
        address oracleAdapter;
        // Whether the vault is underwriting calls or puts
        bool isCall;
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Vault Accounting
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // The total assets held in the vault from deposits
        UD60x18 totalAssets;
        // The total assets that have been locked up as collateral for underwritten options.
        UD60x18 totalLockedAssets;
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Trading Parameters
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Minimum days until maturity which can be underwritten by the vault, default 3
        UD60x18 minDTE;
        // Maximum days until maturity which can be underwritten by the vault, default 30
        UD60x18 maxDTE;
        // Minimum option delta which can be underwritten by the vault, default 0.1
        UD60x18 minDelta;
        // Maximum option delta which can be underwritten by the vault, default 0.7
        UD60x18 maxDelta;
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // C-Level Parameters
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        UD60x18 minCLevel; // 1
        UD60x18 maxCLevel; // 1.2
        UD60x18 alphaCLevel; // 3
        UD60x18 hourlyDecayDiscount; // 0.005
        uint256 lastTradeTimestamp;
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Data structures for information on listings
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // The minimum maturity over all unsettled options
        uint256 minMaturity;
        // The maximum maturity over all unsettled options
        uint256 maxMaturity;
        // A SortedDoublyLinkedList for maturities
        DoublyLinkedList.Uint256List maturities;
        // maturity => set of strikes
        mapping(uint256 => EnumerableSet.Bytes32Set) maturityToStrikes;
        // (maturity, strike) => number of short contracts
        mapping(uint256 => mapping(UD60x18 => UD60x18)) positionSizes;
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Dispersing Profit Variables
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Tracks the total profits/spreads that are locked such that we can deduct it from the total assets
        UD60x18 totalLockedSpread;
        // Tracks the rate at which ask spreads are dispersed
        UD60x18 spreadUnlockingRate;
        // Tracks the time spreadUnlockingRate was updated
        uint256 lastSpreadUnlockUpdate;
        // Tracks the unlockingRate for maturities that need to be deducted upon crossing
        // maturity => spreadUnlockingRate
        mapping(uint256 => UD60x18) spreadUnlockingTicks;
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Management/Performance Fee Variables
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        UD60x18 managementFeeRate;
        UD60x18 performanceFeeRate;
        UD60x18 protocolFees;
        uint256 lastManagementFeeTimestamp;
        // Amount of assets about to be deposited in the vault. This is set in `_deposit` before `super._deposit` call, and reset after.
        // We have the following function flow : _deposit -> _mint -> _beforeTokenTransfer -> getUtilisation
        // When `getUtilisation` is called here, we want it to return the new utilisation after the deposit, not the current one.
        // As `_beforeTokenTransfer` know the share amount change, but not the asset amount change, we need to store it here temporarily.
        uint256 pendingAssetsDeposit;
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Sell Variables
        // ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
        // Average premium for every strike and maturity
        bool enableSell;
        mapping(uint256 maturity => mapping(UD60x18 strike => UD60x18)) avgPremium;
    }
    struct UnderwriterVaultSettings {
        // The curvature parameter
        UD60x18 alpha;
        // The decay rate of the C-level back down to ordinary level
        UD60x18 hourlyDecayDiscount;
        // The minimum C-level allowed by the C-level mechanism
        UD60x18 minCLevel;
        // The maximum C-level allowed by the C-level mechanism
        UD60x18 maxCLevel;
        // The maximum time until maturity the vault will underwrite
        UD60x18 maxDTE;
        // The minimum time until maturity the vault will underwrite
        UD60x18 minDTE;
        // The maximum delta the vault will underwrite
        UD60x18 minDelta;
        // The minimum delta the vault will underwrite
        UD60x18 maxDelta;
    }
   struct QuoteVars {
        // spot price
        UD60x18 spot;
        // time until maturity (years)
        UD60x18 tau;
        // implied volatility of the listing
        UD60x18 sigma;
        // risk-free rate
        UD60x18 riskFreeRate;
        // option delta
        SD59x18 delta;
        // option price
        UD60x18 price;
        // C-level post-trade
        UD60x18 cLevel;
    }
	struct QuoteArgsInternal {
        // the strike price of the option
        UD60x18 strike;
        // the maturity of the option
        uint256 maturity;
        // whether the option is a call or a put
        bool isCall;
        // the amount of contracts
        UD60x18 size;
        // whether the trade is a buy or a sell
        bool isBuy;
        // the address of the taker
        address taker;
    }
	Tick/Signal ---->  UD60x18 strike;
	what is needed ? The implied variance needs
	vars.tau = ud((args.maturity - _getBlockTimestamp()) * WAD) / ud(ONE_YEAR * WAD);
	baseToken on poolKey
	current spot Price
	A strike and the tau calcualted above
	vars.sigma = IVolatilityOracle(IV_ORACLE).getVolatility(l.base, vars.spot, args.strike, vars.tau);
	The optionDelta which maps to directionalDemand parameter for panoptic is calculated over
	vars.delta = OptionMathExternal
       .optionDelta(vars.spot, args.strike, vars.tau, vars.sigma, vars.riskFreeRate, l.isCall).abs();
	vars.premiumRate = OptionMathExternal.blackScholesPrice(
            vars.spot,
            args.strike,
            vars.tau,
            vars.sigma,
            vars.riskFreeRate,
            l.isCall
        );
    vars.price = l.isCall ? vars.price / vars.spot : vars.price;
    // Compute output variables
    quote.premium = vars.price * args.size;
    quote.premium = l.truncate(quote.premium); // Round down to align with token
	----> struct OutputPremiumIntegration{
		    premium;
	        optionPrice;
		    directionalDemand;
		    impliedVarianceXPremiumFormat
		    windowLenXPremiumFormat
	       }
};


> Thus; This happens after the user enters the inputVariance and a strike is 


Let \(i_k : [i_{\text{min}}, i_{\text{max}}]\) then we have



\[
	\begin{aligned}
		i \, (s) = \frac{\log(s)}{\log(1.0001)}, \, \quad \, \gamma = \Delta i · \ln(1.0001) 
	\end{aligned}
\]


\[
	\begin{aligned}
		T\cdot \,\sigma^2_{\texttt{iv}} \, (\hat{s_K} (s_t, s_k), T) \, &\equiv \, \sigma^{\Sigma}_{\texttt{iv}} \, \hat{s_K} (s_t, s_k), T) \, \\
		\\
		&= \, \frac{\theta^{(1)}_{\texttt{iv}}}{2} \cdot \Big (1 \, + \, \rho \, (s, \sigma) \, \tilde{\theta}\, \hat{s_K} (s_t, s_k) \, + \sqrt{(\tilde{\theta}\, \hat{s_K} (s_t, s_k) \, + \, \rho \, (s, \sigma)^{2} \, + \, (1 \, - \rho \, (s, \sigma))^{2})}\Big) \\
		\\
		\tilde{\theta} \equiv \frac{\theta^{(2)}_{\texttt{iv}}}{\theta^{(1)}_{\texttt{iv}}} \\
		\\
		\hat{s_K} (s_t, s_k) \equiv \ln \, (\frac{s_K}{s_t}) \\
		\\
		& \implies \, \sigma_{\texttt{iv}} \, (\hat{s_K}, T) = \sqrt{\frac{\sigma^{\Sigma}_{\texttt{iv}}\, \, (\hat{s_K}, T)}{T}} :: \, \texttt{UD60x18}
	\end{aligned}
\]


Consider the ATM region (\(\hat{s_K} (s_t, s_k) \, = \, 0 \implies s_K = s_t \)) where:

\[
	\begin{aligned}
		\sigma^{\Sigma}_{\texttt{iv}} \, (0, T) \, &= \frac{\theta^{(1)}_{\texttt{iv}}}{2} \, \Big (1 \, + \, \sqrt{\rho \, (s, \sigma)^{2} + (1 \, - \, \rho \, (s, \sigma))^{2}}\Big) \\
		\\ & \theta^{(1)}_{\texttt{iv}} \, (T)
	\end{aligned}  
\]

Thus, we have identified a parameter semantically. \(\theta^{(1)}_{\texttt{iv}}\) represents the **ATM strike total implied variance parameter**; \(\theta^{(1)}_{\texttt{iv}} = \theta^{(1)}_{\texttt{iv}} (T)\)

Let:
\[
\begin{aligned}
\sigma_{\texttt{rv}}\,(i, T) &\equiv \frac{1}{T}\sum_{t=1}^{T}\big(i_t-i_\mu(T)\big)^{2} :: \texttt{u88},
\quad i_\mu(T)=\frac{1}{T}\sum_{t=1}^{T}i_t\\
T &= W_{\texttt{len}}\cdot N_{T}
\end{aligned}
\]


Then:

\[
	\begin{aligned}
		\sigma_{\texttt{rv}} \, (s (i), T) \, &= \, \ln(1.0001)^{2}\,\sigma_{\texttt{rv}}\,(i, T) \\
		\sigma_{\texttt{rv}}^{\Sigma} \, (\text{GBM} \,;s (i), T) \, &= \, 6\,\ln(1.0001)^{2}\,\sigma_{\texttt{rv}}\,(i,T)
	\end{aligned}
\]


Now let's consider the values present on the test suite and check waht state can fabricate them. The parametrs seem to be a structural at init time, like constructors of an instance of ImpliedVariance()


