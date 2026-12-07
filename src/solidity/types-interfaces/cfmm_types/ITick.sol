// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {SafeCastLib} from "solady/utils/SafeCastLib.sol";

bytes32 constant TICK_SLOT = 0x62b50c96ec7c8db111173d139b431c4ef72820d773cfe40f8537db4c663ab7e6;
int24 constant MIN_TICK = -887272;
int24 constant MAX_TICK = 887272;


interface ITick {
    function set_tick(int24) external;
    function updateTick(int24,int24) external;
    function read_tick() external returns(int24);
}


function roundTick(int24 currentTick, int24 tickSpacing) pure returns (int256 roundedTick) {
    int256 tick = int256(currentTick);
    int256 ts = int256(tickSpacing);
    int256 compressed = tick / ts;
    if (tick < 0 && tick % ts != 0) compressed--; // round towards negative infinity
    roundedTick = compressed * ts;
}

/// @dev Mirrors Tick.plk minTick: spacing-aligned MIN_TICK, inset +tickSpacing when equal.
function usableMin(int24 tickSpacing) pure returns (int24) {
    int24 lo = (MIN_TICK / tickSpacing) * tickSpacing;
    if (lo == MIN_TICK) {
        lo = lo + tickSpacing;
    }
    return lo;
}

/// @dev Mirrors Tick.plk maxTick: spacing-aligned MAX_TICK, inset -tickSpacing when equal.
function usableMax(int24 tickSpacing) pure returns (int24) {
    int24 hi = (MAX_TICK / tickSpacing) * tickSpacing;
    if (hi == MAX_TICK) {
        hi = hi - tickSpacing;
    }
    return hi;
}

function normTickVal(int24 tick, uint24 tickSpacing) pure returns (int24) {
    int24 ts = SafeCastLib.toInt24(uint256(tickSpacing));
    int256 rounded = roundTick(tick, ts);
    int256 lo = int256(usableMin(ts));
    int256 hi = int256(usableMax(ts));
    if (rounded < lo) return int24(lo);
    if (rounded > hi) return int24(hi);
    return int24(rounded);
}
