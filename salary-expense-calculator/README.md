# Salary and expense calculator

A free, single-page calculator for a person or a small business. Enter income, expenses, what you own and what you owe, and it works out the surplus or deficit, the tax, and the books an accountant would keep.

**Everything runs in your browser. Nothing you type is sent anywhere.** Your numbers are saved only in your own browser's local storage.

## What it does

- **Surplus or deficit** after tax and all costs, per year and per month
- **Income tax** for a person, with payroll contributions and a monthly payslip
- **Business tax and VAT or sales tax**, with registration and threshold checks
- **Statements:** income statement (P&L), balance sheet, cash flow
- **Books:** general journal, general ledger and trial balance, all from one double-entry journal so everything agrees
- **Multi-year comparison** with growth assumptions
- **Printable report** and **PDF download**, plus **CSV download**
- **Invoicing tab**: quantity x unit price, per-line discounts and VAT, prices with or without VAT; make a tax invoice or work out a buying price, with PDF and CSV download
- **Currency selector** (25 currencies) and a light and dark theme
- Tax rules for **South Africa**, the **United States (federal)** and the **United Kingdom**, plus a custom option. Every rate and band is editable under *Tax settings*

## Use it

Open `index.html` in any modern browser, or host the folder on GitHub Pages.

## Important

The built-in tax tables are South Africa **2026/27** (SARS, Budget 2026), United Kingdom **2026/27** (GOV.UK) and United States **2026** (IRS and SSA), checked against those official pages in December 2026. Check them again each tax year, and edit them under *Tax settings* if they have changed. Results are planning estimates, not tax or legal advice. State and local taxes, VAT edge cases and carrying business losses forward are not modelled.

The PDF export loads the open-source libraries [jsPDF](https://github.com/parallax/jsPDF) and [jsPDF-AutoTable](https://github.com/simonbengtsson/jsPDF-AutoTable) from a CDN when the page opens.
