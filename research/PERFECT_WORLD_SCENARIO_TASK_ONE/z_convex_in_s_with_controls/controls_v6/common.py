"""
controls_v6/common.py — shared machinery for the controls_v6 variants (PROVISIONAL).

Loads the v1 / v3 / v4 / v5 helpers by explicit file path (importlib, never via
sys.path: a sys.path import caused the jensen_gap_v4 circular-import bug).

Everything here is the controls_v5 baseline, generalised:
  * 8 VALID firm cells (4 SECOP/iaii cells EXCLUDED Q19a; worker cells and the
    AR2022 cells (#205) not included). Real path = ONE aggregate Colombian path.
  * path-anchored kinks (firm c = p95 of the path, real and every sim path).
  * windows of L increments (L+1 levels), arbitrary step; JG_w, RV_w, VS_w.
  * batched Frisch–Waugh partial slope (v5.partial) + block bootstrap 5/95.
  * sim side re-simulated with each run's own kernel call (seed 42+run_id),
    gate rel. err < 1e-9 against stored s_paths.npz, else STOP.
"""
import glob, json, importlib.util
from pathlib import Path
import numpy as np, pandas as pd

V6 = Path(__file__).resolve().parent
WC = V6.parent


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


v1 = _load("v6_v1", WC / "no_controls" / "run.py")
v3 = _load("v6_v3", WC / "redesign_v3" / "run.py")
v4 = _load("v6_v4", WC / "jensen_gap_v4" / "run.py")
v5 = _load("v6_v5", WC / "controls_v5" / "run.py")
import committed_data as cdata  # noqa: E402  (runner dir put on sys.path by v1)

ZC, L12 = v1.ZC, v1.L
TAGS = ["PROVISIONAL", "real path = one aggregate Colombian path",
        "firm cells only (8 VALID); SECOP/iaii 4 EXCLUDED (Q19a); worker + AR2022 (#205) not included"]


# --------------------------------------------------------------------- cells
def load_cells():
    """-> (ok list of dict, excluded list of dict)."""
    ok, exc = [], []
    for p in sorted(glob.glob(str(ZC / "firm_profit" / "*" / "j*" / "config.json"))):
        if "tasks_automation" in p:
            continue
        d = Path(p).parent; cfg = json.loads(Path(p).read_text())
        cell = f"{cfg['u']}/{d.name}"
        if (d / "REASON.json").exists():
            exc.append({"cell": cell, "status": "EXCLUDED", "reason": "sim INVALID (Q19a SECOP iaii)"}); continue
        j, a, common = v5.real_ja(cfg); T = len(common)
        s = v5.s_of(cfg, j, a)
        assert np.allclose(s, v1.real_s(cfg)[0]), "real s mismatch vs v1"
        _, kink = v3.z_path_anchored(cfg["z"], s)
        sim = v5.resim(cfg)
        Sst = np.load(d / "s_paths.npz")["s"]
        Ss = v5.s_of(cfg, sim["j"], sim["a"])
        err = float(np.max(np.abs(Ss - Sst) / np.abs(Sst).clip(1e-300)))
        if not err < 1e-9:
            raise SystemExit(f"STOP: re-simulated s != stored s_paths for {cell} (rel err {err:.2e})")
        keep = np.all(Ss[:, :T] > 0, axis=1)
        Ss = Ss[keep, :T]
        Sj = sim["j"][keep, :T] / sim["j"][keep, :1]; Sa = sim["a"][keep, :T] / sim["a"][keep, :1]
        _, kS = v3.z_path_anchored(cfg["z"], Ss)
        ok.append(dict(cell=cell, cfg=cfg, dir=d, T=T, periods=common, j=j, a=a, s=s, kink=kink,
                       Ss=Ss, Sj=Sj, Sa=Sa, kS=kS, resim_rel_err=err, n_sim=int(keep.sum())))
    return ok, exc


# ------------------------------------------------------------------- windows
def starts_for(T, L, step=1):
    return np.arange(0, T - L, step)


def win(z, s, kink, L, starts):
    """s (...,T) -> JG, RV, VS each (..., len(starts)); window = levels st..st+L."""
    idx = starts[:, None] + np.arange(L + 1)[None, :]
    Sw = s[..., idx]
    Zw = v4.z_fixed(z, Sw, np.asarray(kink)[..., None])
    zm = v4.z_fixed(z, Sw.mean(-1), kink)
    jg = Zw.mean(-1) - zm
    dl2 = np.diff(np.log(s), axis=-1) ** 2
    cs = np.concatenate([np.zeros(dl2.shape[:-1] + (1,)), np.cumsum(dl2, -1)], -1)
    rv = cs[..., starts + L] - cs[..., starts]
    return jg, rv, Sw.var(-1)


def winmean(m, starts, L=L12):
    """monthly series (...,T) -> window mean over levels st..st+L."""
    idx = starts[:, None] + np.arange(L + 1)[None, :]
    return m[..., idx].mean(-1)


