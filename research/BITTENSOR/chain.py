"""Minimal read-only Substrate storage reader (no third-party chain library)."""
import requests

URL = "https://archive.chain.opentensor.ai"
S = requests.Session()
M = (1 << 64) - 1
P1, P2, P3, P4, P5 = 11400714785074694791, 14029467366897019727, 1609587929392839161, 9650029242287828579, 2870177450012600261

def rotl(x, r): return ((x << r) | (x >> (64 - r))) & M

def xxh64(b: bytes, seed: int) -> int:
    n, i = len(b), 0
    rnd = lambda a, v: rotl((a + v * P2) & M, 31) * P1 & M
    if n >= 32:
        v = [(seed + P1 + P2) & M, (seed + P2) & M, seed & M, (seed - P1) & M]
        while i <= n - 32:
            for k in range(4): v[k] = rnd(v[k], int.from_bytes(b[i:i + 8], "little")); i += 8
        h = (rotl(v[0], 1) + rotl(v[1], 7) + rotl(v[2], 12) + rotl(v[3], 18)) & M
        for a in v: h = ((h ^ rnd(0, a)) * P1 + P4) & M
    else: h = (seed + P5) & M
    h = (h + n) & M
    while i + 8 <= n: h = (rotl(h ^ rnd(0, int.from_bytes(b[i:i + 8], "little")), 27) * P1 + P4) & M; i += 8
    if i + 4 <= n: h = (rotl(h ^ (int.from_bytes(b[i:i + 4], "little") * P1 & M), 23) * P2 + P3) & M; i += 4
    while i < n: h = rotl(h ^ (b[i] * P5 & M), 11) * P1 & M; i += 1
    h = (h ^ (h >> 33)) * P2 & M; h = (h ^ (h >> 29)) * P3 & M
    return h ^ (h >> 32)

def twox128(s: str) -> bytes: return b"".join(xxh64(s.encode(), k).to_bytes(8, "little") for k in (0, 1))
def prefix(pallet, item): return "0x" + (twox128(pallet) + twox128(item)).hex()
def key(pallet, item, netuid): return prefix(pallet, item) + netuid.to_bytes(2, "little").hex()   # NetUid maps use the Identity hasher

def rpc(method, params=(), tries=5):
    import time
    for k in range(tries):
        try:
            r = S.post(URL, json=dict(id=1, jsonrpc="2.0", method=method, params=list(params)), timeout=60).json()
            if "result" in r: return r["result"]
            err = r.get("error")
            if "rate limit" in str(err): break              # let the caller back off
        except (requests.RequestException, ValueError) as e: err = e
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"{method}: {err}")

assert twox128("System").hex() == "26aa394eea5630e07c48ae0c9558cef7"
