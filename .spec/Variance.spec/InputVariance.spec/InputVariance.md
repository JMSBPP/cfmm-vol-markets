

cbytes to represent floats and pass them TickRealizedVariance values.

3 day 20 bps volatility -> TickRealizedVolatilityValue


## BpsToTickVarianceValue= fn(v:bps) TickVarianceValue ^ TickVarianceValue= fn(tv :TickVarianceValue) bps


// CHECKPOINT
Let's read and interpret a trace:
    │   ├─ [0] VM::getBlockTimestamp() [staticcall]
    │   ├─ [28184] VolatilityOracleTest::initialize(InitializeParams({ time: 1795874758 [1.795e9], tick:     │   ├─ [20199] cfmm-vol-markets.stateObserver::syncStateObserverWrtSys()
    │   ├─ [3095] cfmm-vol-markets.main::read_tick_spacing()
    │   │   └─ ← [Return] 280
    │   │   ├─ [3385143] cfmm-vol-markets.sys::updateTick(0, 288680 [2.886e5])
    │   │   │   ├─ [3260250] cfmm-vol-markets.stateObserver::updateTick(0, 288680 [2.886e5])
    │   │   │   │   ├─ [25064] 0x1d2343575D376f36fd4B890c692840C14A4B1697::update(UpdateParams({ advanceTimeBy: 10, tick: 288680 [2.886e5] })) [delegatecall]
    │   │   │   │   │   └─ ← [Return]
    │   │   │   │   ├─ [3755] 0x1d2343575D376f36fd4B890c692840C14A4B1697::getAverageVolatility() [delegatecall]
    │   │   │   │   │   └─ ← [Return] 23479697988 [2.347e10]
    │   │   │   ├─ emit WindowDeltaTimeData(: 1795874748 [1.795e9], : 20, : 1795874768 [1.795e9])
    │   │   │   ├─ [299] cfmm-vol-markets.stateObserver::syncStateObserverWrtSys()
    │   ├─ [1893] cfmm-vol-markets.main::read_tick()
    │   │   │   │   └─ ← [Return] 288680 [2.886e5]
    │   ├─ [0] VM::getBlockTimestamp() [staticcall]
    │   │   └─ ← [Return] 1795874778 [1.795e9]
    │   │   ├─ [149679] cfmm-vol-markets.sys::updateTick(288680 [2.886e5], 366240 [3.662e5])
    │   │   │   ├─ [50961] cfmm-vol-markets.stateObserver::updateTick(288680 [2.886e5], 366240 [3.662e5])
    │   │   │   │   ├─ [25064] 0x1d2343575D376f36fd4B890c692840C14A4B1697::update(UpdateParams({ advanceTimeBy: 40, tick: 366240 [3.662e5] })) [delegatecall]
    │   │   │   │   │   └─ ← [Return]
    │   │   │   │   ├─ [3755] 0x1d2343575D376f36fd4B890c692840C14A4B1697::getAverageVolatility() [delegatecall]
    │   │   │   │   │   └─ ← [Return] 15092086796 [1.509e10]
    │   │   │   ├─ emit WindowDeltaTimeData(: 1795874768 [1.795e9], : 20, : 1795874788 [1.795e9])
    │   │   │   ├─ [299] cfmm-vol-markets.stateObserver::syncStateObserverWrtSys()
    │   │   ├─ [970] cfmm-vol-markets.sys::read_tick() [staticcall]
    │   │   │   ├─ [311] cfmm-vol-markets.stateObserver::read_tick() [staticcall]
    │   │   │   │   └─ ← [Return] 366240 [3.662e5]
    │   │   ├─ [230771] cfmm-vol-markets.sys::updateTick(366240 [3.662e5], -880600 [-8.806e5])
    │   │   │   ├─ [50961] cfmm-vol-markets.stateObserver::updateTick(366240 [3.662e5], -880600 [-8.806e5    │   │   │   │   ├─ [25064] 0x1d2343575D376f36fd4B890c692840C14A4B1697::update(UpdateParams({ advanceTimeBy: 40, tick: -880600 [-8.806e5] })) [delegatecall]
    │   │   │   │   │   └─ ← [Return]
    │   │   │   │   ├─ [3755] 0x1d2343575D376f36fd4B890c692840C14A4B1697::getAverageVolatility() [delegatecall]
    │   │   │   │   │   └─ ← [Return] 13412163149 [1.341e10]
    │   │   │   ├─ emit WindowDeltaTimeData(: 1795874788 [1.795e9], : 20, : 1795874808 [1.795e9])
    │   │   │   ├─ [299] cfmm-vol-markets.stateObserver::syncStateObserverWrtSys()
    │   ├─ [0] VM::getBlockTimestamp() [staticcall]
    │   │   ├─ [970] cfmm-vol-markets.sys::read_tick() [staticcall]
    │   │   │   ├─ [311] cfmm-vol-markets.stateObserver::read_tick() [staticcall]
    │   │   │   │   └─ ← [Return] -880600 [-8.806e5]
    │   │   ├─ [202814] cfmm-vol-markets.sys::updateTick(-880600 [-8.806e5], 321160 [3.211e5])
    │   │   │   ├─ [50961] cfmm-vol-markets.stateObserver::updateTick(-880600 [-8.806e5], 321160 [3.211e5    │   │   │   │   ├─ [25064] 0x1d2343575D376f36fd4B890c692840C14A4B1697::update(UpdateParams({ advanceTimeBy: 40, tick: 321160 [3.211e5] })) [delegatecall]
    │   │   │   │   │   └─ ← [Return]
    │   │   │   │   ├─ [3755] 0x1d2343575D376f36fd4B890c692840C14A4B1697::getAverageVolatility() [delegatecall]
    │   │   │   │   │   └─ ← [Return] 297144225070 [2.971e11]
    │   │   │   ├─ emit WindowDeltaTimeData(: 1795874808 [1.795e9], : 20, : 1795874828 [1.795e9])
    │   │   │   ├─ [299] cfmm-vol-markets.stateObserver::syncStateObserverWrtSys()
    │   ├─ [0] VM::getBlockTimestamp() [staticcall]
    │   │   └─ ← [Return] 1795874828 [1.795e9]
    │   ├─ [0] VM::warp(1795874838 [1.795e9])
    │   │   ├─ [970] cfmm-vol-markets.sys::read_tick() [staticcall]
    │   │   │   ├─ [311] cfmm-vol-markets.stateObserver::read_tick() [staticcall]
    │   │   │   │   └─ ← [Return] 321160 [3.211e5]
    │   │   ├─ [179392] cfmm-vol-markets.sys::updateTick(321160 [3.211e5], -450520 [-4.505e5])
    │   │   │   ├─ [50961] cfmm-vol-markets.stateObserver::updateTick(321160 [3.211e5], -450520 [-4.505e5    │   │   │   │   ├─ [25064] 0x1d2343575D376f36fd4B890c692840C14A4B1697::update(UpdateParams({ advanceTimeBy: 40, tick: -450520 [-4.505e5] })) [delegatecall]
    │   │   │   │   │   └─ ← [Return]
    │   │   │   │   ├─ [3755] 0x1d2343575D376f36fd4B890c692840C14A4B1697::getAverageVolatility() [delegatecall]
    │   │   │   │   │   └─ ← [Return] 254474366736 [2.544e11]
    │   │   │   ├─ emit WindowDeltaTimeData(: 1795874828 [1.795e9], : 20, : 1795874848 [1.795e9])
    │   │   │   ├─ [299] cfmm-vol-markets.stateObserver::syncStateObserverWrtSys()



From here:
 \(\Delta i = 280\)

(  0,     288680 , 10  )       -> 23479697988  -> 11
( 288680 , 366240,  40 )       -> 15092086796  -> 11
( 366240 , -880600,  40)       -> 13412163149  -> 11
(-880600 , 321160,   40)       -> 297144225070 -> 12
(321160  , -450520,   40)      -> 254474366736 -> 12



With:

\(\Delta i = 77\)
	                                            -> 10

\(\Delta i = 1\)
	                                            -> 10


> \(\Delta i\) does not alter the scaling of volatility. \(Delta t\) DOES

A fixed \(\Delta t = 40 \) leaves scaling between 10 and 11

### RawBaseTenCut
Under `RawBaseTenCut` heuristic of dividing by 10^{11}

We have :
        RawBaseTenCut:
                        - >  23 bps 
                        - >  15 bps
                        - >  13 bps
                        - >  29 bps   
                        - >  26 bps 

> The inverse mapping looses LOTS of precision

## TimePeriodToWindowTimestamp = fn ( t :TimePeriod) WindowTimestamp

We aim to obtain the terminal WindowTimestamp given a time period.

<### RawAdditiveForward

Consider We have t  = '3 hours' then `RawAdditiveForward` outputs 

WindowTimestamp =  now + 3 hours


## WindowTimestampToWindow fn (W_T :WindowTimestamp) WindowV2

> This MUST force WindowFinished at WindowTimestamp input W_T

WindowFinished = (WindowLen == WindowIdx)

t = W_T -> (WindowLen == WindowIdx)


### WindowCurrentTimeFollower 

Consider a WindowIdx = t and WindowLen = W_T clearly This is the simplest implementation that satisfies the requirement


## fn ( RawBaseTenCut ,RawAdditiveForward) RawMostInexactVarianceOrder





