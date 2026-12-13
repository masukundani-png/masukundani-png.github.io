"""Government bond yield curve and interest-rate shock analysis.

Input: data/zar_curve.csv (tenor in years, yield in %). THE SHIPPED CURVE IS ILLUSTRATIVE: only the 10-year level
is tied to a published figure. Replace the CSV with real South African government bond yields and rerun to
regenerate results.json and the charts. Run:  python bond_curve.py     Needs: numpy pandas scipy matplotlib
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import least_squares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
IMG = HERE.parent.parent / "images"
FACE = 1_000_000_000                      # hypothetical R1 billion portfolio
HOLD = {2: .30, 5: .30, 10: .25, 20: .15} # weights by bond maturity (an assumption)
curve = pd.read_csv(HERE / "data" / "zar_curve.csv")
T, Y = curve.tenor_years.values.astype(float), curve.yield_pct.values / 100

# ---------- Nelson-Siegel fit ----------
def ns(t, b0, b1, b2, lam):
    x = t / lam; f = (1 - np.exp(-x)) / x
    return b0 + b1 * f + b2 * (f - np.exp(-x))
def fit():
    best = None
    for lam in np.linspace(0.5, 10, 77):                       # grid over the decay parameter, OLS for the betas
        x = T / lam; f = (1 - np.exp(-x)) / x
        X = np.c_[np.ones_like(T), f, f - np.exp(-x)]
        b, *_ = np.linalg.lstsq(X, Y, rcond=None); sse = np.sum((X @ b - Y) ** 2)
        if best is None or sse < best[0]: best = (sse, *b, lam)
    return best[1:]
b0, b1, b2, lam = fit()
resid_bp = (ns(T, b0, b1, b2, lam) - Y) * 1e4
curve["fitted_pct"] = ns(T, b0, b1, b2, lam) * 100; curve["error_bp"] = resid_bp

# ---------- bond maths (semi-annual coupons, priced off the yield for their maturity) ----------
def price(c, y, n):                         # per 100 face, n years, annual coupon rate c, yield y (both bond-equivalent)
    k = np.arange(1, int(n * 2) + 1); return np.sum(100 * c / 2 / (1 + y / 2) ** k) + 100 / (1 + y / 2) ** (2 * n)
def risk(c, y, n):
    p0 = price(c, y, n); h = 1e-5
    up, dn = price(c, y + h, n), price(c, y - h, n)
    dur = -(up - dn) / (2 * h) / p0; conv = (up + dn - 2 * p0) / h ** 2 / p0
    return p0, dur, conv
ytm = {n: float(np.interp(n, T, Y)) for n in HOLD}          # read each bond's yield from the curve
bonds = {}
for n, w in HOLD.items():
    c = ytm[n]; p0, d, cv = risk(c, ytm[n], n)               # coupon set at par
    bonds[n] = dict(weight=w, yield_=ytm[n], coupon=c, price=p0, mod_duration=d, convexity=cv, market_value=FACE * w, dv01=FACE * w * d * 1e-4)
pf_dur = sum(b["weight"] * b["mod_duration"] for b in bonds.values())
pf_conv = sum(b["weight"] * b["convexity"] for b in bonds.values())
pf_dv01 = sum(b["dv01"] for b in bonds.values())
pf_yield = sum(b["weight"] * b["yield_"] for b in bonds.values())

# ---------- scenarios: change in yield (bp) by maturity ----------
def sh(f): return {n: f(n) for n in HOLD}
SCEN = {
 "Parallel +200bp": sh(lambda n: 200), "Parallel +100bp": sh(lambda n: 100), "Parallel -100bp": sh(lambda n: -100), "Parallel -200bp": sh(lambda n: -200),
 "Steepener (2y -100bp, 20y +100bp)": sh(lambda n: -100 + 200 * (n - 2) / 18),
 "Flattener (2y +100bp, 20y -100bp)": sh(lambda n: 100 - 200 * (n - 2) / 18),
 "Short-end shock (2y +200bp, fading to 0 at 10y)": sh(lambda n: max(0, 200 * (1 - (n - 2) / 8)) if n <= 10 else 0),
}
out = {}
for name, s in SCEN.items():
    full = dur_only = dur_conv = 0.0; byb = {}
    for n, b in bonds.items():
        dy = s[n] / 1e4; p1 = price(b["coupon"], b["yield_"] + dy, n)
        exact = FACE * b["weight"] * (p1 / b["price"] - 1)
        d1 = FACE * b["weight"] * (-b["mod_duration"] * dy); d2 = FACE * b["weight"] * (-b["mod_duration"] * dy + .5 * b["convexity"] * dy ** 2)
        full += exact; dur_only += d1; dur_conv += d2; byb[str(n)] = exact
    out[name] = dict(pnl=full, pnl_pct=full / FACE, duration_only=dur_only, duration_convexity=dur_conv, by_bond=byb,
                     err_dur_bp=(dur_only - full) / FACE * 1e4, err_dc_bp=(dur_conv - full) / FACE * 1e4)
res = dict(fit=dict(b0=b0, b1=b1, b2=b2, lam=lam, max_abs_error_bp=float(np.abs(resid_bp).max())),
           curve=curve.to_dict("records"), bonds={str(k): v for k, v in bonds.items()},
           portfolio=dict(face=FACE, yield_=pf_yield, duration=pf_dur, convexity=pf_conv, dv01=pf_dv01), scenarios=out,
           slope_10y_2y_bp=float((np.interp(10, T, Y) - np.interp(2, T, Y)) * 1e4), slope_30y_2y_bp=float((np.interp(30, T, Y) - np.interp(2, T, Y)) * 1e4))
json.dump(res, open(HERE / "results.json", "w"), indent=1, default=float)

IMG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
NAVY, GOLD, GREEN, RED, GREY = "#0F1B2D", "#9A7430", "#2C5A4A", "#B23A2E", "#AEB6C2"
fig, ax = plt.subplots(1, 2, figsize=(9.8, 4))
tt = np.linspace(1, 30, 120)
ax[0].plot(tt, ns(tt, b0, b1, b2, lam) * 100, color=NAVY, lw=2, label="Nelson-Siegel fit")
ax[0].scatter(T, Y * 100, color=GOLD, zorder=3, label="Input yields (illustrative)")
for nm, s, c in (("+200bp", SCEN["Parallel +200bp"], RED), ("Steepener", SCEN["Steepener (2y -100bp, 20y +100bp)"], GREEN)):
    ax[0].plot([n for n in HOLD], [ytm[n] * 100 + s[n] / 100 for n in HOLD], "--o", color=c, ms=4, lw=1.2, label=f"Bond yields after {nm}")
ax[0].set_xlabel("Maturity (years)"); ax[0].set_ylabel("Yield (%)"); ax[0].set_title("Yield curve and two shocks", fontsize=10); ax[0].legend(frameon=False, fontsize=8, loc="lower right")
names = list(out); vals = [out[k]["pnl"] / 1e6 for k in names]
short = ["+200bp", "+100bp", "-100bp", "-200bp", "Steepener", "Flattener", "Short-end"]
ax[1].bar(short, vals, color=[RED if v < 0 else GREEN for v in vals])
for i, v in enumerate(vals): ax[1].text(i, v + (8 if v >= 0 else -22), f"{v:,.0f}", ha="center", fontsize=8)
ax[1].set_ylim(min(vals)-30, max(vals)+22)
ax[1].axhline(0, color="#333", lw=.8); ax[1].set_ylabel("Gain or loss, R million"); ax[1].set_title("R1 billion portfolio, one-off repricing", fontsize=10)
plt.setp(ax[1].get_xticklabels(), rotation=30, ha="right"); plt.tight_layout(); plt.savefig(IMG / "bond-curve.png", dpi=130)
print(json.dumps(res["fit"], indent=1)); print(curve.round(3).to_string())
print({k: round(v, 3) for k, v in res["portfolio"].items()})
for n, b in bonds.items(): print(n, {k: round(v, 4) for k, v in b.items()})
for k, v in out.items(): print(f"{k:50} pnl R{v['pnl']/1e6:8.1f}m {v['pnl_pct']*100:6.2f}%  dur-only err {v['err_dur_bp']:6.1f}bp  dur+conv err {v['err_dc_bp']:5.1f}bp")
