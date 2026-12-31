"""Pool balances from the archive node (every 6 h) and weekly P&L pages from the revenue index. No analysis."""
import concurrent.futures as cf, json, pathlib, re, sys, time
import pandas as pd, requests
from chain import key, prefix, rpc, xxh64

D = pathlib.Path(__file__).parent / "data"; D.mkdir(exist_ok=True)
START, STEP, NETS = 4_920_400, 7_200, range(1, 147)      # dTAO launch block (2025-02-13), daily: the public node limits historical reads
FAST = ["SubnetTAO", "SubnetAlphaIn"]; SLOW = ["SubnetAlphaOut", "SubnetVolume", "SubnetworkN", "NetworkRegisteredAt", "RAORecycledForRegistration"]
le = lambda h: int.from_bytes(bytes.fromhex(h[2:]), "little") if h else None
def swap(item, n): b = n.to_bytes(2, "little"); return prefix("Swap", item) + (xxh64(b, 0).to_bytes(8, "little") + b).hex()
SWAP = ["SwapBalancer", "AlphaSqrtPrice"]      # weights now; square-root price in the V3 period; neither before

def snap(block):
    h = rpc("chain_getBlockHash", [block]); items = FAST + (SLOW if (block - START) % (7 * STEP) == 0 else [])
    ks = {key("SubtensorModule", i, n): (i, n) for i in items for n in NETS} | {swap(i, n): (i, n) for i in SWAP for n in NETS}
    now = prefix("Timestamp", "Now"); got = dict(x for c in rpc("state_queryStorageAt", [list(ks) + [now], h]) for x in c["changes"])
    return [(block, le(got[now]), n, i, float(le(got.get(k)))) for k, (i, n) in ks.items() if got.get(k)]

def chain_all():
    head = int(rpc("chain_getHeader")["number"], 16); out = D / "chain"; out.mkdir(exist_ok=True)
    blocks = [b for b in range(START, head, STEP)][::-1]      # newest first: saved Taostats prices already cover 2025-08 to 2026-05
    parts = [blocks[i:i + 10] for i in range(0, len(blocks), 10)]
    def part(p):
        f = out / f"{p[-1]}.parquet"
        if f.exists() and len(p) == 10: return
        rows = []
        for b in p:
            for wait in (60, 120, 300, 600, 900):          # back off when the node reports its budget is exhausted
                try: rows += snap(b); break
                except RuntimeError as e:
                    if "rate limit" not in str(e): raise
                    print("limited, waiting", wait, flush=True); time.sleep(wait)
            else: sys.exit("still limited; rerun later, finished parts are kept")
            time.sleep(20)
        pd.DataFrame(rows, columns=["block", "ms", "netuid", "item", "value"]).to_parquet(f)
    with cf.ThreadPoolExecutor(1) as ex:
        for k, _ in enumerate(map(part, parts)): print("chain part", k + 1, "/", len(parts), flush=True)

def index_all():
    out = D / "index"; out.mkdir(exist_ok=True)
    for n in NETS:
        f = out / f"{n}.html"
        if f.exists(): continue
        r = requests.get(f"https://bittensorrevenueindex.com/subnet/{n}", headers={"User-Agent": "Mozilla/5.0 (compatible; research-script)"}, timeout=40)
        if r.status_code == 200: f.write_bytes(r.content)
        print("index", n, r.status_code, flush=True); time.sleep(1)

if __name__ == "__main__": {"chain": chain_all, "index": index_all}[sys.argv[1]]()
