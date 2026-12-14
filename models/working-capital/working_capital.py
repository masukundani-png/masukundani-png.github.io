"""Working-capital cycle benchmark of 22 JSE retailers, food producers and healthcare/industrial companies.

Statements: Yahoo Finance's public fundamentals endpoint (saved to data/, not committed); all figures are in rand.
Sales = gross profit + cost of revenue.  Year-end balances (not averages).
  DSO (debtor days)    = receivables / sales x 365
  DIO (stock days)     = inventory / cost of revenue x 365
  DPO (creditor days)  = trade payables / cost of revenue x 365
  CCC (cash conversion cycle) = DSO + DIO - DPO     (negative: suppliers fund the business)
  Rand value of 5 days: 5 x sales / 365 for debtors, 5 x cost of revenue / 365 for stock and creditors.
Run:  python working_capital.py      Needs: numpy pandas matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
import sys; sys.path.insert(0, str(HERE.parent)); from fetch_yahoo import ensure; ensure("working-capital")      # downloads missing raw data from Yahoo Finance
IMG = HERE.parent.parent / "images"
CO = {"SHP": ("Shoprite", "Food and general retail"), "PIK": ("Pick n Pay", "Food and general retail"), "WHL": ("Woolworths", "Food and general retail"),
      "SPP": ("Spar", "Food and general retail"), "MRP": ("Mr Price", "Clothing and pharmacy retail"), "TRU": ("Truworths", "Clothing and pharmacy retail"),
      "PPH": ("Pepkor", "Clothing and pharmacy retail"), "CLS": ("Clicks", "Clothing and pharmacy retail"), "DCP": ("Dis-Chem", "Clothing and pharmacy retail"),
      "TBS": ("Tiger Brands", "Food and chemicals producers"), "RCL": ("RCL Foods", "Food and chemicals producers"), "AVI": ("AVI", "Food and chemicals producers"),
      "LBR": ("Libstar", "Food and chemicals producers"), "OMN": ("Omnia", "Food and chemicals producers"), "SOL": ("Sasol", "Food and chemicals producers"),
      "FBR": ("Famous Brands", "Distribution, healthcare and other"), "APN": ("Aspen", "Distribution, healthcare and other"), "BID": ("Bidcorp", "Distribution, healthcare and other"),
      "BVT": ("Bidvest", "Distribution, healthcare and other"), "LHC": ("Life Healthcare", "Distribution, healthcare and other"), "NTC": ("Netcare", "Distribution, healthcare and other"),
      "ARL": ("Astral Foods", "Food and chemicals producers")}

def load(t):
    out = {}
    for x in json.load(open(HERE / "data" / f"yahoo_fs_{t}.JO.json"))["timeseries"]["result"]:
        k = x["meta"]["type"][0]
        if k in x: out[k.replace("annual", "")] = {d["asOfDate"]: d["reportedValue"]["raw"] / 1e6 for d in x[k] if d}
    return pd.DataFrame(out).sort_index()

rows = {}
for t, (name, grp) in CO.items():
    d = load(t).dropna(subset=["AccountsReceivable", "Inventory", "AccountsPayable", "GrossProfit", "CostOfRevenue"])
    if len(d) < 2: continue
    s = d.GrossProfit + d.CostOfRevenue; c = d.CostOfRevenue
    dso, dio, dpo = d.AccountsReceivable / s * 365, d.Inventory / c * 365, d.AccountsPayable / c * 365
    ccc = dso + dio - dpo
    l = d.iloc[-1]
    rows[t] = dict(name=name, group=grp, fy_end=str(d.index[-1]), sales_rbn=float(s.iloc[-1] / 1000), dso=float(dso.iloc[-1]), dio=float(dio.iloc[-1]), dpo=float(dpo.iloc[-1]),
                   ccc=float(ccc.iloc[-1]), ccc_first=float(ccc.iloc[0]), ccc_change=float(ccc.iloc[-1] - ccc.iloc[0]), years=len(d), first_fy=str(d.index[0]),
                   ccc_history={str(i): float(v) for i, v in ccc.items()},
                   net_trade_wc_rm=float(l.AccountsReceivable + l.Inventory - l.AccountsPayable),
                   five_days_stock_rm=float(5 * c.iloc[-1] / 365), five_days_debtors_rm=float(5 * s.iloc[-1] / 365), five_days_creditors_rm=float(5 * c.iloc[-1] / 365),
                   inventory_rm=float(l.Inventory), receivables_rm=float(l.AccountsReceivable), payables_rm=float(l.AccountsPayable))
df = pd.DataFrame(rows).T
grp = {g: dict(median_ccc=float(df[df.group == g].ccc.astype(float).median()), n=int((df.group == g).sum())) for g in df.group.unique()}
res = dict(companies=rows, groups=grp, n=len(rows))
json.dump(res, open(HERE / "results.json", "w"), indent=1, default=float)

NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 6.2))
o = df.sort_values("ccc", ascending=False); y = np.arange(len(o))
ax[0].barh(y, o.dio.astype(float), color=GOLD, height=.7, label="Stock days")
ax[0].barh(y, o.dso.astype(float), left=o.dio.astype(float), color=NAVY, height=.7, label="Debtor days")
ax[0].barh(y, -o.dpo.astype(float), color="#9fb0c3", height=.7, label="Creditor days (funding)")
ax[0].scatter(o.ccc.astype(float), y, color=RED, s=22, zorder=3, label="Cash conversion cycle")
ax[0].axvline(0, color="#333", lw=.8); ax[0].set_yticks(y); ax[0].set_yticklabels(o.name); ax[0].invert_yaxis(); ax[0].set_xlabel("Days, latest year")
ax[0].legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(.5, -.08), ncol=2); ax[0].set_title("What ties up cash, and what funds it", fontsize=10)
o2 = df.sort_values("ccc_change"); y2 = np.arange(len(o2))
ax[1].barh(y2, o2.ccc_change.astype(float), color=[GREEN if v < 0 else RED for v in o2.ccc_change.astype(float)], height=.7)
ax[1].axvline(0, color="#333", lw=.8); ax[1].set_yticks(y2); ax[1].set_yticklabels(o2.name); ax[1].invert_yaxis()
ax[1].set_xlabel("Change in cycle, days (earliest to latest year available)"); ax[1].set_title("Getting better (green) or worse (red)", fontsize=10)
plt.tight_layout(); plt.savefig(IMG / "working-capital.png", dpi=130)
pd.set_option("display.width", 200)
t = df[["name", "fy_end", "dso", "dio", "dpo", "ccc", "ccc_first", "ccc_change", "years", "sales_rbn"]].copy()
for c in ("dso", "dio", "dpo", "ccc", "ccc_first", "ccc_change", "sales_rbn"): t[c] = pd.to_numeric(t[c]).round(1)
print(t.sort_values("ccc").to_string()); print(grp)
