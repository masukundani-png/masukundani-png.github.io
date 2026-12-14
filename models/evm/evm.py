"""Earned value management for a portfolio of six HYPOTHETICAL projects, status date: end of month 8 of each plan.

Every project, budget, percent complete and actual cost in data/projects.csv is invented for illustration; none is a
real project of mine or anyone else's. The planned value uses a standard S-curve (smoothstep) of the planned duration.
  PV = budget x S(8 / planned months)     EV = budget x percent complete     AC = actual cost to date
  CPI = EV / AC     SPI = EV / PV     EAC = budget / CPI (trend continues)
  EAC (pessimistic) = AC + (budget - EV) / (CPI x SPI)     TCPI = (budget - EV) / (budget - AC)
Run:  python evm.py      Needs: numpy pandas matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
IMG = HERE.parent.parent / "images"
STATUS_MONTH = 8
d = pd.read_csv(HERE / "data" / "projects.csv")
x = STATUS_MONTH / d.planned_months
d["planned_pct"] = 3 * x**2 - 2 * x**3
d["PV"] = d.budget_rm * d.planned_pct
d["EV"] = d.budget_rm * d.percent_complete
d["AC"] = d.actual_cost_rm
d["CV"] = d.EV - d.AC; d["SV"] = d.EV - d.PV
d["CPI"] = d.EV / d.AC; d["SPI"] = d.EV / d.PV
d["EAC"] = d.budget_rm / d.CPI
d["EAC_pessimistic"] = d.AC + (d.budget_rm - d.EV) / (d.CPI * d.SPI)
d["VAC"] = d.budget_rm - d.EAC
d["TCPI"] = (d.budget_rm - d.EV) / (d.budget_rm - d.AC)
def status(r):
    c = "on or under budget" if r.CPI >= 0.95 else "over budget"
    s = "on schedule" if r.SPI >= 0.95 else "behind schedule"
    return f"{s}, {c}"
d["status"] = d.apply(status, axis=1)
tot = dict(budget=d.budget_rm.sum(), PV=d.PV.sum(), EV=d.EV.sum(), AC=d.AC.sum())
tot.update(CPI=tot["EV"] / tot["AC"], SPI=tot["EV"] / tot["PV"], EAC=d.EAC.sum(), EAC_pessimistic=d.EAC_pessimistic.sum())
tot["VAC"] = tot["budget"] - tot["EAC"]
json.dump(dict(status_month=STATUS_MONTH, projects=d.round(4).to_dict("records"), portfolio=tot), open(HERE / "results.json", "w"), indent=1, default=float)

NAVY, GOLD, GREEN, RED = "#0F1B2D", "#A67C2E", "#2C5A4A", "#B23A2E"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw=dict(width_ratios=[1, 1.05]))
a = ax[0]
a.set_xlim(0.65, 1.15); a.set_ylim(0.65, 1.15)
a.axhspan(1, 1.15, xmin=(1 - .65) / .5, xmax=1, color="#e3eee9", zorder=0)
a.axvline(1, color="#333", lw=.8); a.axhline(1, color="#333", lw=.8)
for _, r in d.iterrows():
    c = GREEN if r.CPI >= .95 and r.SPI >= .95 else (RED if r.CPI < .95 and r.SPI < .95 else GOLD)
    a.scatter(r.SPI, r.CPI, s=r.budget_rm * 9, color=c, alpha=.85, edgecolor="white", zorder=3)
    off = {"Road resurfacing": (-4, -36), "Solar installation": (0, 20)}.get(r.project, (0, 12 + r.budget_rm ** .5 * 1.6))
    a.annotate(r.project, (r.SPI, r.CPI), xytext=off, textcoords="offset points", ha="center", fontsize=8, arrowprops=dict(arrowstyle="-", color="#777", lw=.6, shrinkA=0, shrinkB=6) if r.project in ("Road resurfacing", "Solar installation") else None)
a.set_xlabel("Schedule performance index (SPI), above 1 is ahead"); a.set_ylabel("Cost performance index (CPI), above 1 is under budget")
a.set_title("Where each project stands (bubble size is budget)", fontsize=10)
b = ax[1]
o = d.sort_values("VAC"); y = np.arange(len(o))
b.barh(y + .18, o.budget_rm, height=.34, color="#9fb0c3", label="Budget")
b.barh(y - .18, o.EAC, height=.34, color=[RED if v < 0 else GREEN for v in o.VAC], label="Forecast at completion (EAC)")
for i, (_, r) in enumerate(o.iterrows()): b.text(max(r.EAC, r.budget_rm) + 1, i, f"{r.VAC:+.1f}", va="center", fontsize=8)
b.set_yticks(y); b.set_yticklabels(o.project); b.set_xlabel("R million"); b.set_xlim(0, 75)
b.set_title("Forecast cost against budget (R million over or under)", fontsize=10); b.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.16), ncol=2, fontsize=8)
plt.tight_layout(); plt.savefig(IMG / "evm-portfolio.png", dpi=130)
pd.set_option("display.width", 220)
print(d[["project", "budget_rm", "PV", "EV", "AC", "CPI", "SPI", "EAC", "EAC_pessimistic", "VAC", "TCPI", "status"]].round(2).to_string())
print({k: round(v, 2) for k, v in tot.items()})
