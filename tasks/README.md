# Tasks

## IMPLEMENTATION

- while (fails(forge build)) {
  - Refactor src/
	- Refactor to Control System architecture
	- Change ExecFrame to more readable domain appropiate name
	- Remove ProtocolSync/
    - Refactor RealizedVariance
	  - Include comparators with InputVariance
	  - Include window on its type  
	- TickMoments is to be removed
		- Move window to some appropiate utils sub-directory
		- Have signal average have the same pattern as RealizedVariance
    - Migrate interfaces from test/ to src/solidity/<DomainHierarchy>/../..				
}


### NEW

- ImpliedVariance {
  - starting-point: "~/Downloads/cfmmt7.pdf"
} -> [\(\sigma_{\texttt{IV}}\)]

[\(\sigma_{\texttt{IV}}\)] ImpliedVariance -> InputVariance { 
	
} -> [\(\sigma_{\texttt{IV}} \, \mapsto \sigma_{K}\)]

{
} -> [\(\texttt{Tx} \, \mapsto \, W\)]


InputVariance -> TargetActuatorBandwidth {
	- [\(m^{\texttt{L} \to c|p} \, \Big (\sigma_K , W_{\texttt{idx}}\Big) = \Big ( \frac{1\, + \, \sigma_K \, \sqrt{\frac{W_{\texttt{idx}}}{2\pi}}}{1\, - \, \sigma_K \, \sqrt{\frac{W_{\texttt{idx}}}{2\pi}}}\Big )^{2} \to \iota (\Delta i, m^{\texttt{L} \to c|p} \, \Big (\sigma_K , W_{\texttt{idx}}\Big))\)](@src/Instrument/Bandwidth.plk::L24)
	- [\(\Big ((\sigma_K , W_{\texttt{idx}}),\, j\, , \, \iota (\Delta i, m^{\texttt{L} \to c|p} \, (\sigma_K , W_{\texttt{idx}}), \cdots \Big) \, \mapsto \, \omega^{\star}_{\iota} \, (j)\)](@src/Instrument/Bandwidth.plk::L40)
	
	- [\( \omega^{\star}_{\iota} \, (j) \, , \, \iota (\Delta i, m^{\texttt{L} \to c|p} \, (\sigma_K , W_{\texttt{idx}}) \mapsto \iota_j^{\star}\)](@src/Instrument/Bandwidth.plk::L43)
} -> [\((\sigma_K, W),  \, \mapsto\, \iota_j^{\star} \)]

InputVariance -> TargetActuatorAnchorSignal {

} -> []

InputVariance -> TargetActuatorDensity {

} -> []


Density ...{

} -> []

RealizedPayoff ... {


} -> []


VarianceClaim -> Premium {

} -> []

Premium -> VarianceClaim {

} -> []


- while(fails(forge test) and ...) {
  - Refactor and clean tests/
	- REQUIREMENTS
		- Does not have the same directory structure as src/
		- Does not have the same directory structure as foundry-scripts
}

- while(fails(someSpanningRecipe(justfile))) {
	- Refactor foundry-scripts/
		- REQUIREMENTS
			- Does not have the same directory structure as src/
			- Does not have the same directory structure as test/
}

- Refactor/migrate justile to custom uncertainty command line provided by idris2
[REF ON HOW TO ](https://github.com/plankevm/plank-monorepo/blob/6dba9e2aeba1a88ba3a99889d02e2c0b9d4e29a9/plankup/plankup)


- Build curl -L install.d2p-finance.uncertainty.org | bash && uncertainty build with Idris2
## ADMIN

- Refactor and clean .spec/
  - Move lean code to the spec/ dependency
  - Include mainly mermaid diagrams and md files with minimal text and pointers to src/ and test/ files

- Optimize project set up
  - cache deps for runners
  - split actual dependencies, vs refs and place refs in the refs/<...>.ref file
  
- Refactor README


- Remove stale:
  - worktrees/branches
  - PR's
  - issues


- Sync d2p/cfmm-vol-markets
  - Create uhi11 branch
  - Identify main deliverable feature

- Brainstorm data problem
- Check Accelerators programs


## INTEGRATIONS:
  - Jev {
			 - deploy a lightweight  worker off-chain that listens to some on-chain endpoint
			 - worker off-chain makes HTTP/RPC requests to jev
			 - pushes ABI-encoded responses back via an on-chain anchor contract.
    }
  - direct RPC
  - x402
  - [Verity](https://veritylang.com/first-contract)
  - Reactive
  - Bend <For AI >
  - ControlSystems.jl/ GAMS ----> (STILL TO BE DETERMINED)
  - Panoptic
  - Numo

## AI
- Create a task list for ai agents
- agent -> task mapping:
  - token usage cap
  - agent methods for doing tasks 

- Design structure inside tasks/ 
  - GROUPS:
	- human , ai
	- spec, code
        ...	

- Apply to AgentMarkets ETH Hackhaton with hybrid/HumanAgent github account
  - REQUIRES email for hybrid/HumanAgent github account

## AGENTS TASKS
- Create a hybrid/HumanAgent github account
- summmarize :: Search for latest TODO.md content on commit history and summarize content
- Find (u88 volatilityNumberRep -> bps ) homomorphism
- ci::Brainstorm runners hosting and workflows
- integrate:: tasks(tatr) -> issues
- specify::Brainstorm live / vm equivalent RPC wrapper with all cheatcodes but for live transactions
