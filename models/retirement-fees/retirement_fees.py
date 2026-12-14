"""How much do annual fees cost a retirement saver over 30 years? A projection with HYPOTHETICAL inputs.

Nothing here is a forecast or a real fund. Assumptions (all set below): a 30-year-old saves R3,000 a month, rising 6% a year, to age 65;
the underlying investments earn 10% a year before costs; inflation is 5% a year. Costs are total annual charges taken as a share of assets
(advice, administration and investment management together). Results are shown in today's rand.
Run:  python retirement_fees.py      Needs: numpy pandas matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
IMG = HERE.parent.parent / "images"
START_AGE, END_AGE = 30, 65
MONTHLY, ESCALATION = 3000.0, 0.06      # first-year monthly contribution, annual increase
GROSS, INFL = 0.10, 0.05
FEES = [0.005, 0.010, 0.015, 0.020, 0.025]
DRAW = 0.04                              # rule-of-thumb sustainable annual withdrawal rate (assumption)

def project(fee, gross=GROSS):
    r = (1 + gross) * (1 - fee) ** 1 - 1                      # net annual growth after costs
    rm = (1 + r) ** (1 / 12) - 1
    bal, paid, path = 0.0, 0.0, [0.0]
    for y in range(END_AGE - START_AGE):
        c = MONTHLY * (1 + ESCALATION) ** y
        for _ in range(12): bal = bal * (1 + rm) + c; paid += c
        path.append(bal)
    real = np.array(path) / (1 + INFL) ** np.arange(len(path))
    return dict(nominal=float(bal), real=float(real[-1]), paid_nominal=float(paid),
                paid_real=float(sum(MONTHLY * (1 + ESCALATION) ** y * 12 / (1 + INFL) ** (y + .5) for y in range(END_AGE - START_AGE))), path_real=real.tolist())

out = {f"{f*100:.1f}%": project(f) for f in FEES}
zero = project(0.0)
base = out["0.5%"]
for k, v in out.items():
    v["lost_vs_half_percent_real"] = base["real"] - v["real"]
    v["share_lost_vs_half_percent"] = 1 - v["real"] / base["real"]
    v["income_real_annual"] = v["real"] * DRAW; v["income_real_monthly"] = v["real"] * DRAW / 12
    v["real_growth_multiple_of_contributions"] = v["real"] / v["paid_real"]
# sensitivity: gap between 2.0% and 1.0% for different gross returns
sens = {f"{g*100:.0f}%": dict(low=project(.01, g)["real"], high=project(.02, g)["real"], gap=project(.01, g)["real"] - project(.02, g)["real"],
                               gap_pct=1 - project(.02, g)["real"] / project(.01, g)["real"]) for g in (.08, .10, .12)}
res = dict(assumptions=dict(start_age=START_AGE, end_age=END_AGE, monthly=MONTHLY, escalation=ESCALATION, gross=GROSS, inflation=INFL, drawdown=DRAW),
           no_fee_real=zero["real"], scenarios={k: {a: b for a, b in v.items() if a != "path_real"} for k, v in out.items()}, sensitivity=sens)
json.dump(res, open(HERE / "results.json", "w"), indent=1)

NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.0))
cols = [GREEN, "#6d8f84", GOLD, "#c97b3a", RED]
ages = np.arange(START_AGE, END_AGE + 1)
for (k, v), c in zip(out.items(), cols): ax[0].plot(ages, np.array(v["path_real"]) / 1e6, color=c, lw=1.8, label=f"{k} a year")
ax[0].set_xlabel("Age"); ax[0].set_ylabel("Balance in today's rand, millions"); ax[0].legend(frameon=False, fontsize=8, title="Total annual fee", title_fontsize=8); ax[0].set_title("Same savings, different fees", fontsize=10)
vals = [v["real"] / 1e6 for v in out.values()]
ax[1].bar(list(out), vals, color=cols)
for i, v in enumerate(vals): ax[1].text(i, v + .06, f"R{v:.1f}m", ha="center", fontsize=8.5)
ax[1].set_xlabel("Total annual fee"); ax[1].set_ylabel("Balance at 65, today's rand, millions"); ax[1].set_ylim(0, max(vals) * 1.12); ax[1].set_title("Balance at 65", fontsize=10)
plt.tight_layout(); plt.savefig(IMG / "retirement-fees.png", dpi=130)
for k, v in res["scenarios"].items(): print(k, {a: round(b, 3) for a, b in v.items()})
print(sens, zero["real"])
