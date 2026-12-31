"""Records latest pool state for all subnets once a minute, for a fixed number of hours. No analysis."""
import pathlib, sys, time
import pandas as pd
import chain, fetch

chain.URL = "https://entrypoint-finney.opentensor.ai"
OUT = pathlib.Path(__file__).parent / "data" / "live"
NOW = chain.prefix("Timestamp", "Now")
KEYS = {chain.key("SubtensorModule", i, n): (i, n) for i in fetch.FAST for n in fetch.NETS} | {fetch.swap("SwapBalancer", n): ("SwapBalancer", n) for n in fetch.NETS}

def main(hours):
    OUT.mkdir(parents=True, exist_ok=True); end, rows, k = time.time() + hours * 3600, [], 0
    while time.time() < end:
        t = time.time()
        try:
            got = dict(chain.rpc("state_queryStorageAt", [list(KEYS) + [NOW]], tries=2)[0]["changes"])
            rows += [(fetch.le(got[NOW]), n, i, float(fetch.le(got[q]))) for q, (i, n) in KEYS.items() if got.get(q)]
        except Exception as e: print("missed", time.strftime("%H:%M"), str(e)[:80], flush=True)
        k += 1
        if k % 30 == 0 or time.time() >= end - 60:
            if rows: pd.DataFrame(rows, columns=["ms", "netuid", "item", "value"]).to_parquet(OUT / f"{int(t)}.parquet")
            rows = []; print("saved", time.strftime("%H:%M"), flush=True)
        time.sleep(max(0, 60 - (time.time() - t)))
    if rows: pd.DataFrame(rows, columns=["ms", "netuid", "item", "value"]).to_parquet(OUT / f"{int(time.time())}.parquet")

if __name__ == "__main__": main(float(sys.argv[1]))
