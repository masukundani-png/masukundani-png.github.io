"""How much of a JSE gold miner's share price moves with the gold price and how much with the rand?

Data: Yahoo Finance daily closes (saved to data/, not committed): COMEX gold futures (GC=F), USD/ZAR (ZAR=X), JSE All Share
(^J203.JO) and five JSE miners (dividend-adjusted). Weekly (Friday-to-Friday) log returns, 2016 to 2026.
  share return = a + b_gold x gold (USD) + b_rand x USD/ZAR + b_market x All Share + error      (OLS, Newey-West errors, 4 lags)
A positive b_rand means a weaker rand (higher USD/ZAR) lifts the share, all else equal.
Run:  python gold_miners.py      Needs: numpy pandas statsmodels matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
import sys; sys.path.insert(0, str(HERE.parent)); from fetch_yahoo import ensure; ensure("gold-miners")      # downloads missing raw data from Yahoo Finance
IMG = HERE.parent.parent / "images"
MINERS = {"GFI.JO": "Gold Fields", "HAR.JO": "Harmony", "DRD.JO": "DRDGOLD", "PAN.JO": "Pan African Resources", "SSW.JO": "Sibanye-Stillwater"}
WIN = 104        # rolling window, weeks (two years)

def load(file, adj=False):
    j = json.load(open(HERE / "data" / f"yahoo_{file}.json"))
    v = j["indicators"]["adjclose"][0]["adjclose"] if adj else j["indicators"]["quote"][0]["close"]
    s = pd.Series(v, index=pd.to_datetime(j["timestamp"], unit="s").normalize()).dropna()
    s = s[~s.index.duplicated(keep="last")]
    return s[s.index < pd.Timestamp.now().normalize()]

wk = lambda s: np.log(s.resample("W-FRI").last()).diff()
gold, fx, mkt = wk(load("GC_F")), wk(load("ZAR_X")), wk(load("J203.JO"))
res = {}; roll = {}
for sym, name in MINERS.items():
    key = sym.replace("^", "").replace("=", "_")
    px = load(key, adj=True)
    # a bad price print shows up as a huge weekly move that fully reverses the next week: drop both weeks
    r = wk(px)
    flip = (r.abs() > .4) & ((r + r.shift(-1)).abs() < .15)
    bad = int(flip.sum()); r = r[~(flip | flip.shift(1, fill_value=False))]
    d = pd.concat([r, gold, fx, mkt], axis=1, keys=["s", "g", "fx", "m"], sort=True).dropna()
    X = sm.add_constant(d[["g", "fx", "m"]]); fit = sm.OLS(d.s, X).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    ci = fit.conf_int()
    r2 = lambda cols: float(sm.OLS(d.s, sm.add_constant(d[cols])).fit().rsquared)
    res[name] = dict(symbol=sym, weeks=len(d), start=str(d.index[0].date()), bad_weeks_dropped=bad,
                     beta_gold=float(fit.params.g), beta_gold_lo=float(ci.loc["g", 0]), beta_gold_hi=float(ci.loc["g", 1]),
                     beta_rand=float(fit.params.fx), beta_rand_lo=float(ci.loc["fx", 0]), beta_rand_hi=float(ci.loc["fx", 1]),
                     beta_market=float(fit.params.m), r2_all=float(fit.rsquared), r2_gold_only=r2(["g"]), r2_market_only=r2(["m"]),
                     r2_gold_rand=r2(["g", "fx"]), vol_ann=float(d.s.std() * np.sqrt(52)))
    # rolling beta to the rand gold price (gold in USD plus the rand move)
    rg = d.g + d.fx
    roll[name] = rg.rolling(WIN).cov(d.s) / rg.rolling(WIN).var()
    res[name]["beta_rand_gold_full"] = float(np.cov(d.s, rg)[0, 1] / np.var(rg, ddof=1))
    res[name]["roll_min"] = float(roll[name].min()); res[name]["roll_max"] = float(roll[name].max()); res[name]["roll_last"] = float(roll[name].iloc[-1])
    res[name]["roll_last_date"] = str(roll[name].index[-1].date())
gold_vol = float(gold.dropna().std() * np.sqrt(52)); fx_vol = float(fx.dropna().std() * np.sqrt(52))
corr = float(pd.concat([gold, fx], axis=1, sort=True).dropna().corr().iloc[0, 1])
out = dict(miners=res, gold_vol_ann=gold_vol, rand_vol_ann=fx_vol, gold_rand_corr=corr, window_weeks=WIN)
json.dump(out, open(HERE / "results.json", "w"), indent=1)

NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
names = list(res); y = np.arange(len(names))
for off, k, c, lab in ((.17, "gold", GOLD, "Gold price (USD)"), (-.17, "rand", NAVY, "USD/ZAR (weaker rand up)")):
    b = np.array([res[n][f"beta_{k}"] for n in names]); lo = np.array([res[n][f"beta_{k}_lo"] for n in names]); hi = np.array([res[n][f"beta_{k}_hi"] for n in names])
    ax[0].barh(y + off, b, height=.32, color=c, label=lab, xerr=[b - lo, hi - b], error_kw=dict(lw=.8, capsize=2, ecolor="#555"))
ax[0].set_yticks(y); ax[0].set_yticklabels([n.replace(" Resources", "\nResources") for n in names]); ax[0].invert_yaxis(); ax[0].axvline(0, color="#333", lw=.8)
ax[0].set_xlabel("Share move for a 1% move in the driver (%), with 95% range"); ax[0].set_title("What moves each share, holding the market fixed", fontsize=10)
ax[0].legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.2), ncol=2, fontsize=8)
cols = [NAVY, GOLD, GREEN, RED, "#7a8aa0"]
for n, c in zip(names, cols): ax[1].plot(roll[n].index, roll[n].values, label=n, color=c, lw=1.4)
ax[1].axhline(1, color="#999", lw=.8, ls="--"); ax[1].set_ylabel("Beta to the rand gold price"); ax[1].set_title("Two-year rolling sensitivity to the rand gold price", fontsize=10)
ax[1].legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(.5, -.12), ncol=3)
plt.tight_layout(); plt.savefig(IMG / "gold-miners.png", dpi=130)
print({k: round(v, 3) for k, v in out.items() if k != "miners"})
print(pd.DataFrame(res).T[["weeks", "start", "bad_weeks_dropped", "beta_gold", "beta_gold_lo", "beta_gold_hi", "beta_rand", "beta_rand_lo", "beta_rand_hi", "beta_market", "r2_all", "r2_gold_only", "r2_market_only", "r2_gold_rand", "vol_ann", "beta_rand_gold_full", "roll_min", "roll_max", "roll_last"]].astype({c: float for c in ["beta_gold", "beta_gold_lo", "beta_gold_hi", "beta_rand", "beta_rand_lo", "beta_rand_hi", "beta_market", "r2_all", "r2_gold_only", "r2_market_only", "r2_gold_rand", "vol_ann", "beta_rand_gold_full", "roll_min", "roll_max", "roll_last"]}).round(2).to_string())
