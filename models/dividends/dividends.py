"""Dividend sustainability screen of 40 JSE dividend payers: which high yields look safe and which look like traps?

Data: Yahoo Finance dividend events (cents per share), annual statements and shares in issue (saved to data/, not committed).
For each financial year-end t:  DPS = dividends with ex-date in the 12 months to the year-end;  EPS = net profit / shares;
FCF per share = free cash flow / shares;  payout = DPS / EPS;  FCF cover = FCF per share / DPS.
Banks and insurers are scored on payout only (free cash flow is not meaningful for them).
Flag: NONE = no dividend in that year;  RED = payout above 100% or FCF cover below 1;  AMBER = payout 75-100% or FCF cover 1.0-1.25;  GREEN otherwise.
A "cut" is a fall of more than 20% in the next year's DPS. Run:  python dividends.py     Needs: numpy pandas matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
import sys; sys.path.insert(0, str(HERE.parent)); from fetch_yahoo import ensure; ensure("dividends")      # downloads missing raw data from Yahoo Finance
IMG = HERE.parent.parent / "images"
FIN = {"SBK", "FSR", "NED", "ABG", "CPI", "SLM", "DSY"}
CO = {"SHP": "Shoprite", "PIK": "Pick n Pay", "WHL": "Woolworths", "SPP": "Spar", "SOL": "Sasol", "MTN": "MTN", "VOD": "Vodacom", "TKG": "Telkom",
      "AGL": "Anglo American", "IMP": "Impala Platinum", "GFI": "Gold Fields", "HAR": "Harmony", "SSW": "Sibanye-Stillwater", "MRP": "Mr Price",
      "TRU": "Truworths", "PPH": "Pepkor", "TBS": "Tiger Brands", "RCL": "RCL Foods", "FBR": "Famous Brands", "APN": "Aspen", "BID": "Bidcorp",
      "EXX": "Exxaro", "KIO": "Kumba Iron Ore", "NTC": "Netcare", "LHC": "Life Healthcare", "SAP": "Sappi", "OMN": "Omnia", "DRD": "DRDGOLD",
      "ARI": "African Rainbow", "NPH": "Northam Platinum", "DCP": "Dis-Chem", "SBK": "Standard Bank", "FSR": "FirstRand", "NED": "Nedbank",
      "ABG": "Absa", "CPI": "Capitec", "SLM": "Sanlam", "DSY": "Discovery", "BVT": "Bidvest", "CLS": "Clicks", "AVI": "AVI"}

EXCLUDED = {}
def series(path, t):
    out = {}
    for x in json.load(open(path))["timeseries"]["result"]:
        k = x["meta"]["type"][0]
        if k in x:
            out[k.replace("annual", "")] = {d["asOfDate"]: d["reportedValue"]["raw"] / 1e6 for d in x[k] if d}
            cur = {d.get("currencyCode") for d in x[k] if d}
            if k == "annualNetIncome" and cur != {"ZAR"}: EXCLUDED[t] = sorted(map(str, cur))
    return pd.DataFrame(out).sort_index()

rows = {}
for t, name in CO.items():
    px = json.load(open(HERE / "data" / f"yahoo_px_{t}.JO.json"))
    dv = pd.Series({pd.to_datetime(v["date"], unit="s").normalize(): v["amount"] for v in px.get("events", {}).get("dividends", {}).values()}).sort_index()
    fs = series(HERE / "data" / f"yahoo_fs_{t}.JO.json", t); sh = series(HERE / "data" / f"yahoo_sh_{t}.JO.json", t)
    if t in EXCLUDED: continue          # statements not in rand: per-share ratios against rand dividends would be wrong
    price = float(px["meta"]["regularMarketPrice"])
    if len(dv) == 0 or dv[dv.index > pd.Timestamp.now().normalize() - pd.Timedelta(days=365)].sum() == 0: continue    # only current payers
    ttm = dv[dv.index > pd.Timestamp.now().normalize() - pd.Timedelta(days=365)].sum()
    d = fs.join(sh[["OrdinarySharesNumber"]], how="left").dropna(subset=["NetIncome", "OrdinarySharesNumber"])
    hist = []
    for fy, r in d.iterrows():
        e = pd.Timestamp(fy)
        dps = dv[(dv.index > e - pd.Timedelta(days=365)) & (dv.index <= e)].sum()          # cents per share
        eps = r.NetIncome / r.OrdinarySharesNumber * 100                                    # cents (statements are in R million)
        fcfps = r.FreeCashFlow / r.OrdinarySharesNumber * 100 if pd.notna(r.get("FreeCashFlow")) else np.nan
        ic = r.EBIT / r.InterestExpense if pd.notna(r.get("EBIT")) and r.get("InterestExpense", 0) and r.InterestExpense > 0 else np.nan
        hist.append(dict(fy=str(fy), dps=float(dps), eps=float(eps), fcfps=float(fcfps), payout=float(dps / eps) if eps > 0 else np.nan,
                         fcf_cover=float(fcfps / dps) if dps > 0 and pd.notna(fcfps) else np.nan, interest_cover=float(ic) if pd.notna(ic) else np.nan))
    if not hist: continue
    h = pd.DataFrame(hist)
    def flag(r):
        if r.dps == 0: return "none"
        po, fc = r.payout, (np.nan if t in FIN else r.fcf_cover)
        if r.eps <= 0: return "red"
        if (po > 1) or (fc < 1): return "red"
        if (po >= .75) or (fc < 1.25): return "amber"
        return "green"
    h["flag"] = h.apply(flag, axis=1)
    h["cut_next"] = [(h.dps.iloc[i + 1] < .8 * h.dps.iloc[i]) if i + 1 < len(h) and h.dps.iloc[i] > 0 else np.nan for i in range(len(h))]
    l = h.iloc[-1]
    rows[t] = dict(name=name, financial=t in FIN, price_c=price, ttm_dps_c=float(ttm), yield_pct=float(ttm / price * 100), fy_end=l.fy, dps=l.dps, eps=l.eps,
                   payout=None if pd.isna(l.payout) else float(l.payout), fcf_cover=None if (t in FIN or pd.isna(l.fcf_cover)) else float(l.fcf_cover),
                   interest_cover=None if pd.isna(l.interest_cover) else float(l.interest_cover), flag=l.flag,
                   dps_change_pct=float((h.dps.iloc[-1] / h.dps.iloc[0] - 1) * 100) if h.dps.iloc[0] > 0 and len(h) > 1 else None, years=len(h),
                   history=h.replace({np.nan: None}).to_dict("records"))
df = pd.DataFrame(rows).T
# does a red/amber/green flag in year t say anything about a cut in year t+1?
obs = [(r["flag"], r["cut_next"]) for v in rows.values() for r in v["history"][:-1] if r["cut_next"] is not None]
bt = {f: dict(n=sum(1 for a, b in obs if a == f), cuts=sum(1 for a, b in obs if a == f and b)) for f in ("green", "amber", "red")}
res = dict(excluded_non_rand={CO[k]: v for k, v in EXCLUDED.items()}, companies=rows, backtest=bt, n=len(rows), counts={f: int((df.flag == f).sum()) for f in ("green", "amber", "red", "none")})
json.dump(res, open(HERE / "results.json", "w"), indent=1, default=float)

NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
col = {"green": GREEN, "amber": GOLD, "red": RED, "none": "#999"}
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 5.6))
o = df.sort_values("yield_pct", ascending=False).head(18); y = np.arange(len(o))
ax[0].barh(y, o.yield_pct.astype(float), color=[col[f] for f in o.flag], height=.7)
ax[0].set_yticks(y); ax[0].set_yticklabels(o.name); ax[0].invert_yaxis(); ax[0].set_xlabel("Dividend yield, last 12 months (%)")
ax[0].set_title("Highest 18 yields, coloured by sustainability flag", fontsize=10)
nf = df[~df.financial.astype(bool) & df.fcf_cover.notna() & df.payout.notna()]
ax[1].scatter(nf.payout.astype(float).clip(upper=2.5) * 100, nf.fcf_cover.astype(float).clip(upper=6), s=28, c=[col[f] for f in nf.flag], zorder=3)
ax[1].axvline(100, color="#999", ls="--", lw=.8); ax[1].axhline(1, color="#999", ls="--", lw=.8)
for _, r in nf.iterrows():
    if r.flag == "red" or r.fcf_cover > 4 or r.payout > 1.2: ax[1].annotate(r["name"], (min(r.payout, 2.5) * 100, min(r.fcf_cover, 6)), xytext=(4, 3), textcoords="offset points", fontsize=7)
ax[1].set_xlabel("Payout: dividends / profit, latest year (%)"); ax[1].set_ylabel("Free-cash-flow cover of the dividend (x)")
ax[1].set_title("Non-financial payers: profit and cash cover", fontsize=10)
plt.tight_layout(); plt.savefig(IMG / "dividends.png", dpi=130)
pd.set_option("display.width", 220)
t = df[["name", "fy_end", "yield_pct", "payout", "fcf_cover", "interest_cover", "flag", "dps_change_pct", "years"]].copy()
for c in ("yield_pct", "payout", "fcf_cover", "interest_cover", "dps_change_pct"): t[c] = pd.to_numeric(t[c], errors="coerce").round(2)
print(t.sort_values("yield_pct", ascending=False).to_string()); print(res["counts"], bt)
