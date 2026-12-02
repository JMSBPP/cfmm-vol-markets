# Tasks

## IMPLEMENTATION

while (fails(forge build)) {
- Refactor src/
  - Change ExecFrame to more readable domain appropiate name
  - Refactor RealizedVariance
	- Include comparators with InputVariance
}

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


## ADMIN
- Refactor and clean .spec/
  - Move lean code to the spec/ dependency
  - Include mainly mermaid diagrams and md files with minimal text and pointers to files
- Refactor README

- Remove stale:
  - worktrees/branches
  - PR's
  - issues

## INTEGRATIONS:
  - Jev
  - x402
  - Verity
  - ControlSystems.jl/ GAMS ----> (STILL TO BE DETERMINED)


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



## AGENTS TASKS
- summmarize :: Search for latest TODO.md content on commit history and summarize content
- Find (u88 volatilityNumberRep -> bps ) homomorphism
- ci::Brainstorm runners hosting and workflows
- integrate:: tasks(tatr) -> issues
- specify::Brainstorm live / vm equivalent RPC wrapper with all cheatcodes but for live transactions
