"""Download the raw Yahoo Finance files that some models read from their data/ folder.

Yahoo Finance's public endpoints are unofficial: they can change or refuse requests without notice, and prices and statements
are updated daily, so a fresh download will give slightly different numbers from the ones on the website pages.
The raw files are not committed (see .gitignore); each model script calls ensure() at the top and downloads only what is missing.
Run by hand with:  python fetch_yahoo.py distress            (or any model name below; no argument lists them)
Needs: pandas
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent
FS = "https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{s}?type={t}&period1=1400000000&period2={now}"
PX = "https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={p1}&period2={now}&interval=1d{extra}"

def ts(d): return int(pd.Timestamp(d).timestamp())

T_DISTRESS = ("annualTotalAssets,annualCurrentAssets,annualCurrentLiabilities,annualRetainedEarnings,annualEBIT,annualStockholdersEquity,"
              "annualTotalLiabilitiesNetMinorityInterest,annualInterestExpense,annualTotalRevenue,annualOperatingCashFlow,annualTotalDebt")
T_EQ = ("annualAccountsReceivable,annualTotalRevenue,annualCostOfRevenue,annualGrossProfit,annualCurrentAssets,annualNetPPE,"
        "annualDepreciationAndAmortization,annualSellingGeneralAndAdministration,annualTotalAssets,annualNetIncome,annualOperatingCashFlow,"
        "annualCurrentLiabilities,annualLongTermDebt,annualTotalDebt,annualReceivables")
T_WC = ("annualAccountsReceivable,annualInventory,annualAccountsPayable,annualPayables,annualPayablesAndAccruedExpenses,annualGrossProfit,"
        "annualCostOfRevenue,annualOperatingCashFlow,annualCurrentAssets,annualCurrentLiabilities,annualReceivables,annualOtherReceivables")
T_DIV = ("annualCashDividendsPaid,annualNetIncome,annualOperatingCashFlow,annualCapitalExpenditure,annualFreeCashFlow,annualTotalDebt,"
         "annualEBIT,annualInterestExpense,annualCommonStockDividendPaid")
T_SH = "annualOrdinarySharesNumber"
NONFIN31 = "SHP PIK WHL SPP SOL MTN VOD TKG AGL IMP GFI HAR SSW MRP TRU PPH TBS RCL FBR APN BID EXX KIO NTC LHC SAP OMN DRD ARI NPH DCP".split()
WC22 = "SHP PIK WHL SPP MRP TRU PPH CLS DCP TBS RCL AVI LBR OMN SOL FBR APN BID BVT LHC NTC ARL".split()
DIV40 = NONFIN31 + "SBK FSR NED ABG CPI SLM DSY BVT CLS AVI".split()
MOM = ("NPN AGL SBK FSR NED ABG CPI SLM DSY MTN VOD SHP WHL MRP TRU TBS BID BVT CLS AVI SOL IMP GFI HAR SSW EXX KIO NPH ARI APN NTC LHC REM GRT MNP "
       "BTI CFR S32 SAP DRD PIK SPP PPH TKG OMN RCL FBR ANG INL PAN MTM SNT STX40").split()

def jobs(model):
    """(url, relative path, keep_whole_response). Chart files keep only result[0]; fundamentals keep the whole response."""
    now = int(time.time()); out = []
    d = f"{model}/data/"
    fs = lambda cos, t: [(FS.format(s=c + ".JO", t=t, now=now), d + f"yahoo_fs_{c}.JO.json", True) for c in cos]
    chart = lambda sym, p1, name, extra="": (PX.format(s=urllib.parse.quote(sym), p1=ts(p1), now=now, extra=extra), d + name, False)
    if model == "distress": out = fs(NONFIN31, T_DISTRESS)
    elif model == "earnings-quality": out = fs(NONFIN31, T_EQ)
    elif model == "working-capital": out = fs(WC22, T_WC)
    elif model == "dividends":
        out = fs(DIV40, T_DIV)
        out += [(FS.format(s=c + ".JO", t=T_SH, now=now), d + f"yahoo_sh_{c}.JO.json", True) for c in DIV40]
        out += [chart(c + ".JO", "2015-06-01", f"yahoo_px_{c}.JO.json", "&events=div") for c in DIV40]
    elif model == "fx-hedge": out = [chart("ZAR=X", "2015-01-01", "yahoo_ZARX.json"), chart("^IRX", "2015-01-01", "yahoo_IRX.json")]
    elif model == "gold-miners":
        out = [chart(s, "2016-01-01", f"yahoo_{s.replace('^', '').replace('=', '_')}.json") for s in ["GC=F", "ZAR=X", "^J203.JO", "GFI.JO", "HAR.JO", "DRD.JO", "PAN.JO", "SSW.JO"]]
    elif model == "momentum": out = [chart(c + ".JO", "2015-01-01", f"yahoo_px_{c}.JO.json") for c in MOM]
    else: raise SystemExit(f"unknown model {model!r}; choose from: " + ", ".join(MODELS))
    return out

MODELS = ["distress", "dividends", "earnings-quality", "fx-hedge", "gold-miners", "momentum", "working-capital"]

def ensure(model):
    missing = [(u, p, w) for u, p, w in jobs(model) if not (ROOT / p).exists()]
    if missing: print(f"[{model}] downloading {len(missing)} files from Yahoo Finance ...", flush=True)
    failed = []
    for u, p, whole in missing:
        for attempt in range(3):
            try:
                raw = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))
                data = raw if whole else raw["chart"]["result"][0]
                (ROOT / p).parent.mkdir(parents=True, exist_ok=True); (ROOT / p).write_text(json.dumps(data)); break
            except Exception as e:
                if attempt == 2: failed.append((p, str(e)[:60]))
                time.sleep(1 + attempt)
        time.sleep(.15)
    if failed: print(f"[{model}] could not download {len(failed)} files (the script skips what it can):", *[f"\n  {p}: {e}" for p, e in failed])

if __name__ == "__main__":
    if len(sys.argv) < 2: print("models:", ", ".join(MODELS))
    else: ensure(sys.argv[1])
