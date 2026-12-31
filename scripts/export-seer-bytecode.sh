#!/usr/bin/env bash
# Creation bytecode of the contracts that Seer builds on, from the sources in lib/seer.
# They need solc 0.5.10, 0.6.12 and 0.8.6, so they stay out of the root forge compile graph.
# Seer's own contracts (Market, MarketFactory, RealityProxy, GnosisRouter) are read, already compiled, from
# lib/seer/contracts/deployments/gnosis.
# Settings: those that reproduce the code on Gnosis for Wrapped1155Factory and RealityETH_v3_0 (all but metadata).
# ConditionalTokens has the same functions as on Gnosis, but not the same bytes: its settings were not found.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
src="$root/lib/seer/contracts/src/interaction"
out="$root/.bytecode/seer"
[[ -d "$src" ]] || { echo "error: run 'git submodule update --init lib/seer'" >&2; exit 1; }
mkdir -p "$out"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# npm package <name used in the imports> <tarball> <sha256>
package() {
    curl -fsSL "$2" -o "$tmp/$1.tgz"
    echo "$3  $tmp/$1.tgz" | sha256sum -c --quiet -
    mkdir -p "$tmp/npm/$1" && tar xzf "$tmp/$1.tgz" -C "$tmp/npm/$1" --strip-components=1
}
package openzeppelin-solidity-conditional-tokens \
    https://registry.npmjs.org/openzeppelin-solidity/-/openzeppelin-solidity-2.3.0.tgz 230c85042d682e45deb2797e64a47f04e27e9d4e3486b9806df1e38994d1a7a9
package openzeppelin-contracts-1155-to-20 \
    https://registry.npmjs.org/@openzeppelin/contracts/-/contracts-3.4.0.tgz 7b790570f10245eaa9560d43649959182b923c0a9496d4711d285d288f44539b

# export <contract> <folder> <solc> <optimizer> <evm version>
export_contract() {
    local dir="$tmp/$1"
    # relative paths only: solc hashes them into the metadata, and the output must not depend on the temporary folder
    mkdir -p "$dir/src" && cp -r "$src/$2/." "$dir/src/" && cp -r "$tmp/npm" "$dir/npm"
    cat > "$dir/foundry.toml" <<EOF
[profile.default]
src = "src"
out = "out"
libs = []
solc = "$3"
optimizer = $4
optimizer_runs = 200
evm_version = "$5"
remappings = [
    "openzeppelin-solidity-conditional-tokens/=npm/openzeppelin-solidity-conditional-tokens/",
    "openzeppelin-contracts-1155-to-20/=npm/openzeppelin-contracts-1155-to-20/",
]
EOF
    # no newline at the end: vm.parseBytes rejects it
    printf '%s' "$(cd "$dir" && forge inspect --root . "$1" bytecode)" > "$out/$1.bytecode"
    echo "$1: $(wc -c < "$out/$1.bytecode") characters"
}
export_contract ConditionalTokens conditional-tokens 0.5.10 true petersburg
export_contract Wrapped1155Factory 1155-to-20 0.6.12 false istanbul
export_contract RealityETH_v3_0 reality 0.8.6 true berlin
