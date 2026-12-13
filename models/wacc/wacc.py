"""Cost of capital for four JSE retailers: Shoprite, Pick n Pay, Woolworths, Spar.

Market data and annual statements come from Yahoo Finance's public endpoints (downloaded on first run
into data/, not committed). The risk-free rate and equity risk premium are NOT market data: they are
labelled assumptions set below. Run:  python wacc.py      Needs: numpy pandas matplotlib
"""
import json, time, urllib.request, urllib.parse
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
IMG = HERE.parent.parent / "images"
CO = {"SHP": "Shoprite", "PIK": "Pick n Pay", "WHL": "Woolworths", "SPP": "Spar"}
# ---- assumptions (not market data) ----
RF, ERP, TAX = 0.095, 0.055, 0.27     # risk-free (SA 10-year government bond, assumed), equity risk premium, statutory tax rate
SHOCK = 0.02                           # parallel interest-rate shock for the sensitivity, 200 basis points
TYPES = ("annualTotalDebt,annualInterestExpense,annualOrdinarySharesNumber,annualStockholdersEquity,"
         "annualMinorityInterest,annualCashAndCashEquivalents,annualEBIT,annualNetIncome,annualCapitalLeaseObligations,"
         "annualPretaxIncome,annualTaxProvision")

def get(url, path):
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return json.load(open(path))

def prices(sym):
    p1, p2 = int(pd.Timestamp("2021-12-01").timestamp()), int(time.time())
    j = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?period1={p1}&period2={p2}&interval=1d",
            HERE / "data" / f"yahoo_px_{sym}.json")["chart"]["result"][0]
    s = pd.Series(j["indicators"]["adjclose"][0]["adjclose"], index=pd.to_datetime(j["timestamp"], unit="s").normalize())
    s = s[~s.index.duplicated(keep="last")].dropna()
    return s[s.index < pd.Timestamp.now().normalize()], j["meta"]

def fundamentals(sym):
    j = get(f"https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{sym}?type={TYPES}&period1=1400000000&period2={int(time.time())}",
            HERE / "data" / f"yahoo_fs_{sym}.json")["timeseries"]["result"]
    out = {}
    for r in j:
        k = r["meta"]["type"][0]
        if k in r: out[k.replace("annual", "")] = {x["asOfDate"]: x["reportedValue"]["raw"] / 1e6 for x in r[k] if x}   # rand millions
    return out

mkt, _ = prices("^J203.JO")
weekly = lambda s: s.resample("W-FRI").last().pct_change().dropna()
rows, detail = {}, {}
for t, name in CO.items():
    sym = f"{t}.JO"
    px, meta = prices(sym); fs = fundamentals(sym)
    last = lambda k: sorted(fs[k].items())[-1]
    prev = lambda k: sorted(fs[k].items())[-2]
    fy, debt = last("TotalDebt"); debt0 = prev("TotalDebt")[1]
    _, intr = last("InterestExpense"); _, ebit = last("EBIT"); _, cash = last("CashAndCashEquivalents")
    _, shares = last("OrdinarySharesNumber"); _, bv = last("StockholdersEquity"); _, ni = last("NetIncome")
    price = float(meta["regularMarketPrice"]) / 100                    # Yahoo quotes JSE shares in cents
    cap = price * shares                                                # market capitalisation, R million
    # beta: 5 years of weekly returns on the JSE All Share (price index)
    df = pd.concat([weekly(px), weekly(mkt)], axis=1, keys=["s", "m"]).dropna()
    cov = np.cov(df.s, df.m); beta = cov[0, 1] / cov[1, 1]; n = len(df)
    se = np.sqrt(np.var(df.s - beta * df.m, ddof=2) / (np.var(df.m, ddof=1) * (n - 1)))
    adj = 0.67 * beta + 0.33                                            # Blume adjustment toward 1
    V = cap + debt; we, wd = cap / V, debt / V
    kd = intr / ((debt + debt0) / 2); ke = RF + adj * ERP
    wacc = we * ke + wd * kd * (1 - TAX)
    beta_u = adj / (1 + (1 - TAX) * debt / cap)
    rows[t] = dict(name=name, fy_end=fy, price=price, shares_m=shares, mkt_cap=cap, book_equity=bv, debt=debt, cash=cash,
                   net_debt=debt - cash, debt_to_cap=wd, debt_to_equity=debt / cap, ebit=ebit, interest=intr, net_income=ni,
                   interest_cover=ebit / intr if intr else None, beta_raw=beta, beta_se=se, beta_adj=adj, beta_obs=n, beta_unlevered=beta_u,
                   ke=ke, kd=kd, kd_after_tax=kd * (1 - TAX), wacc=wacc)
    # sensitivity to a parallel rate move: risk-free changes, equity premium and betas do not, debt reprices fully
    rows[t]["wacc_up"] = we * (ke + SHOCK) + wd * (kd + SHOCK) * (1 - TAX)
    rows[t]["wacc_down"] = we * (ke - SHOCK) + wd * (kd - SHOCK) * (1 - TAX)
    rows[t]["wacc_per_100bp"] = (rows[t]["wacc_up"] - rows[t]["wacc_down"]) / 4
    rows[t]["interest_cover_up"] = ebit / (intr + SHOCK * debt)         # if all debt repriced at once (upper bound on the hit)
