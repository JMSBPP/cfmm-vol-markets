// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@cfmm-vol-markets/BaseTest.t.sol";
import {Float, FloatLib} from "@cavalre/FloatLib.sol";
import {FixedPointMathLib} from "solady/utils/FixedPointMathLib.sol";

/// @dev Solidity reference: every cavalre FloatLib function behind the exact
///      ABI that test/harness/numerics/FloatHarness.plk exposes, so the same
///      calldata can be replayed against both.
contract FloatRef {
    using FloatLib for Float;

    function from(int256 m, int256 e) external pure returns (Float) { return FloatLib.from(m, e); }
    function normalize(Float a) external pure returns (Float) { return FloatLib.normalize(a); }
    function normalizeME(int256 m, int256 e) external pure returns (Float) { return FloatLib.normalize(m, e); }
    function shift(Float a, int256 i) external pure returns (Float) { return FloatLib.shift(a, i); }
    function align(Float a, Float b) external pure returns (Float, Float) { return FloatLib.align(a, b); }
    function isEQ(Float a, Float b) external pure returns (bool) { return a.isEQ(b); }
    function isGT(Float a, Float b) external pure returns (bool) { return a.isGT(b); }
    function isGEQ(Float a, Float b) external pure returns (bool) { return a.isGEQ(b); }
    function isLT(Float a, Float b) external pure returns (bool) { return a.isLT(b); }
    function isLEQ(Float a, Float b) external pure returns (bool) { return a.isLEQ(b); }
    function isZero(Float a) external pure returns (bool) { return a.isZero(); }
    function abs(Float a) external pure returns (Float) { return a.abs(); }
    function neg(Float a) external pure returns (Float) { return FloatLib.minus(a); }
    function plus(Float a, Float b) external pure returns (Float) { return a.plus(b); }
    function minus(Float a, Float b) external pure returns (Float) { return a.minus(b); }
    function times(Float a, Float b) external pure returns (Float) { return a.times(b); }
    function divide(Float a, Float b) external pure returns (Float) { return a.divide(b); }
    function fullMulDiv(Float a, Float b, Float c) external pure returns (Float) { return FloatLib.fullMulDiv(a, b, c); }
    function toInt(Float a, uint8 d) external pure returns (int256) { return a.toInt(d); }
    function toUInt(Float a, uint8 d) external pure returns (uint256) { return a.toUInt(d); }
    function toFloat(uint256 a, uint8 d) external pure returns (Float) { return FloatLib.toFloat(a, d); }
    function floatToQ64x96(Float a) external pure returns (uint256) { return FloatLib.toQ64x96(a); }
    function round(Float a, uint256 digits) external pure returns (Float) { return a.round(digits); }
    function parts(Float a) external pure returns (Float, Float) { return a.parts(); }
    function exp(Float a) external pure returns (Float) { return a.exp(); }
    function log(Float a) external pure returns (Float) { return a.log(); }
    function powUint(Float a, uint256 n) external pure returns (Float) { return a.powUint(n); }
    function powInt(Float a, int256 n) external pure returns (Float) { return a.powInt(n); }
    function pow(Float a, Float e) external pure returns (Float) { return a.pow(e); }
    function sqrt(Float a) external pure returns (Float) { return a.sqrt(); }
    function expWad(int256 x) external pure returns (int256) { return FixedPointMathLib.expWad(x); }
    function lnWad(int256 x) external pure returns (int256) { return FixedPointMathLib.lnWad(x); }
}

