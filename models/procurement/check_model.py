"""Independent re-computation of the workbook in plain Python, compared with the spreadsheet's own results."""
import openpyxl
wb = openpyxl.load_workbook("Procurement_Buy_vs_Lease_Model.xlsx", data_only=True)  # recalculated copy
I = wb["Inputs"]; get = lambda i: I.cell(i, 2).value
N, T, r, P, LOG, RES, DISP, LOSS, LEASE, LOSTL = (get(i) for i in range(5, 15))
sup = [I.cell(19 + t, 2).value for t in range(4)]
df = lambda t: (1 + r) ** -t
buy = N * P + N * LOG
buy += sum(N * P * (sup[t - 1] + LOSS) * df(t) for t in range(1, T + 1))
buy += N * DISP * df(T) - N * P * RES * df(T)
ann = (1 - (1 + r) ** -T) / r
lease_other = N * LOG + N * DISP * df(T) + sum(N * LOSS * LOSTL * df(t) for t in range(1, T + 1))
lease = lease_other + 12 * N * LEASE * ann
be = (buy - lease_other) / (12 * N * ann)
R = wb["Results"]; x = {R.cell(i, 1).value: R.cell(i, 2).value for i in range(3, 13)}
chk = [("PV buy", buy, x["Present value of cost: buy (R)"]), ("PV lease", lease, x["Present value of cost: lease (R)"]),
       ("break-even", be, x["Break-even lease charge per device per month (R)"])]
ok = True
for n, a, b in chk:
    good = abs(a - b) < 0.01; ok &= good; print(f"{n:11} python {a:14,.2f}  workbook {b:14,.2f}  {'OK' if good else 'MISMATCH'}")
S = wb["Sensitivity"]
print("base-case cell in sensitivity grid (price 12,500, rate 11%):", round(S["D7"].value, 2), "vs", round(be, 2))
ok &= abs(S["D7"].value - be) < 0.01
print("ALL OK" if ok else "FAILED")
