# DriveSmart ZA: car affordability and lifestyle audit

A single-page app that checks whether a car fits a South African budget. `index.html` is self-contained: open it from disk or serve it from any static host. No backend and no network requests. Figures are saved in the browser's local storage only.

Built with React, Tailwind CSS, Recharts and Lucide icons.

## Changing it

Edit `src/`, then rebuild `index.html` and commit both.

```bash
npm install
```

```bash
npm test
```

```bash
npm run build
```

## How the numbers work

- **Loan:** monthly instalments in arrears. The initiation fee is added to the amount financed. The balloon is a percentage of the purchase price, due with the last instalment. The monthly admin fee is paid on top.
- **Total cost of car:** price + interest + initiation fee + admin fees. Running costs are shown separately.
- **Price bands:** healthy up to 4× monthly take-home pay, stretch up to 6×, high risk above that.
- **Summary report:** downloads as a PDF or a CSV. In the CSV, cells that are only an amount are plain numbers.
- **E-hailing:** counted as a "want". The share replaced by the car is removed from the budget after buying.
- **Health score:** price against pay (30), car costs against pay (25), savings rate after the car (30), deal structure (15). Capped at 30 on a monthly deficit and 40 for a financed car with no insurance.
- **Defaults:** prime at 10.75% and inland 95 unleaded at R 26.72 a litre are December 2026 values. Both change, so check them.

Planning estimates, not financial or credit advice.
