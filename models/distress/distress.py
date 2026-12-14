"""Financial-distress screen of 31 non-financial JSE companies using the Altman Z''-score (emerging-market version).

Statements come from Yahoo Finance's public fundamentals endpoint (saved to data/, not committed).
Z'' = 3.25 + 6.56 X1 + 3.26 X2 + 6.72 X3 + 1.05 X4, where
  X1 = working capital / total assets, X2 = retained earnings / total assets,
  X3 = operating profit (EBIT) / total assets, X4 = book equity / total liabilities.
Zones: above 5.85 safe, 1.10 to 5.85 grey, below 1.10 distress (Altman's published cut-offs).
Banks, insurers and property funds are left out: the model does not suit them.
Run:  python distress.py      Needs: numpy pandas matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
import sys; sys.path.insert(0, str(HERE.parent)); from fetch_yahoo import ensure; ensure("distress")      # downloads missing raw data from Yahoo Finance
IMG = HERE.parent.parent / "images"
CO = {"SHP": "Shoprite", "PIK": "Pick n Pay", "WHL": "Woolworths", "SPP": "Spar", "SOL": "Sasol", "MTN": "MTN", "VOD": "Vodacom",
      "TKG": "Telkom", "AGL": "Anglo American", "IMP": "Impala Platinum", "GFI": "Gold Fields", "HAR": "Harmony", "SSW": "Sibanye-Stillwater",
      "MRP": "Mr Price", "TRU": "Truworths", "PPH": "Pepkor", "TBS": "Tiger Brands", "RCL": "RCL Foods", "FBR": "Famous Brands",
      "APN": "Aspen", "BID": "Bidcorp", "EXX": "Exxaro", "KIO": "Kumba Iron Ore", "NTC": "Netcare", "LHC": "Life Healthcare",
      "SAP": "Sappi", "OMN": "Omnia", "DRD": "DRDGOLD", "ARI": "African Rainbow", "NPH": "Northam Platinum", "DCP": "Dis-Chem"}
SAFE, DISTRESS = 5.85, 1.10

def load(t):
    r = json.load(open(HERE / "data" / f"yahoo_fs_{t}.JO.json"))["timeseries"]["result"]
    out = {}
    for x in r:
        k = x["meta"]["type"][0]
        if k in x: out[k.replace("annual", "")] = {d["asOfDate"]: d["reportedValue"]["raw"] / 1e6 for d in x[k] if d}
    return pd.DataFrame(out).sort_index()

def zscore(d):
    ta, tl = d.TotalAssets, d.TotalLiabilitiesNetMinorityInterest
    x1 = (d.CurrentAssets - d.CurrentLiabilities) / ta; x2 = d.RetainedEarnings / ta; x3 = d.EBIT / ta; x4 = (ta - tl) / tl
    return 3.25 + 6.56 * x1 + 3.26 * x2 + 6.72 * x3 + 1.05 * x4, x1, x2, x3, x4

zone = lambda z: "safe" if z > SAFE else ("grey" if z >= DISTRESS else "distress")
rows, skipped = {}, []
for t, name in CO.items():
    try: d = load(t).dropna(subset=["TotalAssets", "CurrentAssets", "CurrentLiabilities", "RetainedEarnings", "EBIT", "TotalLiabilitiesNetMinorityInterest"])
    except FileNotFoundError: skipped.append(name); continue
    if len(d) < 2: skipped.append(name); continue
    z, x1, x2, x3, x4 = zscore(d)
    last = d.iloc[-1]
    ie = last.get("InterestExpense", np.nan)
    rows[t] = dict(name=name, fy_end=str(d.index[-1]), z=float(z.iloc[-1]), zone=zone(z.iloc[-1]), z_history={str(i): float(v) for i, v in z.items()},
                   x1=float(x1.iloc[-1]), x2=float(x2.iloc[-1]), x3=float(x3.iloc[-1]), x4=float(x4.iloc[-1]),
                   total_assets_rbn=float(last.TotalAssets / 1000),
                   interest_cover=float(last.EBIT / ie) if ie and ie > 0 else None,
                   cfo_to_debt=float(last.OperatingCashFlow / last.TotalDebt) if last.get("TotalDebt", 0) and last.TotalDebt > 0 else None,
                   z_change=float(z.iloc[-1] - z.iloc[0]), years=len(d))
df = pd.DataFrame(rows).T
res = dict(thresholds=dict(safe=SAFE, distress=DISTRESS), companies=rows, skipped=skipped,
           counts={z: int((df.zone == z).sum()) for z in ("safe", "grey", "distress")})
json.dump(res, open(HERE / "results.json", "w"), indent=1, default=float)

# chart: Z'' by company, coloured by zone, latest year, with first-year marker
order = df.sort_values("z", ascending=True)
NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
col = {"safe": GREEN, "grey": GOLD, "distress": RED}
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(8, 7))
y = np.arange(len(order))
ax.barh(y, order.z.astype(float), color=[col[z] for z in order.zone], height=.7)
first = [list(r.values())[0] for r in order.z_history]
ax.scatter(first, y, color="black", s=14, zorder=3, label="Same company, earliest year available")
ax.axvline(SAFE, color="#333", ls="--", lw=.8); ax.axvline(DISTRESS, color="#333", ls="--", lw=.8); ax.axvline(0, color="#333", lw=.8)
ax.set_yticks(y); ax.set_yticklabels(order.name); ax.set_xlabel("Altman Z'' score (latest year)")
ax.text(SAFE + .1, -1.2, "safe", fontsize=8); ax.text(DISTRESS + .1, -1.2, "grey zone", fontsize=8); ax.set_ylim(-1.6, len(order) - .4)
ax.legend(loc="lower right", frameon=False); plt.tight_layout(); plt.savefig(IMG / "distress-zscores.png", dpi=130)
pd.set_option("display.width", 200)
print(df[["name", "fy_end", "z", "zone", "x1", "x2", "x3", "x4", "interest_cover", "cfo_to_debt", "z_change", "years"]].astype({"z": float}).sort_values("z").round(2).to_string())
print(res["counts"], skipped)
