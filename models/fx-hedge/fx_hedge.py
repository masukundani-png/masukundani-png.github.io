"""Should a rand importer hedge a dollar payable? Unhedged vs forward vs half hedge vs option, 2015-2026.

Data: daily USD/ZAR (Yahoo ZAR=X) and the US 3-month bill rate (Yahoo ^IRX), saved to data/ (not committed).
NOT market data (assumptions set below): the rand-dollar interest-rate gap used to price forwards, and the
option volatility. Run:  python fx_hedge.py     Needs: numpy pandas scipy matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
import sys; sys.path.insert(0, str(HERE.parent)); from fetch_yahoo import ensure; ensure("fx-hedge")      # downloads missing raw data from Yahoo Finance
IMG = HERE.parent.parent / "images"
GAP = 0.04          # ASSUMPTION: rand 3-month rate minus US 3-month rate, per year. Forward = spot x (1 + GAP x 0.25)
TENOR = 63          # trading days to the payment date (about three months)
STEP = 21           # a new payable starts every month
USD = 1_000_000     # size of each payable in dollars
IV_PREMIUM = 0.0    # ASSUMPTION: option volatility = last 60 days' realised volatility + this

def load(n):
    j = json.load(open(HERE / "data" / f"yahoo_{n}.json"))
    s = pd.Series(j["indicators"]["quote"][0]["close"], index=pd.to_datetime(j["timestamp"], unit="s").normalize()).dropna()
    s = s[~s.index.duplicated(keep="last")]
    return s[s.index < pd.Timestamp.now().normalize()]            # drop today's unfinished candle

fx = load("ZAR=X".replace("=", "").replace("^", ""))
irx = load("IRX").reindex(fx.index).ffill().clip(lower=0) / 100
vol = np.log(fx).diff().rolling(60).std() * np.sqrt(252)

def gk_call(S, K, T, rd, rf, v):
    """Garman-Kohlhagen call on one dollar, priced in rand."""
    d1 = (np.log(S / K) + (rd - rf + v * v / 2) * T) / (v * np.sqrt(T)); d2 = d1 - v * np.sqrt(T)
    return S * np.exp(-rf * T) * norm.cdf(d1) - K * np.exp(-rd * T) * norm.cdf(d2)

def run(gap):
    rows = []
    for i in range(60, len(fx) - TENOR, STEP):
        s0, sT = fx.iloc[i], fx.iloc[i + TENOR]
        fwd = s0 * (1 + gap * 0.25)
        rf = irx.iloc[i]; rd = rf + gap
        prem = gk_call(s0, fwd, 0.25, rd, rf, vol.iloc[i] + IV_PREMIUM) * np.exp(rd * 0.25)   # premium paid today, carried to payment date
        rows.append(dict(start=fx.index[i], pay=fx.index[i + TENOR], spot=s0, fwd=fwd, spot_pay=sT, premium=prem,
                         unhedged=sT, forward=fwd, half=(sT + fwd) / 2, option=min(sT, fwd) + prem))
    return pd.DataFrame(rows).set_index("start")

df = run(GAP)
S = ["unhedged", "forward", "half", "option"]
NAME = {"unhedged": "Unhedged", "forward": "Forward on all", "half": "Forward on half", "option": "Call option"}
res = {}
for s in S:
    over = (df[s] / df.spot - 1) * 100                            # % above a budget set at the spot rate on the day the payable arose
    res[s] = dict(name=NAME[s], extra_vs_unhedged_rm=float((df[s] - df.unhedged).mean() * USD / 1e6),
                  mean_over_budget_pct=over.mean(), sd_over_budget_pct=over.std(), p95_over_budget_pct=over.quantile(.95), best_over_budget_pct=over.min(),
                  worst_over_budget_pct=over.max(), worst_over_budget_rm=float(((df[s] - df.spot).max()) * USD / 1e6),
                  cheaper_than_unhedged_pct=float((df[s] < df.unhedged).mean() * 100) if s != "unhedged" else None)
avg_premium = float(df.premium.mean() / df.spot.mean() * 100)
# sensitivity to the interest-rate gap
sens = {}
for g in (0.02, 0.04, 0.06):
    d = run(g)
    sens[f"{g*100:.0f}%"] = dict(forward_minus_unhedged_rm=float((d.forward - d.unhedged).mean() * USD / 1e6),
                                  option_minus_unhedged_rm=float((d.option - d.unhedged).mean() * USD / 1e6),
                                  forward_pct_cheaper=float((d.forward < d.unhedged).mean() * 100))
# by sub-period
per = {}
for name, a, b in (("2015 to 2019", "2015", "2019"), ("2020 to 2022", "2020", "2022"), ("2023 to 2026", "2023", "2026")):
    d = df.loc[a:b]
    per[name] = dict(n=len(d), rand_move_pct=float((d.spot_pay / d.spot - 1).mean() * 100),
                     forward_minus_unhedged_rm=float((d.forward - d.unhedged).mean() * USD / 1e6),
                     worst_unhedged_over_budget_pct=float(((d.spot_pay / d.spot - 1) * 100).max()))
spot_now = float(fx.iloc[-1])
out = dict(period=[str(df.index[0].date()), str(df.pay.iloc[-1].date())], n=len(df), gap=GAP, spot_now=spot_now,
           us_bill_now=float(irx.iloc[-1] * 100), vol_now=float(vol.iloc[-1] * 100), avg_option_premium_pct=avg_premium,
           strategies=res, sensitivity=sens, periods=per,
           rand_move_mean_pct=float((df.spot_pay / df.spot - 1).mean() * 100),
           rand_move_sd_pct=float((df.spot_pay / df.spot - 1).std() * 100),
           forward_premium_pct=GAP * 25)
json.dump(out, open(HERE / "results.json", "w"), indent=1, default=float)

# ---- charts ----
NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10, 3.9))
cols = {"unhedged": RED, "forward": NAVY, "half": GOLD, "option": GREEN}
over = {s: (df[s] / df.spot - 1) * 100 for s in S}
bp = ax[0].boxplot([over[s] for s in S], tick_labels=[NAME[s].replace(" on ", "\non ") for s in S], whis=(5, 95), showfliers=False, patch_artist=True,
                   medianprops=dict(color="white", lw=1.5))
for p, s in zip(bp["boxes"], S): p.set_facecolor(cols[s]); p.set_edgecolor(cols[s])
ax[0].axhline(0, color="#333", lw=.8); ax[0].set_ylabel("Cost above the spot rate on the day it arose (%)")
ax[0].set_title("What the payable ended up costing, against budget", fontsize=10)
d = (df.forward - df.unhedged) * USD / 1e6
ax[1].bar(d.index, d.values, width=24, color=np.where(d > 0, RED, GREEN))
ax[1].axhline(0, color="#333", lw=.8); ax[1].set_ylabel("Forward minus unhedged, R million per $1m")
ax[1].set_title("Months when the forward cost more (red) or less (green)", fontsize=10)
plt.tight_layout(); plt.savefig(IMG / "fx-hedge.png", dpi=130)
print(json.dumps({k: out[k] for k in ("n", "period", "spot_now", "us_bill_now", "vol_now", "avg_option_premium_pct", "rand_move_mean_pct", "rand_move_sd_pct")}, indent=1))
for s in S: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in res[s].items()})
print(json.dumps(sens, indent=1)); print(json.dumps(per, indent=1))
