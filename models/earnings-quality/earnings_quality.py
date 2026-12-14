"""Earnings-quality screen of 31 non-financial JSE companies: Beneish M-score and cash backing of profit.

Statements come from Yahoo Finance's public fundamentals endpoint (saved to data/, not committed). Revenue is
gross profit + cost of revenue. Beneish (1999) eight-variable M-score:
  M = -4.84 + 0.920 DSRI + 0.528 GMI + 0.404 AQI + 0.892 SGI + 0.115 DEPI - 0.172 SGAI + 4.679 TATA - 0.327 LVGI
Each index compares this year with last year. A score ABOVE -1.78 is the published cut-off for "possible manipulator".
When a company does not report an item (selling and admin costs, long-term debt) the index is set to its neutral value
(1; for debt, zero debt) and the company is marked. Also reported: total accruals / assets = (profit - operating cash flow) / assets,
and cash conversion = cumulative operating cash flow / cumulative profit over the years available.
An index outside 0.33 to 3 (for example a gross margin that collapses and recovers) makes the score meaningless, so such scores are marked unreliable and are not flagged. Banks, insurers and property funds are left out. Run:  python earnings_quality.py     Needs: numpy pandas matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
import sys; sys.path.insert(0, str(HERE.parent)); from fetch_yahoo import ensure; ensure("earnings-quality")      # downloads missing raw data from Yahoo Finance
IMG = HERE.parent.parent / "images"
CUT = -1.78
CO = {"SHP": "Shoprite", "PIK": "Pick n Pay", "WHL": "Woolworths", "SPP": "Spar", "SOL": "Sasol", "MTN": "MTN", "VOD": "Vodacom",
      "TKG": "Telkom", "AGL": "Anglo American", "IMP": "Impala Platinum", "GFI": "Gold Fields", "HAR": "Harmony", "SSW": "Sibanye-Stillwater",
      "MRP": "Mr Price", "TRU": "Truworths", "PPH": "Pepkor", "TBS": "Tiger Brands", "RCL": "RCL Foods", "FBR": "Famous Brands",
      "APN": "Aspen", "BID": "Bidcorp", "EXX": "Exxaro", "KIO": "Kumba Iron Ore", "NTC": "Netcare", "LHC": "Life Healthcare",
      "SAP": "Sappi", "OMN": "Omnia", "DRD": "DRDGOLD", "ARI": "African Rainbow", "NPH": "Northam Platinum", "DCP": "Dis-Chem"}

def load(t):
    out = {}
    for x in json.load(open(HERE / "data" / f"yahoo_fs_{t}.JO.json"))["timeseries"]["result"]:
        k = x["meta"]["type"][0]
        if k in x: out[k.replace("annual", "")] = {d["asOfDate"]: d["reportedValue"]["raw"] / 1e6 for d in x[k] if d}
    d = pd.DataFrame(out).sort_index()
    d["Sales"] = d.GrossProfit + d.CostOfRevenue
    return d

def mscore(d):
    d = d.copy(); notes = set()
    if "SellingGeneralAndAdministration" not in d or d.SellingGeneralAndAdministration.isna().any(): notes.add("no selling and admin costs reported: that index set to 1")
    if "LongTermDebt" not in d or d.LongTermDebt.isna().any(): notes.add("no long-term debt reported: treated as zero")
    sga = d.get("SellingGeneralAndAdministration", pd.Series(np.nan, index=d.index))
    ltd = d.get("LongTermDebt", pd.Series(np.nan, index=d.index)).fillna(0)
    p = d.shift(1); sga_p = sga.shift(1); ltd_p = ltd.shift(1)
    gm, gm_p = d.GrossProfit / d.Sales, p.GrossProfit / p.Sales
    idx = pd.DataFrame(index=d.index)
    idx["DSRI"] = (d.AccountsReceivable / d.Sales) / (p.AccountsReceivable / p.Sales)
    idx["GMI"] = gm_p / gm
    idx["AQI"] = (1 - (d.CurrentAssets + d.NetPPE) / d.TotalAssets) / (1 - (p.CurrentAssets + p.NetPPE) / p.TotalAssets)
    idx["SGI"] = d.Sales / p.Sales
    idx["DEPI"] = (p.DepreciationAndAmortization / (p.DepreciationAndAmortization + p.NetPPE)) / (d.DepreciationAndAmortization / (d.DepreciationAndAmortization + d.NetPPE))
    idx["SGAI"] = ((sga / d.Sales) / (sga_p / p.Sales)).fillna(1)
    idx["LVGI"] = ((d.CurrentLiabilities + ltd) / d.TotalAssets) / ((p.CurrentLiabilities + ltd_p) / p.TotalAssets)
    idx["TATA"] = (d.NetIncome - d.OperatingCashFlow) / d.TotalAssets
    idx["M"] = (-4.84 + .920 * idx.DSRI + .528 * idx.GMI + .404 * idx.AQI + .892 * idx.SGI + .115 * idx.DEPI - .172 * idx.SGAI
                + 4.679 * idx.TATA - .327 * idx.LVGI)
    return idx.dropna(subset=["M"]), sorted(notes)

rows = {}
for t, name in CO.items():
    d = load(t)
    idx, notes = mscore(d)
    if idx.empty: continue
    l = idx.iloc[-1]
    both = d.dropna(subset=["NetIncome", "OperatingCashFlow"]); ni, cfo = both.NetIncome.sum(), both.OperatingCashFlow.sum()
    unreliable = bool(any(not (.33 <= l[k] <= 3) for k in ("DSRI", "GMI", "AQI", "SGI")))
    rows[t] = dict(name=name, fy_end=str(idx.index[-1]), m=float(l.M), flag=bool(l.M > CUT) and not unreliable, unreliable=unreliable, history={str(i): float(v) for i, v in idx.M.items()},
                   years_flagged=int((idx.M > CUT).sum()), years_scored=len(idx),
                   dsri=float(l.DSRI), gmi=float(l.GMI), aqi=float(l.AQI), sgi=float(l.SGI), depi=float(l.DEPI), sgai=float(l.SGAI), lvgi=float(l.LVGI),
                   tata=float(l.TATA), cash_conversion=float(cfo / ni) if ni > 0 else None, profit_sum_rm=float(ni), cfo_sum_rm=float(cfo),
                   years_in_sum=len(both), notes=notes)
df = pd.DataFrame(rows).T
res = dict(cutoff=CUT, companies=rows, n=len(rows), n_flag=int(df.flag.sum()), n_unreliable=int(df.unreliable.sum()), n_above_cut_raw=int((df.m.astype(float) > CUT).sum()), n_flag_all_years=int((df.years_flagged == df.years_scored).sum()))
json.dump(res, open(HERE / "results.json", "w"), indent=1, default=float)

NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 6.6), gridspec_kw=dict(width_ratios=[1, 1]))
o = df.sort_values("m", ascending=True); y = np.arange(len(o))
ax[0].barh(y, o.m.astype(float), color=["#999" if u else (RED if f else GREEN) for f, u in zip(o.flag, o.unreliable)], height=.7)
ax[0].axvline(CUT, color="#333", ls="--", lw=.8); ax[0].set_yticks(y); ax[0].set_yticklabels(o.name); ax[0].set_xlabel("Beneish M-score, latest year (above the line is flagged)")
ax[0].set_title("Beneish screen (grey: an index is out of range, score unreliable)", fontsize=9.5)
ax[1].scatter(df.tata.astype(float) * 100, [(c if c is not None else np.nan) for c in df.cash_conversion.astype(float)], s=22, color=NAVY, zorder=3)
for _, r in df.iterrows():
    if r.cash_conversion is not None and (r.cash_conversion < .8 or r.tata > .03 or r.cash_conversion > 4):
        ax[1].annotate(r["name"], (r.tata * 100, r.cash_conversion), xytext=(4, 3), textcoords="offset points", fontsize=7.5)
ax[1].axhline(1, color="#999", ls="--", lw=.8); ax[1].axvline(0, color="#999", lw=.8)
ax[1].set_xlabel("Latest-year accruals: (profit - operating cash flow) / assets, %"); ax[1].set_ylabel("Cash conversion: cumulative cash flow / profit")
ax[1].set_ylim(0, 8); ax[1].text(.02, .97, "off scale: Sappi 20.6, Telkom 11.5", transform=ax[1].transAxes, fontsize=7.5, va="top")
ax[1].set_title("Is profit backed by cash?", fontsize=10)
plt.tight_layout(); plt.savefig(IMG / "earnings-quality.png", dpi=130)
pd.set_option("display.width", 220)
t = df[["name", "fy_end", "m", "flag", "unreliable", "years_flagged", "years_scored", "tata", "cash_conversion", "dsri", "gmi", "aqi", "sgi", "years_in_sum"]].copy()
for c in ("m", "tata", "cash_conversion", "dsri", "gmi", "aqi", "sgi"): t[c] = pd.to_numeric(t[c], errors="coerce").round(2)
print(t.sort_values("m").to_string()); print(res["n"], res["n_flag"], res["n_flag_all_years"])
print({r["name"]: r["notes"] for r in rows.values() if r["notes"]})
