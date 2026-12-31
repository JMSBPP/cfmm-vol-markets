"""Runs DESIGN.md exactly. Needs ./data from fetch.py. Writes results.json and prints tables."""
import json, pathlib, re, sys
import numpy as np, pandas as pd, statsmodels.api as sm
from fetch import D, FIXED, prices

H = pathlib.Path(__file__).parent
LABOR = [(5812, 5812), (7340, 7349), (7360, 7363), (7380, 7389), (8000, 8099), (8200, 8299), (8300, 8399), (8700, 8744)]
PRED = {"G1": -1, "G2": -1, "G3": -1, "G4": -1, "G5": 1, "PL": 0}
NAME = {"G1": "outsourcers", "G2": "constrained labor-heavy", "G3": "flat-rate AI sellers", "G4": "convex tax", "G5": "flexible labor", "PL": "placebo utilities"}

# ---------- firm data ----------
f = pd.read_parquet(D / "frames.parquet"); sic = pd.read_parquet(D / "sic.parquet").set_index("cik")
def wide(tag, flt): 
    x = f[(f.tag == tag) & f.period.str.fullmatch(flt)]
    return x.drop_duplicates(["cik", "period"]).pivot(index="period", columns="cik", values="val")
def flow(tag):
    q, a = wide(tag, r"CY\d{4}Q\d"), wide(tag, r"CY\d{4}")
    q.index = pd.PeriodIndex(q.index.str[2:], freq="Q"); a.index = a.index.str[2:].astype(int)
    q = q.reindex(pd.period_range("2015Q1", "2026Q4", freq="Q")).reindex(columns=q.columns.union(a.columns))
    for y in a.index:                                   # Q4 is usually only reported inside the annual figure
        p = pd.Period(f"{y}Q4", "Q"); s3 = q.loc[[pd.Period(f"{y}Q{k}", "Q") for k in (1, 2, 3)]].sum(min_count=3)
        q.loc[p] = q.loc[p].fillna(a.loc[y].reindex(q.columns) - s3)
    return q, a
oi, oia = flow("OperatingIncomeLoss")
rev = None
for t in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"):
    x = flow(t)[0]; rev = x if rev is None else rev.combine_first(x)
rev = rev.reindex(columns=oi.columns); margin = (oi / rev.where(rev > 1e6)).where(lambda m: m.abs() < 1)
def stock(tag):
    x = wide(tag, r"CY\d{4}Q4I"); x.index = x.index.str[2:6].astype(int); return x
assets, cash = stock("Assets"), stock("CashAndCashEquivalentsAtCarryingValue")
debt = stock("LongTermDebtNoncurrent").combine_first(stock("LongTermDebt"))
tk = {t: c for c, t in sic.ticker.dropna().items()}
fixed = {g: [tk[t] for t in v.split() if t in tk] for g, v in FIXED.items()}
code = pd.to_numeric(sic.sic, errors="coerce")
labor = [c for c in sic.index if any(a <= code[c] <= b for a, b in LABOR) and c not in fixed["G1"] + fixed["G5"]]
members = {"G2": {}, "G4": {}}
for y in range(2016, 2027):
    A = assets.loc[y - 1]; net = ((cash.loc[y - 1] - debt.loc[y - 1].reindex(cash.columns).fillna(0)) / A).reindex(labor).dropna()
    members["G2"][y] = list(net[net <= net.median()].index)
    r = (oia.loc[y - 1] / A).dropna(); members["G4"][y] = list(r[r.abs() <= .02].index)

# ---------- returns ----------
rng = np.random.default_rng(20261231)
u4 = sorted({c for v in members["G4"].values() for c in v if isinstance(sic.ticker.get(c), str)})
s4 = set(rng.choice(u4, min(200, len(u4)), replace=False).tolist())
u2 = {c for v in members["G2"].values() for c in v if isinstance(sic.ticker.get(c), str)}
if not (D / "px_rule.parquet").exists(): prices([sic.ticker[c] for c in u2 | s4], "px_rule")
pf, pr = pd.read_parquet(D / "px_fixed.parquet"), pd.read_parquet(D / "px_rule.parquet")
def mret(p):
    m = p.ffill(limit=5).resample("ME").last(); r = m.pct_change(fill_method=None).where(m.shift() > 1); r.index = r.index.to_period("M"); return r.clip(-.9, 2)
rf_, rr_ = mret(pf), mret(pr)
port = {g: rf_[[t for t in v.split() if t in rf_]].mean(axis=1) for g, v in FIXED.items()}
port["G3"] = port["G3"]["2023-01":]
for g, ok in (("G2", u2), ("G4", s4)):
    port[g] = pd.concat([rr_.loc[rr_.index.year == y, [sic.ticker[c] for c in members[g][y] if c in ok and sic.ticker[c] in rr_]].mean(axis=1) for y in range(2016, 2027)])
raw = (D / "ff5_daily.csv").read_text().splitlines()
ff = pd.DataFrame([l.split(",") for l in raw if re.match(r"^\s*\d{8}\s*,", l)], columns=["d", "MKT", "SMB", "HML", "RMW", "CMA", "RF"])
ff.index = pd.to_datetime(ff.pop("d").str.strip()); ff = ff.astype(float) / 100
fm = (1 + ff).groupby(ff.index.to_period("M")).prod() - 1; last = ff.index.max().to_period("M")

