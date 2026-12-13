"""Portfolio construction on 12 JSE shares: equal weight, minimum variance, maximum return-to-risk and
inverse volatility, tested out of sample with annual-window estimation and quarterly rebalancing.

Daily adjusted closes (dividends included) come from Yahoo Finance's public chart endpoint, downloaded on
first run into data/ (not committed). Run:  python portfolio.py     Needs: numpy pandas scipy matplotlib
"""
import json, time, urllib.request, urllib.parse
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import minimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
IMG = HERE.parent.parent / "images"
NAMES = {"NPN": "Naspers", "SBK": "Standard Bank", "FSR": "FirstRand", "CPI": "Capitec", "MTN": "MTN", "SHP": "Shoprite",
         "SOL": "Sasol", "AGL": "Anglo American", "BTI": "BAT", "SLM": "Sanlam", "IMP": "Impala Platinum", "GFI": "Gold Fields"}
BENCH = "STX40"           # Satrix 40 ETF, a tradable proxy for the JSE Top 40 with dividends reinvested
WINDOW, REBAL = 756, 63   # 3 years of daily data to estimate, rebalance every quarter (63 trading days)
CAP_MIN, CAP_MAX = 0.20, 0.25   # per-share weight caps for min-variance and max return-to-risk
COST = 0.0025             # assumed trading cost per rand traded, one way (an assumption, not a quote)
DAYS = 252

def px(sym):
    p = HERE / "data" / f"yahoo_{sym}.json"
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        p1, p2 = int(pd.Timestamp("2016-12-01").timestamp()), int(time.time())
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym + '.JO')}?period1={p1}&period2={p2}&interval=1d"
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
    j = json.load(open(p))["chart"]["result"][0]
    s = pd.Series(j["indicators"]["adjclose"][0]["adjclose"], index=pd.to_datetime(j["timestamp"], unit="s").normalize())
    s = s[~s.index.duplicated(keep="last")].dropna()
    return s[s.index < pd.Timestamp.now().normalize()]

P = pd.DataFrame({k: px(k) for k in list(NAMES) + [BENCH]}).dropna()
# Yahoo has isolated bad prints (price off by a factor of about 100 for one day, then back). Remove any price that is
# below 0.3x or above 3x the median of the surrounding 7 days and carry the previous price forward.
FIXED = []
for c in P:
    med = P[c].rolling(7, center=True, min_periods=3).median(); ratio = P[c] / med
    for d in P.index[(ratio < 0.3) | (ratio > 3)]: FIXED.append((c, str(d.date())))
    P.loc[(ratio < 0.3) | (ratio > 3), c] = np.nan
P = P.ffill()
R = P.pct_change().dropna()
A, B = R[list(NAMES)], R[BENCH]
n = A.shape[1]

def solve(obj, cap, extra=()):
    x0 = np.full(n, 1 / n)
    r = minimize(obj, x0, method="SLSQP", bounds=[(0, cap)] * n, constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}, *extra],
                 options={"maxiter": 500, "ftol": 1e-12})
    return r.x if r.success else x0
def w_eq(h): return np.full(n, 1 / n)
def w_minvar(h):
    C = h.cov().values * DAYS; return solve(lambda w: w @ C @ w, CAP_MIN)
def w_maxratio(h):
    m, C = h.mean().values * DAYS, h.cov().values * DAYS
    return solve(lambda w: -(w @ m) / np.sqrt(w @ C @ w), CAP_MAX)
def w_invvol(h):
    v = 1 / h.std().values; return v / v.sum()
STRATS = {"Equal weight": w_eq, "Minimum variance": w_minvar, "Maximum return-to-risk": w_maxratio, "Inverse volatility": w_invvol}

# ---------- walk-forward backtest ----------
dates = A.index; start = WINDOW
port = {k: [] for k in STRATS}; turn = {k: [] for k in STRATS}; W = {k: [] for k in STRATS}; idx = []
cur = {k: None for k in STRATS}
for t0 in range(start, len(A), REBAL):
    hist = A.iloc[t0 - WINDOW:t0]; seg = A.iloc[t0:t0 + REBAL]
    for k, f in STRATS.items():
        w = f(hist)
        drift = cur[k] if cur[k] is not None else np.zeros(n)
        tr = np.abs(w - drift).sum() if cur[k] is not None else 1.0       # first purchase counts as full turnover
        turn[k].append(tr); W[k].append(w)
        vals = np.cumprod(1 + seg.values, axis=0) @ w                     # buy-and-hold within the quarter
        r = np.r_[vals[0] - 1, vals[1:] / vals[:-1] - 1]
        r[0] -= COST * tr                                                   # trading cost on the rebalance day
        port[k].extend(r)
        end = np.cumprod(1 + seg.values, axis=0)[-1] * w; cur[k] = end / end.sum()
    idx.extend(seg.index)
OOS = pd.DataFrame(port, index=idx)
OOS[f"Benchmark: Satrix 40"] = B.loc[OOS.index]
def stats(r):
    yrs = len(r) / DAYS; tot = (1 + r).prod()
    cagr = tot ** (1 / yrs) - 1; vol = r.std() * np.sqrt(DAYS); eq = (1 + r).cumprod(); dd = (eq / eq.cummax() - 1).min()
    return dict(cagr=cagr, vol=vol, ratio=cagr / vol, max_drawdown=dd, worst_day=r.min(), final=tot)
