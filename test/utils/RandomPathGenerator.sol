// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {RandomLib} from "@cavalre/RandomLib.sol";
import {MIN_TICK, MAX_TICK} from "@type-interfaces/cfmm_types/ITick.sol";

using FloatLib for Float;

// ============================= Float <-> Tick ==========================================

/// @dev ln(1.0001), so that ln(price) = tick * ln(1.0001)
function LogTickBase() pure returns (Float) {
    return FloatLib.normalize(99_995_000_333_308_335_333, -24);
}

function fromIntToFloat(int256 n) pure returns (Float) {
    return FloatLib.normalize(n, 0);
}

/// @dev Nearest integer. `FloatLib.toInt(x)` is NOT this: it returns x scaled by 1e18.
function fromFloatToInt(Float x) pure returns (int256) {
    Float half = FloatLib.HALF;
    return FloatLib.toInt(x.isLT(FloatLib.ZERO) ? x.minus(half) : x.plus(half), 0);
}

function fromTickToFloat(int24 tick) pure returns (Float) {
    return fromIntToFloat(int256(tick));
}

/// @dev Nearest tick, clamped to [MIN_TICK, MAX_TICK].
function fromFloatToTick(Float x) pure returns (int24) {
    if (x.isLEQ(fromTickToFloat(MIN_TICK))) return MIN_TICK;
    if (x.isGEQ(fromTickToFloat(MAX_TICK))) return MAX_TICK;
    return int24(fromFloatToInt(x));
}

function fromTickToLogPrice(int24 tick) pure returns (Float) {
    return fromTickToFloat(tick).times(LogTickBase());
}

function fromLogPriceToTick(Float logPrice) pure returns (int24) {
    return fromFloatToTick(logPrice.divide(LogTickBase()));
}

// ============================= TickPath ==========================================

/// @dev The path lives in log-price space: rounding to a tick (and to the tick spacing) is only
/// applied to what is read from it, so rounding errors do not accumulate along the path.
struct TickPath {
    uint256 seed;
    uint256 step;
    Float logPrice;
}

/// @dev Per step of the path. Constant volatility, hence constant variance.
struct GBMParams {
    Float drift;
    Float volatility;
}

/// @dev \(\sigma_{GBM} \mapsto (\sigma_{loc}^{GBM})^2\), in ticks^2 per step. Constant: it ignores the state.
function localVarianceFromGBM(Float gbmVolatility) pure returns (Float) {
    Float localVolatility = gbmVolatility.divide(LogTickBase());
    return localVolatility.times(localVolatility);
}

function newTickPath(uint256 seed, int24 initTick) pure returns (TickPath memory) {
    return TickPath({seed: seed, step: 0, logPrice: fromTickToLogPrice(initTick)});
}

/// @dev Exact GBM step: ln S(t+1) = ln S(t) + (mu - sigma^2 / 2) + sigma Z, with Z ~ N(0,1).
/// Every step hashes its own seed. The stateful draws of RandomLib are not independent: the
/// uniform that seeds a draw is the second uniform of the previous one.
function nextGBM(TickPath memory path, GBMParams memory params) pure returns (TickPath memory) {
    Float mean = params.drift.minus(params.volatility.times(params.volatility).divide(FloatLib.TWO));
    (Float logReturn,) = RandomLib.randomNormal(
        uint256(keccak256(abi.encode(path.seed, path.step))), mean, params.volatility
    );
    return TickPath({seed: path.seed, step: path.step + 1, logPrice: path.logPrice.plus(logReturn)});
}

function tickOnPath(TickPath memory path) pure returns (int24) {
    return fromLogPriceToTick(path.logPrice);
}