def regressors(etf="BOTZ", residual=False):
    p = pf[["SPY", etf]].dropna(); d = np.log(p).diff().dropna(); a = d[etf]
    if residual: a = sm.OLS(a, sm.add_constant(d.SPY)).fit().resid
    def agg(fr):
        k = d.index.to_period(fr); return pd.DataFrame({"dlnA": d[etf].groupby(k).sum(), "RV_s": 4 * (a**2).groupby(k).sum(), "RV_m": (d.SPY**2).groupby(k).sum()})
    return agg("M").iloc[1:], agg("Q").iloc[1:]
COVID = pd.period_range("2020-02", "2021-06", freq="M")

def fit(y, X, lags):
    z = pd.concat([y.rename("y"), X], axis=1).dropna(); sd = z.RV_s.std()
    m = sm.OLS(z.y, sm.add_constant(z.drop(columns="y"))).fit(cov_type="HAC", cov_kwds={"maxlags": lags}, use_t=True)
    C = sm.add_constant(z.drop(columns=["y", "RV_s"])); aux = sm.OLS(z.RV_s, C).fit(); e, yr = aux.resid.values, sm.OLS(z.y, C).fit().resid.values
    g = np.random.default_rng(7); n, L = len(z), 3 if lags == 3 else 4; k = -(-n // L); hits = 0
    for _ in range(2000):                               # shuffle blocks of the unexplained part of RV, randomly rotated
        idx = np.concatenate([np.arange(b * L, min(n, (b + 1) * L)) for b in g.permutation(k)]); ep = np.roll(e, g.integers(n))[idx]
        hits += abs(ep @ yr) >= abs(e @ yr)
    p_perm = (hits + 1) / 2001
    return dict(p_perm=float(p_perm), p_max=float(max(p_perm, m.pvalues.RV_s)), rv_unexplained=float(1 - aux.rsquared), n=int(len(z)), beta_sd=float(m.params.RV_s * sd), t=float(m.tvalues.RV_s), p=float(m.pvalues.RV_s), mde=float(2.8 * m.bse.RV_s * sd),
                corr_rv=float(z.RV_s.corr(z.RV_m)))
def testA(g, M, drop=False):
    y = (port[g] - fm.RF)[:last]; X = pd.concat([fm[["MKT", "SMB", "HML", "RMW", "CMA"]], M], axis=1)
    if drop: X = X[~X.index.isin(COVID)]
    return fit(y, X, 3)
def testB(g, Q, drop=False):
    diff = {}
    for q in margin.index:
        mem = members[g].get(q.year, []) if g in members else fixed[g]
        r = margin.loc[q].dropna(); i = r.index.isin(mem)
        if i.sum() >= 3 and (~i).sum() > 100: diff[q] = r[i].median() - r[~i].median()
    y = pd.Series(diff).sort_index(); y = y.reindex(pd.period_range(y.index[0], y.index[-1], freq="Q"))
    if g == "G3": y = y["2022Q1":]
    X = pd.DataFrame({"RV_s": Q.RV_s, "RV_m": Q.RV_m, "lnA": Q.dlnA.cumsum()}).diff(4); y = y.diff(4)
    if drop: X = X[~X.index.isin(COVID.asfreq("Q").unique())]
    return fit(y, X, 4)
def holm(ps):
    o = sorted(ps, key=ps.get); out, run = {}, 0
    for i, k in enumerate(o): run = max(run, min(1, ps[k] * (len(o) - i))); out[k] = run
    return out

if __name__ == "__main__":
    specs = {"primary": ({"residual": True}, False), "no_covid": ({"residual": True}, True), "AIQ": ({"etf": "AIQ", "residual": True}, False), "total_rv": ({}, False)}
    res = {}
    for s, (kw, drop) in specs.items():
        M, Q = regressors(**kw); res[s] = {t: {g: fn(g, x, drop) for g in PRED} for t, fn, x in (("A", testA, M), ("B", testB, Q))}
        for t in "AB":
            h = holm({g: res[s][t][g]["p_max"] for g in PRED if g != "PL"})
            for g in h: res[s][t][g]["holm"] = h[g]
    P = res["primary"]; rank = []
    for g, sg in PRED.items():
        if g == "PL": continue
        a, b = P["A"][g], P["B"][g]
        v = "CONTRADICTED" if any(x["t"] * sg < 0 and x["holm"] < .05 for x in (a, b)) else "SUPPORTED" if a["t"] * sg > 0 and a["holm"] < .05 and b["t"] * sg > 0 else "NOT SHOWN"
        rank.append((["SUPPORTED", "NOT SHOWN", "CONTRADICTED"].index(v), -(a["t"] + b["t"]) * sg / 2, g, v))
    res["ranking"] = [dict(group=g, name=NAME[g], verdict=v, score=-s) for _, s, g, v in sorted(rank)]
    res["sizes"] = {g: (len(fixed[g]) if g in fixed else {y: len(v) for y, v in members[g].items()}) for g in PRED}
    res["return_window"] = str(last); (H / "results.json").write_text(json.dumps(res, indent=1))
    for s in specs:
        for t in "AB":
            print(f"\n== {s} / test {t}"); print(pd.DataFrame(res[s][t]).T.round(4).to_string())
    print(); print(pd.DataFrame(res["ranking"]).to_string()); print(res["sizes"], last)