table = {k: stats(OOS[k]) for k in OOS}
for k in STRATS: table[k]["turnover_per_rebalance"] = float(np.mean(turn[k][1:]))
for k in STRATS: table[k]["avg_max_weight"] = float(np.mean([w.max() for w in W[k]]))
# in-sample vs out-of-sample ratio for the optimised strategies, to show estimation error
ins = {}
for k in ("Minimum variance", "Maximum return-to-risk"):
    w = {"Minimum variance": w_minvar, "Maximum return-to-risk": w_maxratio}[k](A.iloc[:WINDOW])
    r = A.iloc[:WINDOW] @ w; ins[k] = float(((1 + r).prod() ** (DAYS / WINDOW) - 1) / (r.std() * np.sqrt(DAYS)))
# full-sample frontier (in sample, long-only, 25% cap) for the chart
m, C = A.mean().values * DAYS, A.cov().values * DAYS
fr = []
for tgt in np.linspace(m.min() * .6 + m.max() * .0, np.sort(m)[-3], 30):
    w = solve(lambda w: w @ C @ w, CAP_MAX, extra=({"type": "eq", "fun": lambda w, tgt=tgt: w @ m - tgt},))
    if abs(w @ m - tgt) < 1e-4: fr.append((np.sqrt(w @ C @ w), w @ m))
latest = {k: dict(zip(NAMES.values(), map(float, STRATS[k](A.iloc[-WINDOW:])))) for k in STRATS}
corr = A.corr().values; avg_corr = float((corr.sum() - n) / (n * (n - 1)))
meta = dict(bad_prints_fixed=FIXED, first=str(P.index[0].date()), last=str(P.index[-1].date()), days=len(R), oos_first=str(OOS.index[0].date()),
            oos_days=len(OOS), rebalances=len(W["Equal weight"]), avg_pair_corr=avg_corr, window=WINDOW, rebal=REBAL,
            cost=COST, caps=[CAP_MIN, CAP_MAX], names=NAMES, indiv={NAMES[c]: dict(cagr=stats(A[c])["cagr"], vol=stats(A[c])["vol"]) for c in A})
json.dump(dict(meta=meta, table=table, insample_ratio=ins, latest_weights=latest), open(HERE / "results.json", "w"), indent=1, default=float)
P.round(4).to_csv(HERE / "data" / "adjusted_closes.csv")

IMG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
NAVY, GOLD, GREEN, GREY, RED = "#0F1B2D", "#9A7430", "#2C5A4A", "#AEB6C2", "#B23A2E"
fig, ax = plt.subplots(figsize=(8.5, 4.4))
ax.scatter([np.sqrt(C[i, i]) * 100 for i in range(n)], m * 100, color=GREY, s=26, zorder=2)
for i, nm in enumerate(NAMES.values()): ax.annotate(nm, (np.sqrt(C[i, i]) * 100, m[i] * 100), fontsize=7, xytext=(3, 3), textcoords="offset points", color="#5A6372")
if fr: ax.plot([f[0] * 100 for f in fr], [f[1] * 100 for f in fr], color=NAVY, lw=2, label="Efficient frontier (long only, 25% cap)")
for k, c, mk in (("Equal weight", GOLD, "o"), ("Minimum variance", GREEN, "s"), ("Maximum return-to-risk", RED, "^")):
    w = {"Equal weight": w_eq, "Minimum variance": w_minvar, "Maximum return-to-risk": w_maxratio}[k](A)
    ax.scatter(np.sqrt(w @ C @ w) * 100, w @ m * 100, color=c, marker=mk, s=70, zorder=3, label=k)
ax.set_xlabel("Volatility (% a year)"); ax.set_ylabel("Return (% a year)"); ax.set_title("Full-sample risk and return, 12 JSE shares (in sample)", fontsize=10)
ax.legend(frameon=False, fontsize=8, loc="upper left"); plt.tight_layout(); plt.savefig(IMG / "portfolio-frontier.png", dpi=130); plt.close()
fig, ax = plt.subplots(figsize=(8.5, 4))
cols = {"Equal weight": GOLD, "Minimum variance": GREEN, "Maximum return-to-risk": RED, "Inverse volatility": GREY, "Benchmark: Satrix 40": NAVY}
for k, c in cols.items(): ax.plot(OOS.index, (1 + OOS[k]).cumprod(), color=c, lw=1.6 if k != "Benchmark: Satrix 40" else 1.2, ls="-" if k != "Benchmark: Satrix 40" else "--", label=k)
ax.set_ylabel("Growth of R1 (after costs)"); ax.set_title("Out-of-sample growth of R1, quarterly rebalancing", fontsize=10)
ax.legend(frameon=False, fontsize=8, loc="upper left"); plt.tight_layout(); plt.savefig(IMG / "portfolio-growth.png", dpi=130)
print(json.dumps(meta | {"names": None, "indiv": None}, indent=1))
for k, v in table.items(): print(f"{k:26}", {a: round(b, 3) for a, b in v.items()})
print("in-sample ratio", ins)