def self_check(c):
    """generic win() must reproduce jensen_gap_v4.win_stats at L=12 step 1."""
    st = starts_for(c["T"], L12)
    a = win(c["cfg"]["z"], c["s"], c["kink"], L12, st)
    b = v4.win_stats(c["cfg"]["z"], c["s"], c["kink"])
    for x, y in zip(a, b):
        assert np.allclose(x, y, rtol=1e-12, atol=1e-15), "win() != v4.win_stats"


# ------------------------------------------------------------------ AR tools
def _bsolve(X, y):
    XtX = np.einsum("...nk,...nl->...kl", X, X) + 1e-12 * np.eye(X.shape[-1])
    return np.linalg.solve(XtX, np.einsum("...nk,...n->...k", X, y)[..., None])[..., 0]


def ar_bic_resid(y, pmax=3):
    """batched AR(p), p in 0..pmax by BIC on the common sample t>=pmax.
    y (...,n) -> resid (...,n-pmax), p (...)."""
    n = y.shape[-1]; Y = y[..., pmax:]; m = n - pmax
    res, bic = [], []
    for p in range(pmax + 1):
        cols = [np.ones_like(Y)] + [y[..., pmax - k:n - k] for k in range(1, p + 1)]
        X = np.stack(cols, -1)
        e = Y - np.einsum("...nk,...k->...n", X, _bsolve(X, Y))
        s2 = np.maximum((e ** 2).mean(-1), 1e-300)
        res.append(e); bic.append(m * np.log(s2) + (p + 1) * np.log(m))
    bic = np.stack(bic, 0); res = np.stack(res, 0)
    pb = np.argmin(bic, 0)
    out = np.take_along_axis(res, pb[None, ..., None], 0)[0]
    return out, pb


def ar_forecast_resid_expanding(d, t0=24, pmax=3):
    """one-step forecast residuals of d (...,n), expanding window, NO look-ahead.
    At each t>=t0 fit AR(p<=pmax, BIC) on d[0:t] only, forecast d[t].
    -> e (...,n) with nan for t<t0, p_used (...,n)."""
    n = d.shape[-1]
    e = np.full(d.shape, np.nan); pu = np.full(d.shape, -1)
    for t in range(t0, n):
        h = d[..., :t]; Y = h[..., pmax:]; m = t - pmax
        best_b, best_f = None, None
        for p in range(pmax + 1):
            cols = [np.ones_like(Y)] + [h[..., pmax - k:t - k] for k in range(1, p + 1)]
            X = np.stack(cols, -1)
            b = _bsolve(X, Y)
            r = Y - np.einsum("...nk,...k->...n", X, b)
            bic = m * np.log(np.maximum((r ** 2).mean(-1), 1e-300)) + (p + 1) * np.log(m)
            xf = np.stack([np.ones(d.shape[:-1])] + [d[..., t - k] for k in range(1, p + 1)], -1)
            f = np.einsum("...k,...k->...", xf, b)
            if best_b is None:
                best_b, best_f, best_p = bic, f, np.zeros(d.shape[:-1], int)
            else:
                better = bic < best_b
                best_b = np.where(better, bic, best_b); best_f = np.where(better, f, best_f)
                best_p = np.where(better, p, best_p)
        e[..., t] = d[..., t] - best_f; pu[..., t] = best_p
    return e, pu


# ------------------------------------------------------------- inference
def boot_idx(rng, n, block, B=2000):
    if block <= 1:
        return rng.integers(0, n, (B, n))
    nb = int(np.ceil(n / block)); st = rng.integers(0, n - block + 1, (B, nb))
    return (st[:, :, None] + np.arange(block)).reshape(B, -1)[:, :n]


def q5_95(a):
    a = np.asarray(a); a = a[np.isfinite(a)]
    return [float(v) for v in np.quantile(a, [.05, .95])] if a.size else [None, None]


def verdict(bq):
    return ("SUPPORT" if bq[0] is not None and bq[0] > 0 else
            "CONTRADICT" if bq[1] is not None and bq[1] < 0 else "NULL")


def bcast(C, lead):
    """real (n,k) control -> broadcast to sim leading shape."""
    return None if C is None else np.broadcast_to(C, lead + C.shape)