# variant: same cost of debt for all four (the average observed), to see how much the ranking depends on each firm's own accounting cost of debt
kd_common = float(np.mean([r["kd"] for r in rows.values()]))
for t, r in rows.items():
    r["wacc_common_kd"] = (1 - r["debt_to_cap"]) * r["ke"] + r["debt_to_cap"] * kd_common * (1 - TAX)
    r["kd_common"] = kd_common
# grid: WACC across risk-free and equity-premium assumptions
grid = {}
for t, r in rows.items():
    we, wd = 1 - r["debt_to_cap"], r["debt_to_cap"]
    grid[t] = {f"{rf:.3f}|{erp:.3f}": we * (rf + r["beta_adj"] * erp) + wd * (r["kd"] + (rf - RF)) * (1 - TAX)
               for rf in (0.08, 0.09, 0.095, 0.10, 0.11) for erp in (0.045, 0.055, 0.065)}
json.dump(dict(assumptions=dict(rf=RF, erp=ERP, tax=TAX, shock=SHOCK), companies=rows, grid=grid), open(HERE / "results.json", "w"), indent=1, default=float)

IMG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
NAVY, GOLD, GREEN, GREY = "#0F1B2D", "#9A7430", "#2C5A4A", "#AEB6C2"
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.8))
order = sorted(rows, key=lambda t: rows[t]["wacc"])
x = np.arange(len(order)); lab = [rows[t]["name"] for t in order]
ke_c = [rows[t]["ke"] * (1 - rows[t]["debt_to_cap"]) * 100 for t in order]
kd_c = [rows[t]["kd_after_tax"] * rows[t]["debt_to_cap"] * 100 for t in order]
ax[0].bar(x, ke_c, color=NAVY, label="Equity share of WACC"); ax[0].bar(x, kd_c, bottom=ke_c, color=GOLD, label="Debt share of WACC")
for i, t in enumerate(order): ax[0].text(i, ke_c[i] + kd_c[i] + .15, f"{rows[t]['wacc']*100:.1f}%", ha="center", fontsize=9)
ax[0].set_xticks(x); ax[0].set_xticklabels(lab); ax[0].set_ylabel("WACC (%)"); ax[0].set_title("WACC and where it comes from", fontsize=10)
ax[0].legend(frameon=False, fontsize=8, loc="lower center", bbox_to_anchor=(.5, -.32), ncol=1)
ax[1].bar(x, [rows[t]["debt_to_cap"] * 100 for t in order], color=GREY)
for i, t in enumerate(order):
    ax[1].text(i, rows[t]["debt_to_cap"] * 100 + 1.2, f"{rows[t]['debt_to_cap']*100:.0f}%", ha="center", fontsize=9)
    ax[1].text(i, 3, f"interest cover\n{rows[t]['interest_cover']:.1f}x", ha="center", fontsize=8, color=NAVY)
ax[1].set_xticks(x); ax[1].set_xticklabels(lab); ax[1].set_ylabel("Debt / (debt + equity), %"); ax[1].set_ylim(0, 68)
ax[1].set_title("Leverage and how well profit covers interest", fontsize=10)
plt.tight_layout(); plt.savefig(IMG / "wacc-comparison.png", dpi=130)
for t, r in rows.items():
    print(t, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k not in ("name",)})
