## When github tracking is requested 

1. Create a tracking issue titled for the work (e.g. `type/Foo`). Empty body is fine.
2. Create a branch and worktree of that name from **fetched** `origin/develop`

`git fetch origin develop && git worktree add -b <name> .worktrees/<name-with-slashes-as-hyphens> origin/develop`.
3. Open a PR into `develop` whose body cites the issue number (`#N`).

4. Do the implementation in that worktree until the PR merges. The main checkout stays on
`develop` for everything else.


`d2p-finance/*` are the canonical/upstream repos; `JMSBPP/*` are the develop forks. **All
changes land on the `JMSBPP` fork and reach `d2p-finance` ONLY via pull request
(fork → upstream).** Never push directly to a `d2p-finance` canonical repo.

## Docs

- Foundry — https://book.getfoundry.sh
- Plank / protocol spec — the `spec/` submodule (`d2p-finance/cfmm-vol-markets-spec`)

## When using Bend

- Run `bend guide` to learn it
- Use `LAWS.bend` to keep important rules
- Run `bend PROOF.bend` before committing
- Parallelize the code whenever possible