def estimate(rng, y, x, C, yS, xS, CS, block=L12, B=2000, extra_cols=None):
    """FWL partial slope of y on x given [1, C], real + block bootstrap + sim band.
    C (n,k) or None; CS (nsim,n,k) or None. extra_cols: optional names of C columns
    whose full-OLS coefficients are also reported (e.g. interactions)."""
    n = len(y); k = 0 if C is None else C.shape[-1]
    b, hp, dr2 = (float(v) for v in v5.partial(y, x, C))
    ix = boot_idx(rng, n, block, B)
    bb, hb, _ = v5.partial(y[ix], x[ix], None if C is None else C[ix])
    bq, hq = q5_95(bb), q5_95(hb)
    bS, hS, dS = v5.partial(yS, xS, CS)
    f = np.isfinite(hS)
    lo, hi = (np.quantile(hS[f], [.025, .975]) if f.any() else (np.nan, np.nan))
    out = {"n": n, "k_controls": k, "df_resid": n - k - 2, "n_nonoverlap_equiv": round(n / block, 1) if block > 1 else n,
           "beta_p": b, "beta_p_boot_5_95": bq, "test_H1": verdict(bq),
           "HE_p": hp, "HE_p_boot_5_95": hq, "dR2": dr2,
           "sim_beta_pos_share": float(np.nanmean(bS > 0)), "sim_beta_med": float(np.nanmedian(bS)),
           "sim_HE_p_med": float(np.nanmedian(hS)), "sim_HE_p_95": [float(lo), float(hi)],
           "verdict_sim": "AGREE" if lo <= hp <= hi else "DISAGREE"}
    if extra_cols:
        X = np.column_stack([np.ones(n), x, C])
        coef = np.linalg.lstsq(X, y, rcond=None)[0]
        XB = np.concatenate([np.ones((B, n, 1)), x[ix][..., None], C[ix]], -1)
        cb = _bsolve(XB, y[ix])
        for nm, ci in extra_cols.items():
            out[f"coef_{nm}"] = float(coef[2 + ci])
            out[f"coef_{nm}_boot_5_95"] = q5_95(cb[:, 2 + ci])
    return out


def hac_slope(y, x, lags, kernel="bartlett"):
    """OLS y ~ 1 + x, HAC SE of the slope (Bartlett = Newey–West, 'rect' = Hansen–Hodrick)."""
    X = np.column_stack([np.ones_like(x), x]); n = len(y)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
    u = X * e[:, None]; S = u.T @ u
    for k in range(1, min(lags, n - 1) + 1):
        w = 1 - k / (lags + 1) if kernel == "bartlett" else 1.0
        G = u[k:].T @ u[:-k]; S += w * (G + G.T)
    Q = np.linalg.inv(X.T @ X); V = Q @ S @ Q
    v = V[1, 1]
    se = float(np.sqrt(v)) if v > 0 else float("nan")
    return float(b[1]), se, (float(b[1] / se) if se == se and se > 0 else float("nan")), bool(v > 0)


# ----------------------------------------------------------------- tables
def ok_cells_summary(rows, key):
    ok = [r for r in rows if r.get("status") == "OK" and key in r["specs"]]
    out = {t: sum(r["specs"][key]["test_H1"] == t for r in ok) for t in ("SUPPORT", "NULL", "CONTRADICT")}
    out["sim_AGREE"] = sum(r["specs"][key]["verdict_sim"] == "AGREE" for r in ok)
    out["n_cells"] = len(ok)
    return out


def spec_table(rows, key, extra=()):
    hdr = ("| cell | n (df) | beta_p [5,95] | H1 | HE_p [5,95] | dR2 | sim HE_p med [95] | sim P(beta>0) | vs sim |"
           + "".join(f" {e} |" for e in extra))
    out = [hdr, "|" + "---|" * (9 + len(extra))]
    for r in rows:
        if r.get("status") != "OK":
            out.append(f"| {r['cell']} | — | — | EXCL | — | — | — | — | — |" + " — |" * len(extra)); continue
        x = r["specs"].get(key)
        if x is None:
            out.append(f"| {r['cell']} | — | — | n/a | — | — | — | — | — |" + " — |" * len(extra)); continue
        bq, hq = x["beta_p_boot_5_95"], x["HE_p_boot_5_95"]
        f = lambda v, fmt: ("nan" if v is None or v != v else format(v, fmt))
        line = (f"| {r['cell']} | {x['n']} ({x['df_resid']}) | {f(x['beta_p'], '+.3g')} [{f(bq[0], '+.2g')},{f(bq[1], '+.2g')}] | "
                f"{x['test_H1']} | {f(x['HE_p'], '.2f')} [{f(hq[0], '.2f')},{f(hq[1], '.2f')}] | {f(x['dR2'], '.2f')} | "
                f"{f(x['sim_HE_p_med'], '.2f')} [{f(x['sim_HE_p_95'][0], '.2f')},{f(x['sim_HE_p_95'][1], '.2f')}] | "
                f"{f(x['sim_beta_pos_share'], '.2f')} | {x['verdict_sim']} |")
        for e in extra:
            v = x.get(e)
            line += (f" {v:+.3g} |" if isinstance(v, float) else f" {v} |")
        out.append(line)
    return "\n".join(out)


def write(here, payload, txt):
    payload = {"tags": TAGS} | payload
    (here / "results.json").write_text(json.dumps(payload, indent=1, default=float))
    (here / "table.md").write_text(txt); print(txt)
