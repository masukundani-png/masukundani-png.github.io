"""Does buying last year's winners beat the market on the JSE? A monthly momentum back-test, 2016 to 2026.

Data: Yahoo Finance daily dividend-adjusted closes for 48 JSE shares with long histories (saved to data/, not committed), and the
Satrix 40 ETF (STX40) as a tradable stand-in for the JSE Top 40.
Signal at each month-end: return over the previous 12 months, skipping the most recent month (12-1 momentum).
Portfolios (equal weight, rebalanced monthly, held for the next month): top 10 (winners), bottom 10 (losers), and all 48 (benchmark).
Cost: 0.25% of every rand traded (assumption). IMPORTANT BIAS: the 48 shares are ones still listed and large today, chosen with hindsight.
Run:  python momentum.py     Needs: numpy pandas matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
import sys; sys.path.insert(0, str(HERE.parent)); from fetch_yahoo import ensure; ensure("momentum")      # downloads missing raw data from Yahoo Finance
IMG = HERE.parent.parent / "images"
COST, N, LOOK, SKIP = 0.0025, 10, 12, 1
files = sorted((HERE / "data").glob("yahoo_px_*.JO.json"))

def px(f):
    j = json.load(open(f))
    s = pd.Series(j["indicators"]["adjclose"][0]["adjclose"], index=pd.to_datetime(j["timestamp"], unit="s").normalize()).dropna()
    s = s[~s.index.duplicated(keep="last")]
    s = s[s.index < pd.Timestamp.now().normalize()]
    r = np.log(s).diff()
    spike = (r.abs() > .35) & ((r + r.shift(-1)).abs() < .1)             # a bad print: huge move that reverses next day
    return s.mask(spike | spike.shift(-1, fill_value=False)).ffill(), int(spike.sum())

P, fixes, bench = {}, 0, None
for f in files:
    t = f.name.split("_")[2].replace(".JO.json", "")
    s, n = px(f); fixes += n
    if t == "STX40": bench = s
    elif s.notna().sum() >= 2500: P[t] = s
prices = pd.DataFrame(P).resample("ME").last()
bm = bench.resample("ME").last()
if prices.index[-1] > pd.Timestamp.now().normalize(): prices, bm = prices.iloc[:-1], bm.iloc[:-1]      # drop the unfinished month
ret = prices.pct_change()
mom = prices.shift(SKIP) / prices.shift(LOOK) - 1                              # 12-1: return from 12 months ago to 1 month ago
start = mom.dropna(how="all").index[0]

def run(side):
    w_prev = pd.Series(0.0, index=prices.columns); out, turn = [], []
    for i in range(len(prices) - 1):
        d, nxt = prices.index[i], prices.index[i + 1]
        if d < start: continue
        m = mom.loc[d].dropna()
        if side == "all": sel = m.index
        elif side == "top": sel = m.nlargest(N).index
        else: sel = m.nsmallest(N).index
        w = pd.Series(0.0, index=prices.columns); w[sel] = 1 / len(sel)
        # drift the old weights through last month to compare with new target
        drift = w_prev * (1 + ret.loc[d].fillna(0)); drift = drift / drift.sum() if drift.sum() > 0 else drift
        tr = (w - drift).abs().sum(); turn.append(tr)
        r = (w * ret.loc[nxt].fillna(0)).sum() - tr * COST
        out.append((nxt, r)); w_prev = w
    return pd.Series(dict(out)), float(np.mean(turn))

top, t_top = run("top"); bot, t_bot = run("bot"); ew, t_ew = run("all")
b = bm.pct_change().reindex(top.index)
def stats(r, turn=None):
    g = (1 + r).cumprod(); yrs = len(r) / 12
    return dict(ann_return=float(g.iloc[-1] ** (1 / yrs) - 1), vol=float(r.std() * np.sqrt(12)), ret_per_risk=float((g.iloc[-1] ** (1 / yrs) - 1) / (r.std() * np.sqrt(12))),
                max_drawdown=float((g / g.cummax() - 1).min()), growth=float(g.iloc[-1]), turnover_pct=None if turn is None else float(turn * 100), months=len(r))
S = {"Winners (top 10)": stats(top, t_top), "Losers (bottom 10)": stats(bot, t_bot), "All 48 shares, equal weight": stats(ew, t_ew), "Satrix 40 ETF": stats(b.dropna())}
yr = pd.DataFrame({"top": top, "ew": ew, "bot": bot, "b": b}).groupby(lambda d: d.year).apply(lambda x: (1 + x).prod() - 1)
yr["excess"] = yr.top - yr.ew
half = len(top) // 2
halves = {"first half": [str(top.index[0].date()), str(top.index[half - 1].date())], "second half": [str(top.index[half].date()), str(top.index[-1].date())]}
sh = {}
for nm, sl in (("first half", slice(0, half)), ("second half", slice(half, None))):
    sh[nm] = dict(winners=stats(top.iloc[sl])["ann_return"], ew=stats(ew.iloc[sl])["ann_return"], losers=stats(bot.iloc[sl])["ann_return"])
best = int(yr.top.idxmax()); keep = lambda r_: r_[[d.year != best for d in r_.index]]
xb = dict(year=best, winners=stats(keep(top))["ann_return"], ew=stats(keep(ew))["ann_return"], satrix=stats(keep(b.dropna()))["ann_return"])
res = dict(excluding_best_year=xb, universe=len(prices.columns), first_signal=str(start.date()), first_return=str(top.index[0].date()), last_return=str(top.index[-1].date()),
           cost=COST, n=N, bad_prints_fixed=fixes, strategies=S, yearly=yr.round(4).reset_index().rename(columns={"index": "year"}).to_dict("records"),
           years_winners_beat_ew=int((yr.excess > 0).sum()), years=len(yr), halves=halves, half_returns=sh,
           worst_month_winners=float(top.min()), worst_month_date=str(top.idxmin().date()))
json.dump(res, open(HERE / "results.json", "w"), indent=1, default=float)

NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
for r, c, l in ((top, GREEN, "Winners (top 10)"), (ew, NAVY, "All 48, equal weight"), (b.dropna(), GOLD, "Satrix 40"), (bot, RED, "Losers (bottom 10)")):
    ax[0].plot((1 + r).cumprod().index, (1 + r).cumprod().values, color=c, label=l, lw=1.6)
ax[0].set_yscale("log"); ax[0].set_yticks([1, 2, 3, 5]); ax[0].set_yticklabels(["R1", "R2", "R3", "R5"]); ax[0].minorticks_off(); ax[0].set_ylabel("Growth of R1 after costs (log scale)"); ax[0].legend(frameon=False, fontsize=8); ax[0].set_title("Growth of R1", fontsize=10)
ax[1].bar(yr.index, yr.excess * 100, color=np.where(yr.excess > 0, GREEN, RED)); ax[1].axhline(0, color="#333", lw=.8)
ax[1].set_ylabel("Winners minus equal-weight benchmark, % points"); ax[1].set_title("Calendar-year gap: when momentum helped", fontsize=10)
plt.tight_layout(); plt.savefig(IMG / "momentum.png", dpi=130)
print(res["universe"], res["first_signal"], res["first_return"], res["last_return"], fixes)
for k, v in S.items(): print(k, {a: (round(x, 3) if isinstance(x, float) else x) for a, x in v.items()})
print(yr.round(3).to_string()); print(sh, res["worst_month_winners"], res["worst_month_date"])
