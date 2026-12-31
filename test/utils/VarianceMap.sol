// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {Context, TickDisturbance, localVariance} from "@cfmm-vol-markets/BaseTest.t.sol";
import {LogTickBase, fromIntToFloat, fromFloatToInt} from "@test/utils/RandomPathGenerator.sol";

using FloatLib for Float;

/// @dev \(\sigma_{step}^2 = \frac{1}{W_{len}} \sum \sigma_{loc}^2 (\texttt{TickDisturbance}_t)\), in ticks^2.
function stepVariance(Context memory ctx, TickDisturbance[] memory window) pure returns (Float) {
    Float sum = FloatLib.ZERO;
    for (uint256 t = 0; t < window.length; t++) sum = sum.plus(localVariance(ctx, window[t]));
    return sum.divide(fromIntToFloat(int256(window.length)));
}

/// @dev What the observer tracks on a path of ticks that last the same: the time average of
/// (tick - running mean)^2, with the mean moving linearly on every interval, as Algebra does.
/// The last tick has not lasted yet, so it does not count.
function realizedVarianceOnPath(int256[] memory ticks) pure returns (uint256) {
    int256 sum;
    int256 mean = ticks[0] * 1e6;
    int256 total;
    for (uint256 t = 0; t + 1 < ticks.length; t++) {
	sum += ticks[t];
	int256 newMean = sum * 1e6 / int256(t + 1);
	int256 b = ticks[t] * 1e6 - mean;
	int256 k = mean - newMean;
	total += k * k / 3 + b * k + b * b;
	mean = newMean;
    }
    return uint256(total) / (ticks.length - 1) / 1e12;
}

/// @dev Drift of the tick per step on a driftless GBM: \(-\frac{\sigma_{GBM}^2}{2 \ln 1.0001} = -\frac{\ln 1.0001}{2} \sigma_{step}^2\)
function driftFromStepVariance(Float stepVar) pure returns (Float) {
    return stepVar.times(LogTickBase()).divide(FloatLib.TWO).minus();
}

/// @dev \(E[\sigma_{rv}]\) from \(\sigma_{step}^2\), exact for independent steps. The realized variance is quadratic on
/// the steps, so its mean is the sum over one shock of size \(\sigma_{step}\) at each step, plus the drift alone.
function realizedFromStepVariance(Float stepVar, uint256 windowLen) pure returns (uint256 expected) {
    int256 volatility = fromFloatToInt(stepVar.sqrt());
    int256 drift = fromFloatToInt(driftFromStepVariance(stepVar));
    int256[] memory ticks = new int256[](windowLen + 1);
    for (uint256 shocked = 1; shocked <= windowLen; shocked++) {
	for (uint256 t = 0; t <= windowLen; t++) ticks[t] = t >= shocked ? volatility : int256(0);
	expected += realizedVarianceOnPath(ticks);
    }
    for (uint256 t = 0; t <= windowLen; t++) ticks[t] = drift * int256(t);
    expected += realizedVarianceOnPath(ticks);
}

/// @dev Inverse of the above: \(\sigma_{rv} \mapsto \sigma_{step}^2\), with the drift of the process on the context.
function stepFromRealizedVariance(Context memory ctx, uint88 tickRealizedVariance, uint256 windowLen) pure returns (Float) {
    Float stepVar = stepVariance(ctx, new TickDisturbance[](windowLen));
    return stepVar.times(fromIntToFloat(int256(uint256(tickRealizedVariance)))).divide(
	fromIntToFloat(int256(realizedFromStepVariance(stepVar, windowLen)))
    );
}

/// @dev Mean premia of a step per unit of liquidity * sqrt(price): \(E[2 \sinh(|x| / 4)]\), with \(x\) the log-return,
/// \(N(-\sigma^2/2, \sigma^2)\). It is \(\frac{\sigma}{2} \sqrt{2 / \pi} \, (1 + \delta^2 / 2 - \delta^4 / 24)(1 + \sigma^2 / 48)\)
/// with \(\delta = \sigma / 2\): the size of the move, its drift, and the curvature of sqrt(price).
function premiaFromStepVariance(Float stepVar) pure returns (Float) {
    Float volatility = stepVar.sqrt().times(LogTickBase());
    Float variance = volatility.times(volatility);
    Float drift2 = variance.divide(FloatLib.FOUR);
    Float drift = FloatLib.ONE.plus(drift2.divide(FloatLib.TWO)).minus(drift2.times(drift2).divide(fromIntToFloat(24)));
    Float curvature = FloatLib.ONE.plus(variance.divide(fromIntToFloat(48)));
    // sqrt(2 / pi)
    Float meanMove = FloatLib.normalize(797_884_560_802_865_355_880, -21);
    return volatility.divide(FloatLib.TWO).times(meanMove).times(drift).times(curvature);
}

/// @dev Volatilities that the realized variance can resolve: from 2 tick spacings per step, or rounding to the
/// spacing distorts it, to 0.75, or the price can leave the strip.
function admissibleGBMVolatility(uint256 seed, uint24 tickSpacing) pure returns (Float) {
    uint256 lo = 2 * uint256(tickSpacing) * 1e14;
    return FloatLib.toFloat(lo + seed % (0.75e18 - lo + 1), 18);
}
