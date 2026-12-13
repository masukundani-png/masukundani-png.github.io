"""Draws images/procurement-cost.png from the recalculated workbook."""
import openpyxl, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = openpyxl.load_workbook("Procurement_Buy_vs_Lease_Model.xlsx", data_only=True)["Model"]
g = lambda r: -M.cell(r, 8).value / 1e6
resale = M.cell(9, 8).value / 1e6
cats = ["Purchase or lease charges", "Logistics and imaging", "Support and repair", "Lost devices", "Disposal or return"]
buy = [g(5), g(6), g(7), g(8), g(10)]
lease = [g(13), g(14), g(16) * 0 + g(15), g(15) * 0 + 0, g(16)]
lease = [g(13), g(14), 0, g(15), g(16)]
cols = ["#0F1B2D", "#7A8597", "#9A7430", "#AEB6C2", "#D9D2C0"]
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(9, 3.4))
for y, vals in ((1, buy), (0, lease)):
    x = 0
    for v, c in zip(vals, cols):
        ax.barh(y, v, left=x, color=c, height=.55); x += v
ax.text(sum(buy) + .25, 1, f"R{sum(buy):.1f}m gross, less R{resale:.1f}m resale\n= R{sum(buy) - resale:.1f}m net", va="center", fontsize=9)
ax.text(sum(lease) + .25, 0, f"R{sum(lease):.1f}m net", va="center", fontsize=9)
ax.set_yticks([0, 1]); ax.set_yticklabels(["Lease", "Buy"]); ax.set_xlim(0, 21)
ax.set_xlabel("Present value of cost, R million (1,000 devices, 4 years, 11% discount rate)")
ax.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in cols], cats, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.5, -.28), fontsize=8)
plt.tight_layout(); plt.savefig("../../images/procurement-cost.png", dpi=130)
