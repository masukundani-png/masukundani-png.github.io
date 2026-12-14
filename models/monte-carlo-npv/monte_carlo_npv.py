"""Monte Carlo NPV of a HYPOTHETICAL R120 million cold-storage warehouse: how likely is it to lose money?

Every input below is invented to demonstrate the method; none comes from a real project. Monthly cash flows, 20,000 simulations
(seeded, so results repeat). Uncertain inputs: construction cost overrun, delay to opening, steady-state revenue, margin.
Run:  python monte_carlo_npv.py      Needs: numpy pandas matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
IMG = HERE.parent.parent / "images"
rng = np.random.default_rng(2026)
N = 20_000
# ---- hypothetical inputs ----
CAPEX = 120.0                       # R million, budget
OVERRUN = (-0.05, 0.10, 0.40)       # triangular: lowest, most likely, highest (share of budget)
DELAY = ([0, 3, 6, 12], [.40, .25, .20, .15])    # months of delay to opening, probabilities
DELAY_COST = 0.8                    # R million per month of delay (holding costs, financing)
REV_MEDIAN, REV_SIGMA = 62.0, 0.20  # steady-state annual revenue, R million (lognormal)
MARGIN = (0.40, 0.05, 0.25, 0.55)   # EBITDA margin: mean, sd, floor, cap
RAMP = 24                           # months to climb from 40% to 100% of steady-state revenue
GROWTH = 0.05                       # yearly growth in revenue (inflation)
OPS_MONTHS, BUILD = 144, 12         # 12 years of operation after 12 months of construction
SUSTAIN = 0.02                      # sustaining capex, share of revenue
TAX, LIFE = 0.27, 15                # tax rate; straight-line depreciation years
RATE = 0.12                         # nominal discount rate (assumption)

def npv(overrun, delay, rev, margin):
    n = len(overrun); T = BUILD + 36 + OPS_MONTHS
    m = np.arange(T)
    start = BUILD + delay[:, None]                                  # opening month per run
    capex = CAPEX * (1 + overrun)
    cf = np.zeros((n, T))
    cf -= np.where(m[None, :] < start, (capex / (BUILD + delay))[:, None], 0)           # capex spread over construction
    cf[np.arange(n), 0] -= delay * DELAY_COST                       # holding costs of delay, taken up front for simplicity
    k = m[None, :] - start                                          # months since opening
    live = (k >= 0) & (k < OPS_MONTHS)
    ramp = np.clip(.4 + .6 * k / RAMP, .4, 1)
    revenue = rev[:, None] / 12 * ramp * (1 + GROWTH) ** (np.maximum(k, 0) / 12) * live
    ebitda = revenue * margin[:, None]
    dep = np.where(live, (capex / LIFE / 12)[:, None], 0)
    tax = np.maximum(ebitda - dep, 0) * TAX
    cf += ebitda - tax - revenue * SUSTAIN
    disc = (1 + RATE) ** (-m / 12)
    return (cf * disc[None, :]).sum(axis=1)

ov = rng.triangular(OVERRUN[0], OVERRUN[1], OVERRUN[2], N)
dl = rng.choice(DELAY[0], N, p=DELAY[1])
rv = REV_MEDIAN * np.exp(REV_SIGMA * rng.standard_normal(N))
mg = np.clip(rng.normal(MARGIN[0], MARGIN[1], N), MARGIN[2], MARGIN[3])
v = npv(ov, dl, rv, mg)
base = float(npv(np.array([0.0]), np.array([0]), np.array([REV_MEDIAN]), np.array([MARGIN[0]]))[0])
# what if the budget holds and nothing is late?
v_nodelay = npv(np.zeros(N), np.zeros(N, dtype=int), rv, mg)
v_capped = npv(np.minimum(ov, .10), np.zeros(N, dtype=int), rv, mg)
inp = pd.DataFrame(dict(overrun=ov, delay=dl, revenue=rv, margin=mg, npv=v))
rank = inp.corr(method="spearman")["npv"].drop("npv")
q = np.percentile(v, [5, 10, 25, 50, 75, 90, 95])
res = dict(n=N, base_npv=base, mean=float(v.mean()), median=float(np.median(v)), p_loss=float((v < 0).mean()), p5=float(q[0]), p10=float(q[1]), p25=float(q[2]),
           p75=float(q[4]), p90=float(q[5]), p95=float(q[6]), expected_shortfall_5=float(v[v <= q[0]].mean()), worst=float(v.min()),
           p_loss_no_overrun_or_delay=float((v_nodelay < 0).mean()), p_loss_overrun_capped_10_no_delay=float((v_capped < 0).mean()),
           rank_corr={k: float(x) for k, x in rank.items()}, mean_overrun=float(ov.mean()), mean_delay=float(dl.mean()), p_delay=float((dl > 0).mean()),
           assumptions=dict(capex=CAPEX, overrun=OVERRUN, delay=DELAY, delay_cost=DELAY_COST, rev_median=REV_MEDIAN, rev_sigma=REV_SIGMA, margin=MARGIN,
                            ramp_months=RAMP, growth=GROWTH, ops_months=OPS_MONTHS, build_months=BUILD, sustain=SUSTAIN, tax=TAX, dep_years=LIFE, rate=RATE),
           breakeven_revenue=None)
# revenue at which the base-case NPV is zero (other inputs at their base values)
lo, hi = 10.0, 120.0
for _ in range(40):
    mid = (lo + hi) / 2
    if npv(np.array([0.0]), np.array([0]), np.array([mid]), np.array([MARGIN[0]]))[0] > 0: hi = mid
    else: lo = mid
res["breakeven_revenue"] = (lo + hi) / 2
json.dump(res, open(HERE / "results.json", "w"), indent=1)

NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.0))
bins = np.linspace(np.percentile(v, .5), np.percentile(v, 99.5), 55)
h, e = np.histogram(v, bins=bins); c = (e[:-1] + e[1:]) / 2
ax[0].bar(c, h / N * 100, width=(e[1] - e[0]) * .92, color=[RED if x < 0 else GREEN for x in c])
ax[0].axvline(base, color=NAVY, ls="--", lw=1); ax[0].text(base, ax[0].get_ylim()[1] * .95, " base case", fontsize=8, color=NAVY, va="top")
ax[0].set_xlabel("Project NPV, R million"); ax[0].set_ylabel("Share of simulations (%)"); ax[0].set_title(f"NPV is negative in {res['p_loss']*100:.0f}% of runs", fontsize=10)
lab = {"revenue": "Steady-state revenue", "margin": "EBITDA margin", "overrun": "Construction overrun", "delay": "Delay to opening"}
r = rank.reindex(["revenue", "margin", "overrun", "delay"])
ax[1].barh([lab[k] for k in r.index], r.values, color=[GREEN if x > 0 else RED for x in r.values]); ax[1].invert_yaxis(); ax[1].axvline(0, color="#333", lw=.8)
ax[1].set_xlabel("Rank correlation with NPV (-1 to +1)"); ax[1].set_title("What moves the answer", fontsize=10)
plt.tight_layout(); plt.savefig(IMG / "monte-carlo-npv.png", dpi=130)
print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in res.items() if k not in ("assumptions", "rank_corr")}); print(res["rank_corr"])