/// @dev Differential equivalence: Float.plk vs cavalre FloatLib.
///      For every call: revert-parity (both revert or neither) and, when both
///      succeed, byte-identical return data. Revert *data* is not compared
///      (Plank reverts empty; Solidity emits Panic/custom errors).
contract FloatParityTest is BaseTest {
    address floatHarness = makeAddr("cfmm-vol-markets.floatHarness");
    FloatRef ref;

    uint256 constant GAS = 5_000_000;

    function setUp() public override {
        super.setUp();
        deployCodeTo(floatHarness, compilePlank("test/harness/numerics/FloatHarness.plk"));
        ref = new FloatRef();
    }

    function _diff(bytes memory cd) internal {
        (bool okRef, bytes memory rRef) = address(ref).call{gas: GAS}(cd);
        (bool okPlk, bytes memory rPlk) = floatHarness.call{gas: GAS}(cd);
        assertEq(okPlk, okRef, "revert parity");
        if (okRef) assertEq(rPlk, rRef, "value parity");
    }

    /// structured float: random int72 mantissa, int16 exponent
    function _f(int72 m, int16 e) internal pure returns (Float) {
        return FloatLib.from(int256(m), int256(e));
    }

    // ---------------- helpers / normalize / shift / align ----------------
    function test__fuzz__from(int256 m, int256 e) external { _diff(abi.encodeCall(FloatRef.from, (m, e))); }
    function test__fuzz__normalize(int72 m, int16 e) external { _diff(abi.encodeCall(FloatRef.normalize, (_f(m, e)))); }
    function test__fuzz__normalizeRaw(int256 x) external { _diff(abi.encodeCall(FloatRef.normalize, (Float.wrap(x)))); }
    function test__fuzz__normalizeME(int256 m, int256 e) external { _diff(abi.encodeCall(FloatRef.normalizeME, (m, e))); }
    function test__fuzz__shift(int72 m, int16 e, int16 i) external { _diff(abi.encodeCall(FloatRef.shift, (_f(m, e), int256(i)))); }
    function test__fuzz__align(int72 ma, int16 ea, int72 mb, int16 eb) external {
        _diff(abi.encodeCall(FloatRef.align, (_f(ma, ea), _f(mb, eb))));
    }
    function test__fuzz__alignNear(int72 ma, int8 ea, int72 mb, int8 eb) external {
        _diff(abi.encodeCall(FloatRef.align, (_f(ma, ea), _f(mb, eb))));
    }

    // ---------------------------- comparisons ----------------------------
    function test__fuzz__compare(int72 ma, int8 ea, int72 mb, int8 eb) external {
        Float a = _f(ma, ea);
        Float b = _f(mb, eb);
        _diff(abi.encodeCall(FloatRef.isEQ, (a, b)));
        _diff(abi.encodeCall(FloatRef.isGT, (a, b)));
        _diff(abi.encodeCall(FloatRef.isGEQ, (a, b)));
        _diff(abi.encodeCall(FloatRef.isLT, (a, b)));
        _diff(abi.encodeCall(FloatRef.isLEQ, (a, b)));
        _diff(abi.encodeCall(FloatRef.isZero, (a)));
        _diff(abi.encodeCall(FloatRef.isEQ, (a, a)));
    }

    // ----------------------------- arithmetic ----------------------------
    function test__fuzz__unary(int72 m, int16 e) external {
        _diff(abi.encodeCall(FloatRef.abs, (_f(m, e))));
        _diff(abi.encodeCall(FloatRef.neg, (_f(m, e))));
    }
    function test__fuzz__arith(int72 ma, int16 ea, int72 mb, int16 eb) external {
        Float a = _f(ma, ea);
        Float b = _f(mb, eb);
        _diff(abi.encodeCall(FloatRef.plus, (a, b)));
        _diff(abi.encodeCall(FloatRef.minus, (a, b)));
        _diff(abi.encodeCall(FloatRef.times, (a, b)));
        _diff(abi.encodeCall(FloatRef.divide, (a, b)));
    }
    function test__fuzz__arithNear(int72 ma, int8 ea, int72 mb, int8 eb) external {
        Float a = _f(ma, ea);
        Float b = _f(mb, eb);
        _diff(abi.encodeCall(FloatRef.plus, (a, b)));
        _diff(abi.encodeCall(FloatRef.minus, (a, b)));
    }
    function test__fuzz__arithRaw(int256 a, int256 b) external {
        _diff(abi.encodeCall(FloatRef.plus, (Float.wrap(a), Float.wrap(b))));
        _diff(abi.encodeCall(FloatRef.times, (Float.wrap(a), Float.wrap(b))));
        _diff(abi.encodeCall(FloatRef.divide, (Float.wrap(a), Float.wrap(b))));
    }
    function test__fuzz__fullMulDiv(int72 ma, int16 ea, int72 mb, int16 eb, int72 mc, int16 ec) external {
        _diff(abi.encodeCall(FloatRef.fullMulDiv, (_f(ma, ea), _f(mb, eb), _f(mc, ec))));
    }

    // ----------------------------- conversions ---------------------------
    function test__fuzz__toInt(int72 m, int8 e, uint8 d) external {
        _diff(abi.encodeCall(FloatRef.toInt, (_f(m, e), d)));
        _diff(abi.encodeCall(FloatRef.toUInt, (_f(m, e), d)));
    }
    function test__fuzz__toIntRaw(int256 x, uint8 d) external {
        _diff(abi.encodeCall(FloatRef.toInt, (Float.wrap(x), d)));
        _diff(abi.encodeCall(FloatRef.toUInt, (Float.wrap(x), d)));
    }
    function test__fuzz__toFloat(uint256 a, uint8 d) external { _diff(abi.encodeCall(FloatRef.toFloat, (a, d))); }
    function test__fuzz__toQ64x96(int72 m, int16 e) external { _diff(abi.encodeCall(FloatRef.floatToQ64x96, (_f(m, e)))); }

    // -------------------------- special functions ------------------------
    function test__fuzz__round(int72 m, int16 e, uint256 digits) external {
        _diff(abi.encodeCall(FloatRef.round, (_f(m, e), digits)));
        _diff(abi.encodeCall(FloatRef.round, (_f(m, e), digits % 24)));
    }
    function test__fuzz__parts(int72 m, int16 e) external { _diff(abi.encodeCall(FloatRef.parts, (_f(m, e)))); }
    function test__fuzz__partsNear(int72 m, int8 e) external { _diff(abi.encodeCall(FloatRef.parts, (_f(m, e)))); }
    function test__fuzz__expWad(int256 x) external { _diff(abi.encodeCall(FloatRef.expWad, (x))); }
    function test__fuzz__expWadRange(int256 x) external {
        x = bound(x, -42e18, 136e18);
        _diff(abi.encodeCall(FloatRef.expWad, (x)));
    }
    function test__fuzz__lnWad(int256 x) external { _diff(abi.encodeCall(FloatRef.lnWad, (x))); }
    function test__fuzz__exp(int72 m, int8 e) external { _diff(abi.encodeCall(FloatRef.exp, (_f(m, e)))); }
    function test__fuzz__expSmall(int72 m) external { _diff(abi.encodeCall(FloatRef.exp, (_f(m, -20)))); }
    function test__fuzz__log(int72 m, int16 e) external { _diff(abi.encodeCall(FloatRef.log, (_f(m, e)))); }
    function test__fuzz__sqrt(int72 m, int8 e) external { _diff(abi.encodeCall(FloatRef.sqrt, (_f(m, e)))); }
    function test__fuzz__pow(int72 mb, int8 eb, int72 me, int8 ee) external {
        _diff(abi.encodeCall(FloatRef.pow, (_f(mb, eb), _f(me, ee))));
    }
    function test__fuzz__powSmall(int72 mb, int72 me) external {
        _diff(abi.encodeCall(FloatRef.pow, (_f(mb, -20), _f(me, -21))));
    }
    function test__fuzz__powUint(int72 m, int8 e, uint256 n) external {
        _diff(abi.encodeCall(FloatRef.powUint, (_f(m, e), n)));
        _diff(abi.encodeCall(FloatRef.powUint, (_f(m, e), n % 40)));
    }
    function test__fuzz__powInt(int72 m, int8 e, int256 n) external {
        _diff(abi.encodeCall(FloatRef.powInt, (_f(m, e), n)));
        _diff(abi.encodeCall(FloatRef.powInt, (_f(m, e), n % 40)));
    }

    // ------------------------------- edges -------------------------------
    function test__edges() external {
        Float[8] memory xs = [
            FloatLib.ZERO, FloatLib.ONE, FloatLib.HALF, FloatLib.TEN, FloatLib.PI,
            FloatLib.minus(FloatLib.ONE), FloatLib.from(type(int72).min, 0), FloatLib.from(type(int72).max, -80)
        ];
        for (uint256 i; i < xs.length; ++i) {
            _diff(abi.encodeCall(FloatRef.normalize, (xs[i])));
            _diff(abi.encodeCall(FloatRef.neg, (xs[i])));
            _diff(abi.encodeCall(FloatRef.abs, (xs[i])));
            _diff(abi.encodeCall(FloatRef.exp, (xs[i])));
            _diff(abi.encodeCall(FloatRef.log, (xs[i])));
            _diff(abi.encodeCall(FloatRef.sqrt, (xs[i])));
            _diff(abi.encodeCall(FloatRef.parts, (xs[i])));
            _diff(abi.encodeCall(FloatRef.floatToQ64x96, (xs[i])));
            for (uint256 j; j < xs.length; ++j) {
                _diff(abi.encodeCall(FloatRef.plus, (xs[i], xs[j])));
                _diff(abi.encodeCall(FloatRef.minus, (xs[i], xs[j])));
                _diff(abi.encodeCall(FloatRef.times, (xs[i], xs[j])));
                _diff(abi.encodeCall(FloatRef.divide, (xs[i], xs[j])));
                _diff(abi.encodeCall(FloatRef.isLT, (xs[i], xs[j])));
                _diff(abi.encodeCall(FloatRef.pow, (xs[i], xs[j])));
            }
        }
        _diff(abi.encodeCall(FloatRef.normalizeME, (type(int256).min, 0)));
        _diff(abi.encodeCall(FloatRef.shift, (FloatLib.ONE, type(int256).min)));
        _diff(abi.encodeCall(FloatRef.powInt, (FloatLib.TWO, type(int256).min)));
        _diff(abi.encodeCall(FloatRef.powInt, (FloatLib.ZERO, -1)));
        _diff(abi.encodeCall(FloatRef.toFloat, (type(uint256).max, 0)));
        _diff(abi.encodeCall(FloatRef.toInt, (FloatLib.from(1, 59), 18)));
        _diff(abi.encodeCall(FloatRef.toInt, (FloatLib.from(1, -96), 18)));
        _diff(abi.encodeCall(FloatRef.toUInt, (FloatLib.from(1, 60), 18)));
        _diff(abi.encodeCall(FloatRef.expWad, (int256(135305999368893231589))));
        _diff(abi.encodeCall(FloatRef.expWad, (int256(-41446531673892822313))));
        _diff(abi.encodeCall(FloatRef.lnWad, (int256(0))));
        _diff(abi.encodeCall(FloatRef.lnWad, (int256(1))));
    }

    function test__FloatToQ64x96Values() external pure {
        assertEq(FloatLib.toQ64x96(FloatLib.ONE), 1 << 96);
        assertEq(FloatLib.toQ64x96(FloatLib.HALF), 1 << 95);
        assertEq(FloatLib.toQ64x96(FloatLib.from(1, -60)), 0);
    }
}
