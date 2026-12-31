# Tasks

## IMPLEMENTATION

- while (fails(forge build)) {
  - Refactor src/
	- Refactor to Control System architecture
	- Change ExecFrame to more readable domain appropiate name (DONE)
	- Remove ProtocolSync/
    - Refactor RealizedVariance
	  - Include comparators with InputVariance
	  - Include window on its type  
	- TickMoments is to be removed 
		- Move window to some appropiate utils sub-directory
		- Have signal average have the same pattern as RealizedVariance
    - Migrate interfaces from test/ to src/solidity/<DomainHierarchy>/../.. (DONE)				
}


- while(fails(forge test) and ...) {
  - Refactor and clean tests/ (PARTIAL)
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

### NEW

- Implement FLoatLib and FLoatStrings on plank. This is inside src/utils/numerics/Float.plk both of them
- Pending aristotle queries
- Continue simplest case research


- ImpliedVariance {
  - starting-point: "~/Downloads/cfmmt7.pdf"
} -> [\(\sigma_{\texttt{IV}}\)]

[\(\sigma_{\texttt{IV}}\)][ImpliedVarianceTOInputVariance] ImpliedVariance -> InputVariance { 
	- Given \(\sigma_{\texttt{IV}}\)We now it is passed to be part of a fixed leg
	- Then, we need the user to have a way to select \(\psi \, ()\)
	- The first \(\psi\, ()\) is going to be induced by \(\pi^{\texttt{ATM-straddle}}\)
    - Create \(\mathcal{E}^{\texttt{ATM-straddle}}\) 
	- Measure \(\pi^{\texttt{ATM-straddle}}\)
	- Estimate relation of \(\sigma_{\texttt{RV}}\) with \(\pi^{\texttt{ATM-straddle}}\)
} -> [\(\sigma_{\texttt{IV}} \, \mapsto \sigma_{K}\)]

{
} -> [\(\texttt{Tx} \, \mapsto \, W\)]



// TODO: This is to be evaluated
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



- Refactor/migrate justile to custom uncertainty command line provided by idris2
[REF ON HOW TO ](https://github.com/plankevm/plank-monorepo/blob/6dba9e2aeba1a88ba3a99889d02e2c0b9d4e29a9/plankup/plankup)


- Build curl -L install.d2p-finance.uncertainty.org | bash && uncertainty build with Idris2
## ADMIN

- Refactor and clean .spec/
  - Move lean code to the spec/ dependency
  [DO NOT DO AUTONOMOSLY]Include mainly mermaid diagrams and md files with minimal text and pointers to src/ and test/ files

- Optimize project set up
  - cache deps for runners
  - split actual dependencies, vs refs and place refs in the refs/<...>.ref file
  
- Refactor README (PARTIAL)


- Check Accelerators programs


## [PLANNED_INTEGRATIONS][INTEGRATIONS][PLAN](tasks/20261202-220844/TASK.md)
## [agent -> task mapping][ai][human](tasks/20261202-220701/TASK.md)
## [Brainstorm_Data_problem][data][human][ai][plan][spec](./tasks/20261202-224747/TASK.md)
## [z_convex_in_s_FINAL_pool][ai][spec][impl][plan][PAUSED](tasks/20261210-154029/TASK.md) — #205 / PR #202, resume handoff


## AGENTS TASKS

- summmarize :: Search for latest TODO.md content on commit history and summarize content
- Find (u88 volatilityNumberRep -> bps ) homomorphism
- ci::Brainstorm runners hosting and workflows
- integrate:: tasks(tatr) -> issues
- specify::Brainstorm live / vm equivalent RPC wrapper with all cheatcodes but for live transactions

