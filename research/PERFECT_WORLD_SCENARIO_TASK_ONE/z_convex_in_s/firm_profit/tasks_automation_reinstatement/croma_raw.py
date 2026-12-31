"""B's RAW-only Croma transport (subagent-B) — coordinator-approved fallback.

A owns the Croma fetcher (`z_convex_in_s/runner/croma.py`, committed/stable)
and the series discovery.  B does NOT build a parallel fetcher and NEVER
touches the network or credentials: this module imports A's `croma` module
READ-ONLY and replaces its `_post` transport with one that serves responses
exclusively from A's stable RAW snapshots in
`infra/data/raw/zconvex/croma_*.json` (each file = {request:{path,body},
status, response}), keyed by exact (path, body) match.

  * missing snapshot  -> CromaError, fail loud (no silent substitution)
  * non-200 snapshot  -> CromaError with the recorded response (so A's
    parsers see the same errors they saw live, e.g. the GEIH coverage 400)
  * GEIH availability -> read A's CACHE/_geih_availability.json READ-ONLY;
    if absent, parse the "Available: X to Y" message from the RAW 2016-10
    probe snapshot (status 400).  B never writes into A's cache dirs.

Provenance: `consumed()` lists every snapshot served (file + status), which
calibrate.py records in calibration.json["croma_wiring"].

When A publishes `infra/data/croma/manifest.json` (coordinator will relay the
SHA), B switches to the committed manifest and re-verifies; until then this
RAW-snapshot wiring is the approved source (coordinator correction
2026-12-10: the earlier manifest path was a relay typo, not A's fault).
"""
from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def experiment_root() -> str:
    root = HERE
    for _ in range(8):
        if os.path.isdir(os.path.join(root, "infra", "data", "raw", "zconvex")):
            return root
        root = os.path.dirname(root)
    raise RuntimeError(
        "croma_raw: cannot locate infra/data/raw/zconvex above " + HERE)


ROOT = experiment_root()
RAW_DIR = os.path.join(ROOT, "infra", "data", "raw", "zconvex")
RUNNER_DIR = os.path.join(ROOT, "z_convex_in_s", "runner")
AVAIL_CACHE = os.path.join(ROOT, "infra", "data", "cache", "zconvex",
                           "croma", "_geih_availability.json")

_CONSUMED: list[dict] = []


def consumed() -> list[dict]:
    return list(_CONSUMED)


def _raw_index() -> dict:
    idx = {}
    for fn in sorted(os.listdir(RAW_DIR)):
        if not (fn.startswith("croma_") and fn.endswith(".json")):
            continue
        with open(os.path.join(RAW_DIR, fn)) as f:
            d = json.load(f)
        req = d.get("request") or {}
        key = (req.get("path"), json.dumps(req.get("body"), sort_keys=True))
        idx[key] = (fn, d)
    return idx


def install():
    """Import A's croma module and patch it to RAW-only, read-only operation.

    Returns the patched module.  A's parsing/construction logic
    (fetch_unemployment / fetch_ipc / fetch_gdp_deflator / fetch_geih_wage)
    is reused EXACTLY — B only swaps the transport.
    """
    if RUNNER_DIR not in sys.path:
        sys.path.insert(0, RUNNER_DIR)
    import croma  # A's committed fetcher (stable; not in A's live-edit set)

    idx = _raw_index()
    if not idx:
        raise RuntimeError(f"croma_raw: no RAW snapshots in {RAW_DIR} — "
                           "fail loud; A owns Croma access, B never fetches")

    def _raw_post(path, body, snap):
        key = (path, json.dumps(body, sort_keys=True))
        hit = idx.get(key)
        if hit is None:
            raise croma.CromaError(
                "B RAW-only transport: no snapshot for "
                f"{path} body={json.dumps(body, sort_keys=True)[:200]} in "
                f"{RAW_DIR} (fail loud; no network, no parallel fetcher — "
                "A owns Croma access; relay the gap to the coordinator)")
        fn, d = hit
        _CONSUMED.append(dict(file=fn, path=path, status=d.get("status")))
        if d.get("status") != 200:
            raise croma.CromaError(
                f"{path} HTTP {d['status']}: {json.dumps(d['response'])[:300]}")
        return d["response"]

    def _avail_readonly(measure):
        # A's discovery, read-only: cache first, else parse the RAW 400 probe.
        if os.path.exists(AVAIL_CACHE):
            with open(AVAIL_CACHE) as f:
                d = json.load(f)
            return d["start"], d["end"]
        p0, p1 = croma._quarters()[0]
        key = ("/co/dane-microdata/query/v1",
               json.dumps({"survey": "geih", "period": p0, "period_to": p1,
                           "measure": measure, "measure_variable": "INGLABO"},
                          sort_keys=True))
        hit = idx.get(key)
        if hit is None:
            raise RuntimeError(
                "croma_raw: GEIH availability unknown — no "
                f"{AVAIL_CACHE} and no RAW probe snapshot for {p0}..{p1}. "
                "Fail loud; ask A to publish the coverage span.")
        m = re.search(r"Available: (\d{4}-\d{2}) to (\d{4}-\d{2})",
                      json.dumps(hit[1]["response"]))
        if not m:
            raise RuntimeError(
                f"croma_raw: cannot parse GEIH coverage from {hit[0]}")
        return m.group(1), m.group(2)

    croma._post = _raw_post
    croma._geih_availability = _avail_readonly
    return croma
