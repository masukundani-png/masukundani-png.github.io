"""Crypto market risk: GARCH volatility, Value-at-Risk and a formal backtest.

Reads daily closes saved from Yahoo Finance (data/yahoo_*.json), builds rand-denominated
BTC and ETH series (USD price x USD/ZAR), fits models, backtests one-day VaR and writes
results.json plus the charts used on the website. Run:  python crypto_risk.py
Needs: numpy pandas scipy arch matplotlib
"""
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from arch import arch_model
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
OUT = HERE.parent.parent / "images"
WINDOW = 1000      # days of history used to fit / estimate each day's VaR
REFIT = 20         # re-estimate GARCH every 20 trading days
LEVELS = (0.95, 0.99)
POSITION = 1_000_000  # illustrative rand position

SYMBOLS = {"BTC-USD": "BTC-USD", "ETH-USD": "ETH-USD", "USDZAR": "ZAR=X"}

def fetch(name):
    """Download daily closes from Yahoo Finance's public chart endpoint into data/ (not committed)."""
    import urllib.request, urllib.parse, time
    p = HERE / "data" / f"yahoo_{name}.json"
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        url = ("https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(SYMBOLS[name]) +
               f"?period1={int(pd.Timestamp('2014-09-17').timestamp())}&period2={int(time.time())}&interval=1d")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return p

def load(name):
    j = json.load(open(fetch(name)))["chart"]["result"][0]
    s = pd.Series(j["indicators"]["quote"][0]["close"],
                  index=pd.to_datetime(j["timestamp"], unit="s").normalize(), name=name)
    s = s[~s.index.duplicated(keep="last")].dropna()
    return s[s.index < pd.Timestamp.now().normalize()]     # drop today's unfinished candle

fx = load("USDZAR")
prices = {}
for sym in ("BTC-USD", "ETH-USD"):
    usd = load(sym)
    f = fx.reindex(usd.index.union(fx.index)).ffill().reindex(usd.index)  # FX forward-filled over weekends
    prices[sym[:3]] = (usd * f).dropna()
df = pd.DataFrame(prices).dropna()
df = df[df.index >= "2017-11-09"]          # first date both series exist
ret = 100 * np.log(df).diff().dropna()      # daily log returns, percent

# ---------- descriptive statistics ----------
desc = {}
for c in ret:
    r = ret[c]
    desc[c] = dict(days=int(len(r)), mean=r.mean(), vol_daily=r.std(), vol_annual=r.std() * np.sqrt(365),
                   skew=stats.skew(r), excess_kurtosis=stats.kurtosis(r), worst=r.min(), best=r.max(),
                   jb_p=stats.jarque_bera(r).pvalue)

# ---------- one-day VaR models (returns in percent; VaR as positive loss %) ----------
def hist_var(r, a):  return -np.quantile(r, 1 - a)
FITS = [0, 0]   # refits attempted, refits rejected as boundary solutions

def garch_roll(r):
    """Rolling one-day-ahead GARCH(1,1)-t forecasts: returns dict level->array of VaR, and 97.5% ES."""
    n = len(r); idx = np.arange(WINDOW, n)
    mu = np.full(len(idx), np.nan); sg = np.full(len(idx), np.nan); nu = np.full(len(idx), np.nan)
    params = None
    for k, t in enumerate(idx):
        if k % REFIT == 0:
            res = arch_model(r.iloc[t - WINDOW:t], mean="Constant", vol="GARCH", p=1, q=1, dist="t").fit(disp="off")
            FITS[0] += 1
            if res.params["alpha[1]"] < 0.01 and params is not None:   # boundary solution: no ARCH effect found
                FITS[1] += 1                                            # keep the previous estimate instead
            else:
                params = res.params
        # filter recursion with the latest params on the window ending at t
        w = r.iloc[t - WINDOW:t].values
        m = params["mu"]; om, al, be, v = params["omega"], params["alpha[1]"], params["beta[1]"], params["nu"]
        s2 = np.var(w)
        for x in w: s2 = om + al * (x - m) ** 2 + be * s2
        mu[k], sg[k], nu[k] = m, np.sqrt(s2), v
    return idx, mu, sg, nu

def tquant(a, nu): return stats.t.ppf(a, nu) * np.sqrt((nu - 2) / nu)   # unit-variance Student-t quantile

def kupiec(x, n, p):
    """Proportion-of-failures LR test; x exceptions in n days, expected rate p."""
    if x == 0: lr = -2 * n * np.log(1 - p)
    else:
        ph = x / n
        lr = -2 * ((n - x) * np.log(1 - p) + x * np.log(p) - (n - x) * np.log(1 - ph) - x * np.log(ph))
    return lr, 1 - stats.chi2.cdf(lr, 1)

def christoffersen(h):
    """Independence LR test on the hit sequence (clustering of exceptions)."""
    h = np.asarray(h, int); a, b = h[:-1], h[1:]
    n00 = np.sum((a == 0) & (b == 0)); n01 = np.sum((a == 0) & (b == 1))
    n10 = np.sum((a == 1) & (b == 0)); n11 = np.sum((a == 1) & (b == 1))
    if n01 + n11 == 0 or n01 == 0 or n11 == 0 and n10 == 0: return np.nan, np.nan
    p01 = n01 / (n00 + n01); p11 = n11 / (n10 + n11) if (n10 + n11) else 0; p = (n01 + n11) / (n00 + n01 + n10 + n11)
    ll = lambda q, x, y: (x * np.log(1 - q) if q < 1 else 0) + (y * np.log(q) if q > 0 else 0)
    lr = -2 * (ll(p, n00 + n10, n01 + n11) - ll(p01, n00, n01) - ll(p11, n10, n11))
    return lr, 1 - stats.chi2.cdf(lr, 1)

