// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import "./OutcomePoolPremium.t.sol";
import {Vm} from "forge-std/Vm.sol";

/*
Does a hedged variance trade earn on the contracts what the model says?  (issue #208, question P3)

THE CLAIM, per step, per unit of liquidity * sqrt(price), for a log-price move r:
    long  =  r^2/4 - (f/2)(1+S)|r|  - (h/2)|r|       S  = (1/8) R/N
    short = -r^2/4 + (f/2)(1+S')|r| - (h/2)|r|       S' = (1/8) R^2/(N T)
f: pool fee. h: cost of hedging. T: liquidity sold. R: liquidity removed by longs. N = T - R.

MEASURED on the contracts, at every step
  - close value: what each side is paid, in both tokens, if it really closes its position now (then undone).
  - premium: what Panoptic reports as owed or earned.
  - close fee: Panoptic's CommissionPaid event.
  - strip = close value - premium + close fee. Its change in token0 is the trade that keeps the hedge in place, and
    (change of token0) * new price + (change of token1) is the gain of the hedged strip.
COMPUTED, because no such venue exists on chain
  - the cost of hedging: h times the measured hedge trade. The hedge is not executed in the pool, so its price impact
    is missing. This matters most for "hedging in the same pool" (h = f).

PASS MARKS, fixed on 2026-12-31 before the first run
  E1  every step: hedged gain, premium and hedge trade are within 0.1% of the exact formula on the pool's prices
      (r^2/4 becomes (q-1)^2/q, |r|/2 becomes the swapped share, f becomes f/(1-f), with q = sqrt(new / old price)).
  E2  path totals: gain, premium and hedge trade are each within 3% of THE CLAIM as written, for long and short, and
      the net result is within 3% of the sum of the three.
  E3  1% fee, hedge at 0.3%: with about 2.7% per step the long gains and the short loses. With about 1.0% per step the
      short gains and the long loses.
  E4  1% fee, hedging at the pool's fee: the short loses on both paths.
  E5  0.3% fee, hedge at 0.3%: the short loses on both paths, and the long gains at about 2.7%.
  E6  E1 and E2 also hold with three quarters of the liquidity removed.
Panoptic's fees on opening and closing are outside THE CLAIM. They are reported, not hidden in a tolerance.
*/

uint24 constant ONE_PERCENT = 10000;
uint24 constant OUTSIDE_HEDGE = 3000;
uint256 constant STEP_TOLERANCE = 1e15;
uint256 constant CLAIM_TOLERANCE = 3e16;
/// @dev isLong on the four legs (InstrumentHarness.plk)
uint256 constant ALL_LONGS = 0x1000000000001000000000001000000000001000000000000000000;
/// @dev PanopticPool.sol
bytes32 constant PRICE_TRANSIENT_SLOT = keccak256("panoptic.price.snapshot");
uint256 constant SELLER_SIZE = 1e18;
uint256 constant BUYER_SIZE = 0.25e18;

struct Side {
    address owner;
    uint256[] ids;
    uint256 liquidity;
}

/// @dev Both tokens. Positive: the holder is paid.
struct Reading {
    int256 strip0;
    int256 strip1;
    int256 premium0;
    int256 premium1;
    int256 fee0;
    int256 fee1;
}

/// @dev Sums over steps, over liquidity * sqrt(price), with 18 decimals. All sizes, without sign, but `closeFee`.
struct Sums {
    int256 gain;
    int256 premium;
    int256 hedge;
}

struct SideResult {
    Sums measured;
    Sums claimed;
    int256 closeFee;
}

interface ICollateral {
    function balanceOf(address) external view returns (uint256);
    function totalAssets() external view returns (uint256);
    function totalSupply() external view returns (uint256);
    function deposit(uint256, address) external returns (uint256);
}

