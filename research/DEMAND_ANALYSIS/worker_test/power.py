"""Can the monthly US survey detect a link from AI-only variance to the unemployment gap? Simulated outcomes, real price regressors only."""
import numpy as np, pandas as pd, pathlib, statsmodels.api as sm
px = pd.read_parquet(pathlib.Path(__file__).parents[1] / "candidate_test/data/px_fixed.parquet")[["BOTZ", "SPY"]].dropna()
d = np.log(px).diff().dropna(); e = sm.OLS(d.BOTZ, sm.add_constant(d.SPY)).fit().resid; m = d.index.to_period("M")
M = pd.DataFrame({"rv": (e**2).groupby(m).sum(), "rvm": (d.SPY**2).groupby(m).sum(), "rm": d.SPY.groupby(m).sum(), "a": d.BOTZ.groupby(m).sum()}).iloc[1:]
months = pd.period_range("2016-10", "2026-11", freq="M"); rng = np.random.default_rng(1)

def design(h, lag=0):                       # change from t to t+h on regressors summed over the window, optionally shifted earlier
    X = M.rolling(h).sum().shift(lag).reindex(months); X.index.name = None
    end = months; start = end - h
    ok = X.notna().all(axis=1) & np.isin(start, months) & (end != pd.Period("2025-10")) & (start != pd.Period("2025-10"))
    ok &= ~((end >= pd.Period("2020-03")) & (start <= pd.Period("2021-06")))
    X = X[ok]; Z = np.column_stack([X.rv / X.rv.std(), X.rvm, X.rm, X.a, pd.get_dummies(X.index.month).values.astype(float)])
    return Z, np.flatnonzero(ok), h

def noise(sims, se_level, macro):           # survey noise with the 4-8-4 rotation, plus a random-walk gap
    T = len(months); g = rng.standard_normal((sims, T + 20))
    rho = {1: .75, 2: .5, 3: .25, 11: .25 * .5, 12: .5 * .5, 13: .25 * .5}; persist = .45     # share of sample in common x persistence of status
    C = np.array([[1 if i == j else persist * rho.get(abs(i - j), 0) for j in range(T)] for i in range(T)])
    w, V = np.linalg.eigh(C); R = V * np.sqrt(np.clip(w, 0, None))
    return se_level * g[:, :T] @ R.T + macro * rng.standard_normal((sims, T)).cumsum(1)

n, p, deff = 37_000, .042, 1.3              # labor force aged 20-55 in one month; average unemployment; survey design effect
s2 = p * (1 - p) * deff / n * 1e4           # percentage points squared
versions = {"top minus bottom fifth": 10 * s2, "top minus bottom half, scaled": 10.24 * s2, "slope over all workers, scaled": 7.68 * s2}
print("sampling error of one month's gap, pts:", {k: round(v**.5, 2) for k, v in versions.items()})
for macro in (0., .05):
    for name, v in versions.items():
        row = {}
        for h, lag in ((3, 0), (3, 3), (6, 0), (12, 0)):
            Z, idx, _ = design(h, lag); y = noise(3000, v**.5, macro); dy = y[:, idx] - y[:, idx - h]
            b = np.linalg.lstsq(Z, dy.T, rcond=None)[0][0]; row[f"{h}m lag{lag}"] = round(2.8 * b.std(), 3)
        print(f"other gap drift {macro}/month | {name:32s} smallest detectable effect (pts per SD):", row)
