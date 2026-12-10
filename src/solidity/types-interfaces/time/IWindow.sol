// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

enum WindowState {
	NotSet_1,
	NotSet_2,
	WindowNotInitialized,
	WindowInitialized
}
bytes32 constant WINDOW_SLOT = 0x11a586e09432f3d1b89c99706d3b8f3173c77004ae593e7e676b5ed839be424c;

interface IWindow {
    enum WindowDeltaType{
	EVENT_COUNT,
	Seconds
    }

    error InvalidWindowRuntimeConstructor();
    error InvalidWindowIdx();
    event WindowDeltaTimeData(uint256,uint256,uint256);
    function set_window(uint256) external;
    function windowDelta(WindowDeltaType) external returns (uint256);
}
