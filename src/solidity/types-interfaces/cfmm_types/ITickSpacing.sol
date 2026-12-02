// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

bytes32 constant TICK_SPACING_SLOT = 0xf21ff12c997bb9e034b4c86d66ba5b6ceb2a3b177ea03c1656edb0264e54224b;

uint24 constant MIN_TICK_SPACING = 1;
uint24 constant MAX_TICK_SPACING = 500;

interface ITickSpacing {
    error TickSpacingNotOnStorage();
    function set_tick_spacing(uint24) external;
    function read_tick_spacing() external returns(uint24);
}
