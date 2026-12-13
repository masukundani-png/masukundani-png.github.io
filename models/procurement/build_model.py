"""Builds Procurement_Buy_vs_Lease_Model.xlsx with live formulas, then check_model.py verifies it.
Every input is an illustrative assumption, not a quote or programme data."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

wb = Workbook()
NAVY = "0F1B2D"
hdr = Font(bold=True, color="FFFFFF"); hfill = PatternFill("solid", fgColor=NAVY)
inp = PatternFill("solid", fgColor="FFF4D6"); blue = Font(color="1F4E9E")
bold = Font(bold=True); thin = Side(style="thin", color="CCCCCC")
def head(ws, row, vals):
    for i, v in enumerate(vals, 1):
        c = ws.cell(row, i, v); c.font = hdr; c.fill = hfill; c.alignment = Alignment(horizontal="center", wrap_text=True)

# ---------------- Inputs ----------------
ws = wb.active; ws.title = "Inputs"
ws["A1"] = "Buy versus lease: laptop fleet. Inputs"; ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = "Yellow cells are illustrative assumptions, not quotes or programme data. Change them and every sheet updates. Prices in rand, excluding VAT."
rows = [
 ("Devices in the fleet", 1000, "devices", "N"),
 ("Years in service (term)", 4, "years", "T"),
 ("Discount rate", 0.11, "per year", "r"),
 ("Purchase price per device", 12500, "R", "P"),
 ("Logistics and imaging, one-off (either option)", 350, "R per device", "LOG"),
 ("Resale value at end of term (buy)", 0.15, "% of purchase price", "RES"),
 ("Disposal or return cost at end of term (either option)", 60, "R per device", "DISP"),
 ("Loss and theft rate", 0.02, "% of fleet per year", "LOSS"),
 ("Lease charge per device per month (all-in)", 420, "R per month", "LEASE"),
 ("Cost to replace a lost leased device", 2500, "R per device", "LOSTL"),
]
head(ws, 4, ["Input", "Value", "Unit", "Name"])
names = {}
for i, (lab, val, unit, nm) in enumerate(rows, 5):
    ws.cell(i, 1, lab); c = ws.cell(i, 2, val); c.fill = inp; c.font = blue
    ws.cell(i, 3, unit); ws.cell(i, 4, nm); names[nm] = f"Inputs!$B${i}"
    if unit.startswith("%") or nm == "r": c.number_format = "0.0%"
    elif "R" in unit: c.number_format = '#,##0'
ws["A17"] = "Support and repair cost under buy, % of purchase price"; ws["A17"].font = bold
head(ws, 18, ["Year", "Support and repair, % of price", "", ""])
sup = [0.01, 0.03, 0.05, 0.06]
for t in range(1, 5):
    ws.cell(18 + t, 1, t); c = ws.cell(18 + t, 2, sup[t - 1]); c.fill = inp; c.font = blue; c.number_format = "0.0%"
ws["A24"] = "Leasing includes warranty, support and repair, so it carries no separate support line. Cash flows fall at year end; the purchase and logistics are paid at year 0."
ws["A25"] = "The model supports a term of up to 4 years. Years beyond the term are ignored."
ws.column_dimensions["A"].width = 58; ws.column_dimensions["B"].width = 16; ws.column_dimensions["C"].width = 22; ws.column_dimensions["D"].width = 9
N, T, r, P, LOG, RES, DISP, LOSS, LEASE, LOSTL = (names[k] for k in ("N","T","r","P","LOG","RES","DISP","LOSS","LEASE","LOSTL"))

# ---------------- Model ----------------
m = wb.create_sheet("Model")
m["A1"] = "Cost by year (rand, whole fleet)"; m["A1"].font = Font(bold=True, size=14)
head(m, 3, ["Line", 0, 1, 2, 3, 4, "Total (nominal)", "Present value"])
def yrs(row):  # active-year flag in row 'row'? we use column header years directly
    pass
cols = {0: "B", 1: "C", 2: "D", 3: "E", 4: "F"}
lines = [
 ("BUY", None), ("Purchase", "buy_purchase"), ("Logistics and imaging", "buy_log"), ("Support and repair", "buy_sup"),
 ("Replace lost devices", "buy_loss"), ("Resale value (inflow)", "buy_res"), ("Disposal", "buy_disp"), ("Total buy", "buy_tot"),
 ("LEASE", None), ("Lease charges", "ls_pay"), ("Logistics and imaging", "ls_log"), ("Lost device charges", "ls_loss"),
 ("Return cost", "ls_disp"), ("Total lease", "ls_tot"),
]
rowof = {}
rr = 4
for lab, key in lines:
    m.cell(rr, 1, lab)
    if key is None: m.cell(rr, 1).font = bold
    else: rowof[key] = rr
    rr += 1
def f(key, t):
    c = cols[t]; yr = f"{c}$3"
    a = f"({yr}>=1)*({yr}<={T})"       # inside the term
    z = f"({yr}={T})"                  # final year
    return {
     "buy_purchase": f"=-({yr}=0)*{N}*{P}",
     "buy_log":      f"=-({yr}=0)*{N}*{LOG}",
     "buy_sup":      f"=-{a}*{N}*{P}*IF({yr}>=1,INDEX(Inputs!$B$19:$B$22,MAX(1,{yr})),0)",
     "buy_loss":     f"=-{a}*{N}*{LOSS}*{P}",
     "buy_res":      f"={z}*{N}*{P}*{RES}",
     "buy_disp":     f"=-{z}*{N}*{DISP}",
     "buy_tot":      f"=SUM({c}{rowof['buy_purchase']}:{c}{rowof['buy_disp']})",
     "ls_pay":       f"=-{a}*{N}*{LEASE}*12",
     "ls_log":       f"=-({yr}=0)*{N}*{LOG}",
     "ls_loss":      f"=-{a}*{N}*{LOSS}*{LOSTL}",
     "ls_disp":      f"=-{z}*{N}*{DISP}",
     "ls_tot":       f"=SUM({c}{rowof['ls_pay']}:{c}{rowof['ls_disp']})",
    }[key]
for key, row in rowof.items():
    for t in range(5):
        m[f"{cols[t]}{row}"] = f(key, t); m[f"{cols[t]}{row}"].number_format = '#,##0;[Red]-#,##0'
    m[f"G{row}"] = f"=SUM(B{row}:F{row})"
    m[f"H{row}"] = f"=SUMPRODUCT(B{row}:F{row},1/(1+{r})^$B$3:$F$3)"
    for c in "GH": m[f"{c}{row}"].number_format = '#,##0;[Red]-#,##0'
for k in ("buy_tot", "ls_tot"):
    for c in "ABCDEFGH": m[f"{c}{rowof[k]}"].font = bold
m["A20"] = "Costs are negative, inflows positive. Lost devices are replaced under both options; resale and return costs apply to the whole fleet at the end of the term."
m.column_dimensions["A"].width = 30
for c in "BCDEFGH": m.column_dimensions[c].width = 16

# ---------------- Results ----------------
s = wb.create_sheet("Results")
s["A1"] = "Results"; s["A1"].font = Font(bold=True, size=14)
bt, lt = f"Model!H{rowof['buy_tot']}", f"Model!H{rowof['ls_tot']}"
annuity = f"((1-(1+{r})^-{T})/{r})"
res = [
 ("Present value of cost: buy (R)", f"=-{bt}", '#,##0'),
 ("Present value of cost: lease (R)", f"=-{lt}", '#,##0'),
 ("Cheaper option", f'=IF(B3<B4,"Buy","Lease")', "@"),
 ("Saving from the cheaper option (R)", "=ABS(B3-B4)", '#,##0'),
 ("Saving as % of the dearer option", "=B6/MAX(B3,B4)", "0.0%"),
 ("Buy: cost per device (PV, R)", f"=B3/{N}", '#,##0'),
 ("Lease: cost per device (PV, R)", f"=B4/{N}", '#,##0'),
 ("Buy: equivalent annual cost per device (R)", f"=B8/{annuity}", '#,##0'),
 ("Lease: equivalent annual cost per device (R)", f"=B9/{annuity}", '#,##0'),
 ("Break-even lease charge per device per month (R)", "=0", '#,##0'),
]
for i, (lab, fm, nf) in enumerate(res, 3):
    s.cell(i, 1, lab); c = s.cell(i, 2, fm); c.number_format = nf
# clean break-even: (PV buy cost - PV of lease costs other than lease charges) / (12 * N * annuity)
s["B12"] = f"=(B3-(B4+Model!H{rowof['ls_pay']}))/(12*{N}*{annuity})"
s["A12"].font = bold; s["B12"].font = bold; s["B5"].font = bold
s["A14"] = "The break-even is the monthly lease charge at which both options cost the same in present-value terms. A quote below it favours leasing."
s.column_dimensions["A"].width = 52; s.column_dimensions["B"].width = 18

# ---------------- Sensitivity ----------------
v = wb.create_sheet("Sensitivity")
v["A1"] = "Break-even lease charge per device per month (R), by purchase price and discount rate"; v["A1"].font = Font(bold=True, size=14)
v["A2"] = "Each cell recomputes the model with that price and rate and the other inputs unchanged. A lease quote below the figure favours leasing."
prices = [9500, 11000, 12500, 14000, 15500]; rates = [0.08, 0.09, 0.11, 0.13, 0.15]
head(v, 4, ["Purchase price (R) / Discount rate"] + [""] * len(rates))
for j, rt in enumerate(rates, 2):
    c = v.cell(4, j, rt); c.number_format = "0%"; c.font = hdr; c.fill = hfill
for i, pr in enumerate(prices, 5):
    v.cell(i, 1, pr).number_format = '#,##0'; v.cell(i, 1).font = bold
    for j in range(2, 2 + len(rates)):
        col = L(j); R_ = f"{col}$4"; P_ = f"$A{i}"
        yrs_ = "{1;2;3;4}"
        inside = f"({yrs_}<={T})"
        pv_buy = (f"{N}*({P_}*(1+SUMPRODUCT({inside}*(Inputs!$B$19:$B$22+{LOSS})/(1+{R_})^{yrs_})"
                  f"-{RES}/(1+{R_})^{T})+{LOG}+{DISP}/(1+{R_})^{T})")
        pv_ls_other = (f"{N}*({LOG}+{DISP}/(1+{R_})^{T}+SUMPRODUCT({inside}*{LOSS}*{LOSTL}/(1+{R_})^{yrs_}))")
        ann = f"((1-(1+{R_})^-{T})/{R_})"
        v.cell(i, j, f"=({pv_buy}-({pv_ls_other}))/(12*{N}*{ann})").number_format = '#,##0'
v.column_dimensions["A"].width = 34
for j in range(2, 7): v.column_dimensions[L(j)].width = 12

# ---------------- Notes ----------------
n = wb.create_sheet("Notes")
for i, t in enumerate([
 "Purpose: compare the present-value cost of buying and of leasing a laptop fleet over its service life.",
 "Status: an illustrative portfolio model. All inputs are my assumptions, not supplier quotes, and not data from any programme I have worked on.",
 "Method: year-end cash flows discounted at a single rate; purchase and logistics at year 0; resale is a flat share of the purchase price for the whole fleet.",
 "Not modelled: VAT and its recovery, tax allowances, inflation in support costs, financing of the purchase, differences in device quality, early termination.",
 "Use: replace the yellow inputs with real quotes and the same sheets recompute. The sensitivity sheet shows how far the answer moves."], 1):
    n.cell(i, 1, t)
n.column_dimensions["A"].width = 130
wb.save("Procurement_Buy_vs_Lease_Model.xlsx")
