// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;
import { UD60x18 ,ud } from "@prb/math/UD60x18.sol";
import {Test} from "forge-std/Test.sol";


uint256 constant PARAM_BITS = 51;
uint256 constant PARAM_BITS_MINUS_ONE = 50;
uint256 constant PARAM_AMOUNT = 5;
// START_BIT = PARAM_BITS * (PARAM_AMOUNT - 1)
uint256 constant START_BIT = 204;
uint256 constant PREMIA_LABS_IV_PRECISION = 0.001e18;

error VolatilityOracle__OutOfBounds(int256 value);
function formatParams(int256[5] memory params)  pure returns (bytes32 result) {
        int256 max = int256(1 << PARAM_BITS_MINUS_ONE);
        unchecked {
            for (uint256 i = 0; i < PARAM_AMOUNT; i++) {
                if (params[i] >= max || params[i] <= -max)
                    revert VolatilityOracle__OutOfBounds(params[i]);
            }
        }
        assembly {
            let i := 0

            for {

            } lt(i, PARAM_AMOUNT) {

            } {
                let offset := sub(START_BIT, mul(PARAM_BITS, i))
                let param := mload(add(params, mul(0x20, i)))

                result := add(result, shl(offset, sub(param, shl(PARAM_BITS, shr(PARAM_BITS, param)))))

                i := add(i, 1)
            }
        }
}

// Define input variances from the expected IV's on  v3-contracts VolatilityOracle.t.sol test cases.
// This is to ellaborate on the indea of a user setting a target input variance on the beliefs
// of tested implied variances

struct ExpectedImpliedVarianceValuesPerExpirationProfile {
    UD60x18 LongTerm;
    UD60x18 ShortTerm;
    UD60x18 OnLastInterval;
    UD60x18 OnFirstInterval;
}

struct ImpliedVarianceParameters {
    bytes32 timeParameter;
    bytes32 parameterTwo; // TODO: to be identified --> is the "theta" on their semantics
    bytes32 parameterThree;// TODO: to be identified --> this is the "psi" on their semantics
    bytes32 correlationParameter;
}
    
function ExpectedImpliedVarianceValuesPerExpirationProfileOnPremiumLabs() pure returns (ExpectedImpliedVarianceValuesPerExpirationProfile memory) {
    return ExpectedImpliedVarianceValuesPerExpirationProfile({
	LongTerm: UD60x18.wrap(0.88798013e18),
	ShortTerm: UD60x18.wrap(1.3682433159664105e18),
	OnLastInterval: UD60x18.wrap(0.8715627609068288e18),
	OnFirstInterval: UD60x18.wrap(0.001e18)
   });
}

function ImpliedVarianceParametersOnPremiumLabs () pure returns(ImpliedVarianceParameters memory) {
        int256[5] memory unformattedTimeParameter =   [ int256(2739726027),  int256(35616438356), int256(93150684931),  int256(169863013698), int256(419178082191) ];
        int256[5] memory unformattedParameterTwo = [ int256(1769240990),  int256(19167659692), int256(50651452629),  int256(101097155795), int256(270899488797) ];
        int256[5] memory unformattedParameterThree =   [ int256(37206384846), int256(91562361472), int256(161073555196), int256(282476089989), int256(357980351179) ];
        int256[5] memory unformattedCorrelationParameter =   [ int256(13478),       int256(2014542),     int256(29103450),     int256(376821442),    int256(253923469) ];

	return ImpliedVarianceParameters({
	    timeParameter: formatParams(unformattedTimeParameter),
	    parameterTwo: formatParams(unformattedParameterTwo),
	    parameterThree: formatParams(unformattedParameterThree),
	    correlationParameter: formatParams(unformattedCorrelationParameter)
      });
}
interface IPremiaLabsImpliedVariance {
    function getVolatility(address,UD60x18,UD60x18,UD60x18) external returns(UD60x18);
    function updateParams(
        address[] calldata tokens,
        bytes32[] calldata tau,
        bytes32[] calldata theta,
        bytes32[] calldata psi,
        bytes32[] calldata rho,
        UD60x18 riskFreeRate
    ) external;
    function addWhitelistedRelayers(address[] calldata relayers) external;
}

function PremiaLabsRef () returns(IPremiaLabsImpliedVariance, address caller) {
    PremiaLabsImpliedVarianceTemp tmp = new PremiaLabsImpliedVarianceTemp();
    tmp.setUp();
    return (IPremiaLabsImpliedVariance(tmp.ref()), address(tmp));
}

contract PremiaLabsImpliedVarianceTemp is Test {
    address public ref;
    function setUp() public {
        bytes memory creation = vm.parseBytes(
            vm.readFile(".bytecode/premia-labs/ImpliedVarianceRef.bytecode")
        );
	address _ref;
	assembly {
	    _ref := create(0,add(creation,0x20), mload(creation))
	}
	ref = _ref;
    }
}

