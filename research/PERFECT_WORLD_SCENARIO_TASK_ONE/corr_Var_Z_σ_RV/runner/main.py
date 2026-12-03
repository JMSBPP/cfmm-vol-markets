"""
main.py — Parallel runner for PERFECT_WORLD_SCENARIO TASK ONE

Runs all (Z, j, a, env_type) combinations in parallel.
Outputs one JSON file per combination to runner/output/.

Parallel iterations (from DESCRIPTION.md):
  Z=Profit,            j=ILOWages,        a=BOTZ
  Z=Profit,            j=ILOWages,        a=AIInvestmentShare
  Z=WorkerLifetime,    j=ILOUnemployment, a=BOTZ
  Z=WorkerLifetime,    j=ILOUnemployment, a=AIInvestmentShare

Each combination runs all 7 Hendry model types.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, Any

import numpy as np

from simulate import simulate_heston
from fetch_data import (
    fetch_botz,
    fetch_ilo_unemployment,
    fetch_ilo_wages,
    fetch_ai_investment_share,
)
from models import fit_model

OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

W = 120       # LAWS.window_is_120
M = 1000      # paths per simulation
DT = 1 / 12  # LAWS.delta_t_num_is_1 / delta_t_den_is_12

ENV_TYPES = [
    "Static", "DifferencedData", "LeadingIndicator",
    "CommonFactor", "FDL", "HECK", "GECK",
]

# Sensitivity sweep — dynamics params (Q4-B from DESCRIPTION.md)
SWEEP = [
    {"sigma_local_mu": 1.0, "sigma_local_bar": 0.02, "sigma_sigma_local": 0.1},
    {"sigma_local_mu": 2.0, "sigma_local_bar": 0.04, "sigma_sigma_local": 0.3},
    {"sigma_local_mu": 4.0, "sigma_local_bar": 0.08, "sigma_sigma_local": 0.6},
]

ITERATIONS = [
    {"Z": "Profit",          "j": "ILOWages",        "a": "BOTZ"},
    {"Z": "Profit",          "j": "ILOWages",        "a": "AIInvestmentShare"},
    {"Z": "WorkerLifetime",  "j": "ILOUnemployment", "a": "BOTZ"},
    {"Z": "WorkerLifetime",  "j": "ILOUnemployment", "a": "AIInvestmentShare"},
]


def _fetch(j_source: str, a_source: str):
    """Fetch j and a series, return as np arrays of length W."""
    if j_source == "ILOWages":
        j_series = fetch_ilo_wages()
    else:
        j_series = fetch_ilo_unemployment()

    if a_source == "BOTZ":
        a_series = fetch_botz()
    else:
        a_series = fetch_ai_investment_share()

    j_arr = np.array(j_series.values[:W], dtype=np.float64)
    a_arr = np.array(a_series.values[:W], dtype=np.float64)

    # s_ja = ratio of j to a (substitution rate proxy)
    # guard against zero a
    a_arr = np.where(np.abs(a_arr) < 1e-10, 1e-10, a_arr)
    s_ja = j_arr / a_arr
    return j_arr, a_arr, s_ja


def run_combination(
    iteration: Dict[str, str],
    sweep_params: Dict[str, float],
    env_type: str,
    source: str,  # "Synthetic" | "Empirical"
    seed: int = 42,
) -> Dict[str, Any]:
    """Run one (Z, j, a, env_type, sweep, source) combination."""
    Z_type = iteration["Z"]
    j_source = iteration["j"]
    a_source = iteration["a"]

    # --- Data ---
    if source == "Empirical":
        j_arr, a_arr, s_ja = _fetch(j_source, a_source)
        Z0 = float(j_arr[0])
        mu = float(np.mean(np.diff(np.log(np.abs(j_arr) + 1e-10))))
    else:  # Synthetic
        s_ja = None   # will come from simulation
        Z0 = 1.0
        mu = 0.0

    # --- Simulation (OutputA) ---
    sim = simulate_heston(
        Z0=Z0,
        sigma0=sweep_params["sigma_local_bar"],
        mu=mu,
        sigma_local_mu=sweep_params["sigma_local_mu"],
        sigma_local_bar=sweep_params["sigma_local_bar"],
        sigma_sigma_local=sweep_params["sigma_sigma_local"],
        W=W,
        M=M,
        dt=DT,
        seed=seed,
    )

    # Use mean simulated path as Z proxy for model fitting
    Z_proxy = np.mean(np.array(sim["paths"]), axis=0)
    s_proxy = np.array(sim["sigma_rv"]) if s_ja is None else s_ja

    # --- Model fit ---
    fit = fit_model(env_type, Z_proxy, s_proxy)

    # --- Output JSON ---
    result = {
        "env": {
            "Z": Z_type,
            "j": j_source,
            "a": a_source,
            "type": env_type,
            "source": source,
            "sweep": sweep_params,
        },
        "output": {
            "tag": "A",
            "paths": sim["paths"],        # M x W — LAWS.paths_shape
            "var_Z": sim["var_Z"],        # W     — LAWS.var_z_length
            "sigma_rv": sim["sigma_rv"],  # W     — LAWS.sigma_rv_length
        },
        "fit": {
            "R2": fit["R2"],    # LAWS.r2_nonneg, r2_lte_one
            "AIC": fit["AIC"],
            "BIC": fit["BIC"],
            "extras": fit.get("extras", {}),
        },
    }

    fname = (
        f"{Z_type}__{j_source}__{a_source}__{env_type}"
        f"__{source}__kappa{sweep_params['sigma_local_mu']}.json"
    )
    out_path = OUTPUT_DIR / fname
    with open(out_path, "w") as f:
        json.dump(result, f, indent=2)

    return {"file": str(out_path), "R2": fit["R2"]}


def main():
    tasks = []
    for iteration in ITERATIONS:
        for sweep in SWEEP:
            for env_type in ENV_TYPES:
                for source in ["Synthetic", "Empirical"]:
                    tasks.append((iteration, sweep, env_type, source))

    total = len(tasks)
    print(f"Running {total} combinations in parallel...")

    results = []
    with ProcessPoolExecutor() as executor:
        futures = {
            executor.submit(run_combination, it, sw, et, src, seed=42 + i): i
            for i, (it, sw, et, src) in enumerate(tasks)
        }
        for future in as_completed(futures):
            idx = futures[future]
            try:
                r = future.result()
                results.append(r)
                print(f"[{len(results)}/{total}] {r['file']} R2={r['R2']:.4f}")
            except Exception as e:
                print(f"[ERROR] task {idx}: {e}")

    print(f"\nDone. {len(results)}/{total} combinations written to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