results, series = {}, {}
for c in ret:
    r = ret[c]; n = len(r)
    idx, mu, sg, nu = garch_roll(r)
    realised = r.iloc[idx].values; dates = r.index[idx]
    V = {a: {} for a in LEVELS}
    for a in LEVELS:
        V[a]["Historical simulation"] = np.array([hist_var(r.iloc[t - WINDOW:t].values, a) for t in idx])
        V[a]["EWMA normal"] = np.array([stats.norm.ppf(a) * np.sqrt(np.sum((0.94 ** np.arange(WINDOW)[::-1] / np.sum(0.94 ** np.arange(WINDOW))) * r.iloc[t - WINDOW:t].values ** 2)) for t in idx])
        V[a]["GARCH(1,1)-t"] = -mu + sg * tquant(a, nu)
    results[c] = {}
    for a in LEVELS:
        for m, v in V[a].items():
            hit = realised < -v; x = int(hit.sum()); N = len(hit)
            lr_u, p_u = kupiec(x, N, 1 - a); lr_i, p_i = christoffersen(hit)
            results[c][f"{m}|{a}"] = dict(model=m, level=a, days=N, exceptions=int(x), expected=round(N * (1 - a), 1),
                                          rate=x / N, kupiec_p=p_u, indep_p=p_i,
                                          avg_var=float(np.mean(v)))
    series[c] = (dates, realised, V, sg)
    # today's risk snapshot from the model fitted on the latest window
    res = arch_model(r.iloc[-WINDOW:], mean="Constant", vol="GARCH", p=1, q=1, dist="t").fit(disp="off")
    f = res.forecast(horizon=1); m1 = float(f.mean.iloc[-1, 0]); s1 = float(np.sqrt(f.variance.iloc[-1, 0]))
    nu1 = float(res.params["nu"]); snap = dict(
        asof=str(r.index[-1].date()), cond_vol_daily=s1, nu=nu1, persistence=float(res.params["alpha[1]"] + res.params["beta[1]"]),
        alpha=float(res.params["alpha[1]"]), beta=float(res.params["beta[1]"]), omega=float(res.params["omega"]),
        var95=-m1 + s1 * tquant(0.95, nu1), var99=-m1 + s1 * tquant(0.99, nu1))
    q = 0.975; z = stats.t.ppf(q, nu1); sc = np.sqrt((nu1 - 2) / nu1)
    es_std = stats.t.pdf(z, nu1) * (nu1 + z * z) / ((1 - q) * (nu1 - 1))
    snap["es975"] = -m1 + s1 * sc * es_std
    snap["var95_rand"] = POSITION * snap["var95"] / 100; snap["var99_rand"] = POSITION * snap["var99"] / 100
    snap["es975_rand"] = POSITION * snap["es975"] / 100
    results[c]["snapshot"] = snap
    # worst days
    worst = r.nsmallest(5)
    results[c]["worst_days"] = [dict(date=str(d.date()), ret=float(v)) for d, v in worst.items()]

# portfolio view: 50/50 BTC/ETH, historical VaR over last WINDOW days
port = 0.5 * ret["BTC"] + 0.5 * ret["ETH"]
corr = float(ret["BTC"].corr(ret["ETH"]))
results["meta"] = dict(refits=FITS[0], refits_rejected=FITS[1], desc=desc, corr=corr, start=str(ret.index[0].date()), end=str(ret.index[-1].date()),
                       n=int(len(ret)), window=WINDOW, refit=REFIT, position=POSITION,
                       port_var99_hist=float(hist_var(port.iloc[-WINDOW:].values, .99)))
json.dump(results, open(HERE / "results.json", "w"), indent=1, default=float)
df.round(2).to_csv(HERE / "data" / "zar_prices.csv")

# ---------- charts ----------
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
NAVY, GOLD, GREEN, RED = "#0F1B2D", "#9A7430", "#2C5A4A", "#B23A2E"
fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
for a_, c, col in zip(ax, ("BTC", "ETH"), (NAVY, GOLD)):
    cond = pd.Series(np.nan, index=ret.index); d, rr, V, sg = series[c]
    cond.loc[d] = sg * np.sqrt(365)
    a_.plot(cond.index, cond.values, color=col, lw=1.2); a_.set_ylabel(f"{c} annualised vol (%)")
ax[0].set_title("GARCH(1,1)-t conditional volatility, rand returns")
plt.tight_layout(); plt.savefig(OUT / "crypto-risk-vol.png", dpi=130); plt.close()

d, rr, V, sg = series["BTC"]
fig, a_ = plt.subplots(figsize=(9, 4.2))
v = V[0.99]["GARCH(1,1)-t"]; hit = rr < -v
a_.bar(d, rr, color="#AEB6C2", width=1.2, label="Daily return")
a_.plot(d, -v, color=NAVY, lw=1.2, label="99% VaR (GARCH-t)")
a_.scatter(d[hit], rr[hit], color=RED, s=14, zorder=3, label=f"Exceptions ({int(hit.sum())})")
a_.set_ylabel("Return (%)"); a_.set_title("BTC/ZAR: one-day 99% VaR against realised returns"); a_.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
plt.tight_layout(); plt.savefig(OUT / "crypto-risk-var.png", dpi=130); plt.close()
print(json.dumps(results["meta"], indent=1, default=float))
for c in ("BTC", "ETH"):
    print(c, json.dumps(results[c]["snapshot"], indent=1))
    for k, v in results[c].items():
        if "|" in k: print(" ", k, v["exceptions"], round(v["expected"],1), round(v["kupiec_p"], 3), None if v["indep_p"] != v["indep_p"] else round(v["indep_p"], 3))
