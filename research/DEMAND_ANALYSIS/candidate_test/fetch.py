"""Download inputs into ./data (SEC XBRL frames, SIC codes, Yahoo prices, FF5). No regressions."""
import concurrent.futures as cf, io, json, pathlib, time, zipfile
import pandas as pd, requests, yfinance as yf

D = pathlib.Path(__file__).parent / "data"; D.mkdir(exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0 (compatible; research-script)"
YEARS = range(2015, 2027)
FLOW = ["OperatingIncomeLoss", "Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]
STOCK = ["Assets", "CashAndCashEquivalentsAtCarryingValue", "LongTermDebtNoncurrent", "LongTermDebt"]
FIXED = {
 "G1": "IBEX CNXC TTEC TASK EXLS G CNDT TEP.PA", "G3": "MSFT GOOGL CRM ADBE NOW WDAY INTU HUBS TEAM ZM DUOL FRSH",
 "G5": "UPWK FVRR MAN RHI KFRC KELYA ASGN TBI", "PL": "NEE DUK SO D AEP EXC XEL ED WEC ES"}

def get(url):
    for k in range(4):
        r = S.get(url, timeout=40)
        if r.status_code in (200, 404): return r
        time.sleep(2 * (k + 1))
    r.raise_for_status()

def frames():
    out = []
    jobs = [(t, f"CY{y}{q}") for t in FLOW for y in YEARS for q in ("", "Q1", "Q2", "Q3", "Q4")]
    jobs += [(t, f"CY{y}Q4I") for t in STOCK for y in YEARS]
    for t, per in jobs:
        r = get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{t}/USD/{per}.json"); time.sleep(.13)
        if r.status_code == 200:
            out += [(t, per, x["cik"], x["val"]) for x in r.json()["data"]]
    df = pd.DataFrame(out, columns=["tag", "period", "cik", "val"]); df.to_parquet(D / "frames.parquet"); return df

def sic(ciks):
    def one(c):
        time.sleep(.5)
        r = get(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
        if r.status_code != 200: return c, None, None
        j = r.json(); return c, j.get("sic"), (j.get("tickers") or [None])[0]
    with cf.ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, ciks))
    df = pd.DataFrame(rows, columns=["cik", "sic", "ticker"]); df.to_parquet(D / "sic.parquet"); return df

def prices(tickers, name):
    px = yf.download(sorted(set(tickers)), start="2016-09-01", end="2026-12-31", auto_adjust=True, progress=False, threads=True)["Close"]
    px.to_parquet(D / f"{name}.parquet"); print(name, px.shape, "all-missing:", int(px.isna().all().sum()))

if __name__ == "__main__":
    f = frames(); print("frames", f.shape)
    n = f[(f.tag == "OperatingIncomeLoss") & f.period.str.contains("Q")].groupby("cik").size()
    s = sic(sorted(n[n >= 8].index)); print("sic", s.shape, s.sic.notna().sum())
    z = zipfile.ZipFile(io.BytesIO(get("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_5_Factors_2x3_daily_CSV.zip").content))
    (D / "ff5_daily.csv").write_bytes(z.read(z.namelist()[0]))
    prices(["BOTZ", "AIQ", "SPY"] + " ".join(FIXED.values()).split(), "px_fixed")
    print("done")