interface IPanopticTrade {
    function dispatch(uint256[] calldata, uint256[] calldata, uint128[] calldata, int24[3][] calldata, bool, uint256) external;
    function collateralToken0() external view returns (address);
    function collateralToken1() external view returns (address);
}

/// @dev Panoptic adds up price moves within a transaction, and stops above about 10%. Foundry runs a test as one
/// transaction, so the counter is cleared here: every step stands for a transaction of its own.
contract NextTransaction {
    fallback() external {
	bytes32 slot = PRICE_TRANSIENT_SLOT;
	assembly { tstore(slot, 0) }
    }
}

/// @dev Opening, closing and measuring both sides of the strip. Shared with `StripWidth.t.sol`.
abstract contract HedgedStripSetup is OutcomePoolSetup {
    bytes32 constant COMMISSION_PAID = keccak256("CommissionPaid(address,address,uint128,uint128)");
    address extraBuyer = makeAddr("cfmm-vol-markets.extraBuyer");

    IPanopticTrade pool;
    ICollateral[2] collateral;
    uint24 fee;
    Side long_;
    Side short_;
    // liquidity: sold, removed
    uint256 sold;
    uint256 removed;

    // ============================= Positions ==========================================

    function open(uint24 _fee, int24 startTick, uint256 extraSize) internal {
	fee = _fee;
	IPremiumRateSetter(main).setPremiumRate(_fee);
	Posted memory posted = postOutcomePool(PoolKind.X_OVER_Y, startTick);
	pool = IPanopticTrade(posted.pool);
	collateral = [ICollateral(pool.collateralToken0()), ICollateral(pool.collateralToken1())];
	uint256[] memory shortIds = new uint256[](1);
	shortIds[0] = posted.ids[0] & ~ALL_LONGS;
	long_ = Side(posted.owner, posted.ids, posted.liquidity);
	short_ = Side(HARNESS_SELLER, shortIds, strikeStripLiquidity(shortIds[0], uint128(SELLER_SIZE)));
	(sold, removed) = (short_.liquidity, long_.liquidity);
	if (extraSize > 0) {
	    for (uint256 i = 0; i < 2; i++) {
		address token = i == 0 ? token0() : token1();
		vm.prank(treasury);
		ERC20(token).transfer(extraBuyer, 1e30);
		vm.startPrank(extraBuyer);
		IOutcomeToken(token).approve(address(collateral[i]), 1e30);
		collateral[i].deposit(1e30, extraBuyer);
		vm.stopPrank();
	    }
	    trade(extraBuyer, posted.ids, posted.ids, uint128(extraSize));
	    removed += strikeStripLiquidity(posted.ids[0], uint128(extraSize));
	}
    }

    function token0() internal view returns (address) { return underlying < numeraire ? underlying : numeraire; }
    function token1() internal view returns (address) { return underlying < numeraire ? numeraire : underlying; }

    function nextTransaction() internal {
	bytes memory code = address(pool).code;
	vm.etch(address(pool), type(NextTransaction).runtimeCode);
	(bool ok,) = address(pool).call("");
	assertTrue(ok);
	vm.etch(address(pool), code);
    }

    /// @dev Size 0 on an open position closes it
    function trade(address who, uint256[] memory ids, uint256[] memory finalIds, uint128 size) internal {
	uint128[] memory sizes = new uint128[](1);
	int24[3][] memory limits = new int24[3][](1);
	sizes[0] = size;
	limits[0] = [TickMath.MIN_TICK, TickMath.MAX_TICK, int24(8000000)];
	nextTransaction();
	vm.prank(who);
	pool.dispatch(ids, finalIds, sizes, limits, false, 0);
    }

    // ============================= Measurements ==========================================

    /// @dev What Panoptic charged `owner`, from the events since `vm.recordLogs`
    function commissionOf(address owner) internal returns (int256 fee0, int256 fee1) {
	Vm.Log[] memory logs = vm.getRecordedLogs();
	for (uint256 i = 0; i < logs.length; i++) {
	    if (logs[i].topics.length < 2 || logs[i].topics[0] != COMMISSION_PAID) continue;
	    if (address(uint160(uint256(logs[i].topics[1]))) != owner) continue;
	    (uint128 paid,) = abi.decode(logs[i].data, (uint128, uint128));
	    if (logs[i].emitter == address(collateral[0])) fee0 += int256(uint256(paid));
	    else fee1 += int256(uint256(paid));
	}
    }

    /// @dev Closes one side for real. Shares are valued at their price before the close: Panoptic hands its fee to all
    /// depositors, and here the trader would get much of it back.
    function close(Side memory side) internal returns (Reading memory got) {
	(,,,, int256[] memory premia) = IPanopticPoolPremia(address(pool)).getFullPositionsData(side.owner, true, side.ids);
	(got.premium0, got.premium1) = (int128(premia[0]), int128(premia[0] >> 128));
	uint256[2] memory shares;
	uint256[2] memory assets;
	uint256[2] memory supply;
	for (uint256 i = 0; i < 2; i++) {
	    shares[i] = collateral[i].balanceOf(side.owner);
	    (assets[i], supply[i]) = (collateral[i].totalAssets(), collateral[i].totalSupply());
	}
	vm.recordLogs();
	trade(side.owner, side.ids, new uint256[](0), 0);
	(got.fee0, got.fee1) = commissionOf(side.owner);
	int256[2] memory value;
	for (uint256 i = 0; i < 2; i++) {
	    uint256 after_ = collateral[i].balanceOf(side.owner);
	    value[i] = after_ >= shares[i]
		? int256(FullMath.mulDiv(after_ - shares[i], assets[i], supply[i]))
		: -int256(FullMath.mulDiv(shares[i] - after_, assets[i], supply[i]));
	}
	got.strip0 = value[0] - got.premium0 + got.fee0;
	got.strip1 = value[1] - got.premium1 + got.fee1;
    }

    /// @dev Closes everybody, longs first since they hold the liquidity of the short, and undoes it
    function read() internal returns (Reading memory l, Reading memory s) {
	uint256 before = vm.snapshotState();
	l = close(long_);
	if (removed > long_.liquidity) close(Side(extraBuyer, long_.ids, 0));
	s = close(short_);
	vm.revertToStateAndDelete(before);
    }

    function sqrtPriceNow() internal view returns (uint256 sqrtPrice) {
	PoolId id = PoolId.wrap(keccak256(abi.encode(token0(), token1(), fee, int24(OUTCOME_TICK_SPACING), address(0))));
	(uint160 current,,,) = IStateView(globalContext.poolManagerLens).getSlot0(id);
	return current;
    }

    /// @dev Both tokens at the price `sqrtPrice`, over liquidity * sqrtPrice, with 18 decimals
    function perUnit(int256 amount0, int256 amount1, uint256 sqrtPrice, uint256 liquidity) internal pure returns (int256) {
	return amount0 * int256(sqrtPrice) / int256(Q96) * 1e18 / int256(liquidity)
	    + amount1 * int256(Q96) / int256(sqrtPrice) * 1e18 / int256(liquidity);
    }

    // ============================= One step ==========================================

    /// @dev Fee per unit of swapped liquidity, with 18 decimals, with the crowding charge of each side
    function chargeOf(bool isLong, uint256 perSwapped) internal view returns (uint256) {
	uint256 left = sold - removed;
	uint256 crowding = isLong
	    ? removed * 1e18 / (left * VEGOID_DEFAULT)
	    : removed * 1e18 / sold * removed / (left * VEGOID_DEFAULT);
	return perSwapped * (1e18 + crowding) / 1e18;
    }

    function addStep(SideResult memory out, bool isLong, uint256 liquidity, Reading memory a, Reading memory b, uint256[2] memory sqrtPrice, uint256 r)
	internal view
    {
	int256 sign = isLong ? int256(1) : int256(-1);
	int256 gain = sign * perUnit(b.strip0 - a.strip0, b.strip1 - a.strip1, sqrtPrice[1], liquidity);
	int256 premium = -sign * perUnit(b.premium0 - a.premium0, b.premium1 - a.premium1, sqrtPrice[1], liquidity);
	// the trade that puts the exposure back, at the new price
	int256 hedge = perUnit(b.strip0 - a.strip0, 0, sqrtPrice[1], liquidity);
	if (hedge < 0) hedge = -hedge;

	uint256 q = sqrtPrice[1] * 1e18 / sqrtPrice[0];
	uint256 d = q > 1e18 ? q - 1e18 : 1e18 - q;
	uint256 swapped = q > 1e18 ? d * 1e18 / q : d;
	string memory who = isLong ? "long" : "short";
	assertApproxEqRel(gain, int256(d * d / q), STEP_TOLERANCE, string.concat("E1 gain, ", who));
	assertApproxEqRel(hedge, int256(d), STEP_TOLERANCE, string.concat("E1 hedge trade, ", who));
	assertApproxEqRel(
	    premium, int256(swapped * chargeOf(isLong, uint256(fee) * 1e18 / (1e6 - fee)) / 1e18), STEP_TOLERANCE,
	    string.concat("E1 premium, ", who)
	);
	out.measured.gain += gain;
	out.measured.premium += premium;
	out.measured.hedge += hedge;
	out.claimed.gain += int256(r * r / 4e18);
	out.claimed.premium += int256(r / 2 * chargeOf(isLong, uint256(fee) * 1e12) / 1e18);
	out.claimed.hedge += int256(r / 2);
    }

    /// @dev External, so that every window frees its memory. Time stands still, so no interest runs.
    function runWindow(int24[] memory path) external returns (SideResult memory l, SideResult memory s, uint256 squares) {
	assertEq(ITick(main).read_tick(), path[0]);
	(Reading memory l0, Reading memory s0) = read();
	uint256[2] memory sqrtPrice;
	sqrtPrice[0] = sqrtPriceNow();
	for (uint256 step = 1; step < path.length; step++) {
	    if (path[step] == path[step - 1]) continue;
	    ITick(main).set_tick(path[step]);
	    sqrtPrice[1] = sqrtPriceNow();
	    (Reading memory l1, Reading memory s1) = read();
	    int256 move = int256(path[step]) - path[step - 1];
	    uint256 r = uint256(move < 0 ? -move : move) * LN_TICK_BASE;
	    addStep(l, true, long_.liquidity, l0, l1, sqrtPrice, r);
	    addStep(s, false, short_.liquidity, s0, s1, sqrtPrice, r);
	    squares += r * r / 1e18;
	    (l0, s0, sqrtPrice[0]) = (l1, s1, sqrtPrice[1]);
	}
	l.closeFee = perUnit(l0.fee0, l0.fee1, sqrtPrice[0], long_.liquidity);
	s.closeFee = perUnit(s0.fee0, s0.fee1, sqrtPrice[0], short_.liquidity);
    }

    // ============================= Many windows ==========================================

    function add(Sums memory a, Sums memory b) internal pure {
	a.gain += b.gain; a.premium += b.premium; a.hedge += b.hedge;
    }

    /// @dev What a side earns with hedging at `h`
    function net(Sums memory t, bool isLong, uint24 h) internal pure returns (int256) {
	int256 trading = t.gain - t.premium;
	return (isLong ? trading : -trading) - t.hedge * int256(uint256(h)) / 1e6;
    }

    function run(uint24 _fee, Float factor, uint256 extraSize) internal returns (Sums[2] memory measured) {
	BeliefParams memory params = scaled(defaultBeliefs(FloatLib.ZERO), factor);
	(int24[] memory first,) = this.beliefPath(params, PoolKind.X_OVER_Y, 0);
	open(_fee, first[0], extraSize);
	uint256 opened = vm.snapshotState();
	SideResult[2] memory total;
	uint256 squares;
	for (uint256 window = 0; window < WINDOWS; window++) {
	    (int24[] memory path, uint256 clamped) = this.beliefPath(params, PoolKind.X_OVER_Y, window);
	    assertEq(clamped, 0);
	    SideResult[2] memory w;
	    uint256 windowSquares;
	    (w[0], w[1], windowSquares) = this.runWindow(path);
	    squares += windowSquares;
	    for (uint256 i = 0; i < 2; i++) {
		add(total[i].measured, w[i].measured);
		add(total[i].claimed, w[i].claimed);
		total[i].closeFee += w[i].closeFee;
	    }
	    vm.revertToState(opened);
	}
	int256 moves = int256(WINDOWS * STEPS);
	emit log_named_decimal_uint("volatility per step", FixedPointMathLib.sqrt(squares / uint256(moves) * 1e18), 18);
	for (uint256 i = 0; i < 2; i++) {
	    (Sums memory m, Sums memory c) = (total[i].measured, total[i].claimed);
	    emit log(i == 0 ? "LONG, per step in 1e-6: measured, claimed" : "SHORT, per step in 1e-6: measured, claimed");
	    show("  strip gain  ", m.gain, c.gain);
	    show("  premium     ", m.premium, c.premium);
	    show("  hedge trade ", m.hedge, c.hedge);
	    show("  net, h 0.3% ", net(m, i == 0, OUTSIDE_HEDGE), net(c, i == 0, OUTSIDE_HEDGE));
	    show("  net, h = fee", net(m, i == 0, _fee), net(c, i == 0, _fee));
	    show("  close fee   ", total[i].closeFee, 0);
	    assertApproxEqRel(m.gain, c.gain, CLAIM_TOLERANCE, "E2 gain");
	    assertApproxEqRel(m.premium, c.premium, CLAIM_TOLERANCE, "E2 premium");
	    assertApproxEqRel(m.hedge, c.hedge, CLAIM_TOLERANCE, "E2 hedge trade");
	    for (uint256 j = 0; j < 2; j++) {
		uint24 h = j == 0 ? OUTSIDE_HEDGE : _fee;
		int256 gross = c.gain + c.premium + c.hedge * int256(uint256(h)) / 1e6;
		assertApproxEqAbs(net(m, i == 0, h), net(c, i == 0, h), uint256(gross) * CLAIM_TOLERANCE / 1e18, "E2 net");
	    }
	    measured[i] = m;
	}
    }

    function show(string memory name, int256 measured, int256 claimed) internal {
	int256 moves = int256(WINDOWS * STEPS);
	emit log_named_decimal_int(name, measured / moves, 12);
	if (claimed != 0) emit log_named_decimal_int("      claimed", claimed / moves, 12);
    }

    /// @dev X / Y moves about 4.04% per step with the default news
    function loud() internal pure returns (Float) { return FloatLib.toFloat(668, 3); }
    function quiet() internal pure returns (Float) { return FloatLib.toFloat(2475, 4); }

}

contract HedgedStripTest is HedgedStripSetup {
    function test__unit__LoudOnePercentPool() external noGasMetering {
	Sums[2] memory m = run(ONE_PERCENT, loud(), 0);
	assertGt(net(m[0], true, OUTSIDE_HEDGE), 0, "E3 long");
	assertLt(net(m[1], false, OUTSIDE_HEDGE), 0, "E3 short");
	assertLt(net(m[1], false, ONE_PERCENT), 0, "E4 short");
    }

    function test__unit__QuietOnePercentPool() external noGasMetering {
	Sums[2] memory m = run(ONE_PERCENT, quiet(), 0);
	assertLt(net(m[0], true, OUTSIDE_HEDGE), 0, "E3 long");
	assertGt(net(m[1], false, OUTSIDE_HEDGE), 0, "E3 short");
	assertLt(net(m[1], false, ONE_PERCENT), 0, "E4 short");
    }

    function test__unit__LoudLowFeePool() external noGasMetering {
	Sums[2] memory m = run(OUTSIDE_HEDGE, loud(), 0);
	assertGt(net(m[0], true, OUTSIDE_HEDGE), 0, "E5 long");
	assertLt(net(m[1], false, OUTSIDE_HEDGE), 0, "E5 short");
    }

    function test__unit__QuietLowFeePool() external noGasMetering {
	Sums[2] memory m = run(OUTSIDE_HEDGE, quiet(), 0);
	assertLt(net(m[1], false, OUTSIDE_HEDGE), 0, "E5 short");
    }

    function test__unit__LoudCrowdedPool() external noGasMetering { crowded(loud()); }
    function test__unit__QuietCrowdedPool() external noGasMetering { crowded(quiet()); }

    function crowded(Float factor) internal {
	run(ONE_PERCENT, factor, 0.5e18);
	assertApproxEqRel(removed, sold * 3 / 4, STEP_TOLERANCE, "E6 removed share");
    }

    /// @dev Not a pass mark, and written after the first results: what Panoptic takes besides the premium. The opening fee
    /// is paid once, on the notional, which is large because the legs span a very wide price range. Interest is for one day, with almost all collateral idle, as here: a busy pool charges more.
    function test__unit__ReportFeesOutsideTheClaim() external {
	(int24[] memory path,) = this.beliefPath(defaultBeliefs(FloatLib.ZERO), PoolKind.X_OVER_Y, 0);
	vm.recordLogs();
	open(ONE_PERCENT, path[0], 0);
	(int256 fee0, int256 fee1) = commissionOf(long_.owner);
	uint256 sqrtPrice = sqrtPriceNow();
	int256 opening = perUnit(fee0, fee1, sqrtPrice, long_.liquidity);
	assertGt(opening, 0);
	emit log_named_decimal_int("opening fee, long, in 1e-6", opening, 12);

	// checked against the notional of the legs: 3 basis points of it
	int256 notional0;
	int256 notional1;
	for (uint256 leg = 0; leg < ENSEMBLER_NUMBER_ACTUATORS; leg++) {
	    TokenId id = TokenId.wrap(long_.ids[0]);
	    (int24 lower, int24 upper) = id.asTicks(leg);
	    uint256 size = BUYER_SIZE * id.optionRatio(leg);
	    uint160 a = TickMath.getSqrtPriceAtTick(lower);
	    uint160 b = TickMath.getSqrtPriceAtTick(upper);
	    uint128 liquidity = LiquidityAmounts.getLiquidityForAmount0(a, b, size);
	    emit log_named_int("leg, lowest tick ", lower);
	    emit log_named_int("     highest tick", upper);
	    if (id.tokenType(leg) == 0) notional0 += int256(size);
	    else notional1 += int256(uint256(SqrtPriceMath.getAmount1Delta(a, b, liquidity, false)));
	}
	int256 notional = perUnit(notional0, notional1, sqrtPrice, long_.liquidity);
	emit log_named_decimal_int("notional over liquidity * sqrt(price)", notional, 18);
	assertApproxEqRel(opening, notional * 3 / 10000, 0.001e18);
	(Reading memory l0, Reading memory s0) = read();
	vm.warp(block.timestamp + 1 days);
	(Reading memory l1, Reading memory s1) = read();
	emit log_named_decimal_int("a quiet day, long, in 1e-6 ", perUnit(l1.strip0 - l0.strip0, l1.strip1 - l0.strip1, sqrtPrice, long_.liquidity), 12);
	emit log_named_decimal_int("a quiet day, short, in 1e-6", perUnit(s1.strip0 - s0.strip0, s1.strip1 - s0.strip1, sqrtPrice, short_.liquidity), 12);
    }
}
