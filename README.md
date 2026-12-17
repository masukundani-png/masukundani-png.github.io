# Khumbulani Lindani Masuku: Portfolio

Live site: https://masukundani-png.github.io/ | [Projects](https://masukundani-png.github.io/projects.html) | [Finance](https://masukundani-png.github.io/finance.html) | [Evidence](https://masukundani-png.github.io/evidence.html) | [Prompt engineering](https://masukundani-png.github.io/prompt-engineering.html)

## Projects

### Web applications

#### Water meter reading and billing

A prototype that reads meter photos with a vision model, flags suspicious readings for a person to review, and produces bills.

*Python, FastAPI, PostgreSQL, Expo (React Native), GPT-4o*

<img src="images/water-meter.jpg" alt="Admin dashboard showing reading counts, a 14-day chart and the latest readings (simulated data)" width="600">

#### Emakethe: second-hand marketplace

A marketplace for Eswatini where anyone can open a shop, sell at a fixed price or by auction, and take offers.

*Node.js, SQLite, Render*

<img src="images/thriftly.jpg" alt="Marketplace home page with categories, filters and demo listings" width="600">

#### SnapEvents: event photo sales

Runners and guests find their photos by race number or face match, then pay to download them without a watermark.

*Node.js, Express, SQLite or PostgreSQL, Stripe*

<img src="images/snap-events.jpg" alt="Demo event page with search by race number, face match or browsing" width="600">

#### TTK: online store you can install on a phone

A store prototype in English and siSwati with seller accounts, collection points and business pricing.

*HTML, CSS, JavaScript (installable web app)*

<img src="images/ttk.jpg" alt="Store home page with sale banners and product categories" width="600">

### Data and modelling

#### Bitcoin trading-rule lab

A working toolkit built from my published paper on technical trading rules for Bitcoin. It tests 24 moving-average rules against buy-and-hold, adjusts for risk, corrects for testing 24 rules at once, checks them with walk-forward tests, and fetches live prices. A daily GitHub Action opens an issue when the rules flip. Source: [btc-ta-lab](https://github.com/masukundani-png/btc-ta-lab).

*Python, pandas, statsmodels, Streamlit, GitHub Actions*

<img src="images/btc-ta-lab.jpg" alt="Dashboard walk-forward tab on synthetic demo data, not market data" width="600">

#### Petrol price outlook

A dashboard of the South African petrol price, its 12-month likely range and what R100 buys. It reports that the model does no better than assuming the price stays the same.

*Python, Streamlit*

<img src="images/petrol-outlook.jpg" alt="Petrol price history with a 12-month forecast range" width="600">

#### Southern Africa FDI monitor

A live dashboard of foreign direct investment net inflows across the 16 SADC member states, 1996 to 2025, read from the World Bank API. It shows regional totals, country contributions, growth and unemployment, scatterplots with Pearson correlations (descriptive, not causal), a CSV export and an animated year-by-year race of the ten largest inflows.

*HTML, JavaScript, Plotly, World Bank API*

<img src="images/sadc-fdi-monitor.jpg" alt="FDI monitor summary cards and the regional FDI total and country contributions charts" width="600">

<img src="images/sadc-fdi-race.jpg" alt="Animated FDI race paused at 2014, ranking SADC countries by net FDI inflows" width="600">

#### South African house price models

A learning project comparing simple models. Split by time, a straight line fitted from 2000 had 4% test error. Fitted on all years it had 40%.

*Python, scikit-learn, Streamlit*

<img src="images/house-prices.jpg" alt="Price index with straight-line and log-linear forecasts after the train and test split. Source: Bank for International Settlements via FRED" width="600">

#### Monte Carlo business simulation

Simulates 10,000 possible first years of a small shop to show the spread of profit, not one best guess. All inputs are assumptions.

*Python, Matplotlib*

<img src="images/monte-carlo.jpg" alt="Histogram of simulated first-year profit with the break-even line" width="600">

### Games and learning

#### Moodle Quest

A browser game that teaches students to use the Moodle learning platform through short levels with realistic tasks.

*One HTML file*

<img src="images/moodle-quest.jpg" alt="Level 1, where the player must submit a lab report before the deadline" width="600">

#### Nexus Scientific Pro: scientific calculator

A scientific calculator in the browser with exact and high-precision arithmetic, graphing, algebra and calculus tools, complex numbers, statistics, financial maths, unit conversion and a programmer mode. Source is private.

*React, TypeScript, Vite, Express*

<img src="images/calculator.jpg" alt="Graphing view plotting x squared minus 4x plus 3, with its roots at 1 and 3" width="600">

## Finance projects

Nineteen decisions, each a short memo with a working model, built with AI assistance from public information. Not investment, credit or treasury advice. Index: [finance.html](https://masukundani-png.github.io/finance.html). Grouped by risk type:

**Market risk**

- [Crypto value-at-risk in rand](https://masukundani-png.github.io/finance-crypto-risk.html) ([model](models/crypto-risk))
- [Bond yield curve and rate shocks](https://masukundani-png.github.io/finance-bonds.html) ([model](models/bond-curve))
- [Should a rand importer hedge a dollar payable?](https://masukundani-png.github.io/finance-hedging.html) ([model](models/fx-hedge))
- [Gold miners, gold and the rand](https://masukundani-png.github.io/finance-gold-miners.html) ([model](models/gold-miners))

**Credit and solvency risk**

- [RCL FOODS credit and stress test](https://masukundani-png.github.io/finance-credit.html)
- [Which JSE companies look financially fragile?](https://masukundani-png.github.io/finance-distress.html) ([model](models/distress))
- [Cost of capital: four JSE retailers](https://masukundani-png.github.io/finance-wacc.html) ([model](models/wacc))

**Liquidity and cash risk**

- [Working capital: who ties up the most cash?](https://masukundani-png.github.io/finance-working-capital.html) ([model](models/working-capital))
- [Dividend yield or yield trap?](https://masukundani-png.github.io/finance-dividends.html) ([model](models/dividends))

**Reporting and valuation risk**

- [Is profit backed by cash?](https://masukundani-png.github.io/finance-earnings-quality.html) ([model](models/earnings-quality))
- [Nedbank Eswatini valuation](https://masukundani-png.github.io/finance-valuation.html)

**Project and execution risk**

- [Solar project appraisal](https://masukundani-png.github.io/finance-solar.html)
- [Buy or lease 1,000 laptops](https://masukundani-png.github.io/finance-procurement.html) ([model](models/procurement))
- [How likely is a project to lose money?](https://masukundani-png.github.io/finance-monte-carlo-npv.html) ([model](models/monte-carlo-npv))
- [Shoprite forecast and variance](https://masukundani-png.github.io/finance-forecast.html)
- [Earned value tracking for a project portfolio](https://masukundani-png.github.io/finance-evm.html) ([model](models/evm))

**Investment strategy and longevity risk**

- [Equal weight versus optimised, 12 JSE shares](https://masukundani-png.github.io/finance-portfolio.html) ([model](models/portfolio))
- [Does momentum work on the JSE?](https://masukundani-png.github.io/finance-momentum.html) ([model](models/momentum))
- [What do annual fees cost a retirement saver?](https://masukundani-png.github.io/finance-retirement-fees.html) ([model](models/retirement-fees))

Labels used on every page: *illustrative* inputs are invented (solar tariff, procurement quotes, earned value, Monte Carlo NPV, retirement fees); *assumed* inputs are stated on the page (risk-free rate, forward points, trading costs). The bond project uses a rand yield curve supplied by the site owner, source and date not stated. Nothing has been tied back to published annual reports by hand.

### Running the models

Each folder under `models/` holds a Python script, a `results.json` (the numbers the page shows) and, where used, a `data/` folder. Install what the script's header lists (some of `numpy pandas scipy matplotlib statsmodels arch openpyxl`) and run `python <script>.py` from inside the folder. It rewrites `results.json` and the chart in `images/`; pages are written from those results, so rerun a model and then update its page.

| Model | Data it needs |
|---|---|
| `bond-curve`, `evm` | A small CSV committed in `data/`. Replace it and rerun. |
| `monte-carlo-npv`, `retirement-fees` | None. All inputs are assumptions set at the top of the script. |
| `procurement` | None. Builds the Excel model; `check_model.py` recomputes it independently. |
| `crypto-risk`, `portfolio`, `wacc` | Download Yahoo Finance data into `data/` on first run. |
| `distress`, `dividends`, `earnings-quality`, `fx-hedge`, `gold-miners`, `momentum`, `working-capital` | Download missing Yahoo Finance data into `data/` on first run, using `models/fetch_yahoo.py` (also runnable alone: `python models/fetch_yahoo.py distress`). |

Yahoo Finance's endpoints are unofficial and can change or refuse requests. Prices and statements update daily, so a fresh run gives slightly different numbers from the pages (in a test from a clean copy, headline figures matched, with one company moving between score zones in the distress screen and the top dividend yield moving from 14.4% to 14.5%). Raw downloads are not committed.

The Solar, credit, valuation and forecast memos have no folder here; their models are in the separate [finance-portfolio](https://github.com/masukundani-png/finance-portfolio) repository.

## Maintaining this site

Static HTML, CSS and one small script, with no build step and no dependencies. GitHub Pages publishes from `main`.

- `index.html`: home page (hero, profile, experience, case-study index, research, skills, credentials, contact)
- `projects.html`: case studies (overview, problem, role, solution, results, tools) and the smaller projects with instructions
- `finance*.html`, `prompt-engineering.html`: memo and article pages (list each new finance page under a group in `finance.html` and add it to `sitemap.xml`)
- `sitemap.xml`, `robots.txt`: search-engine hints; update `lastmod` when pages change
- `africa-jobs-model/`: a self-contained interactive model with its own styles
- `sadc-fdi-monitor/`: a self-contained FDI dashboard that loads Plotly from a CDN and reads the World Bank API in the browser
- `salary-expense-calculator/`: a self-contained salary and expense calculator that produces a surplus or deficit, tax, and a full set of books (income statement, balance sheet, cash flow, journal, ledger, trial balance) in the browser. Live: https://masukundani-png.github.io/salary-expense-calculator/
- `styles.css`: the whole theme. Colours and fonts are at the top in `:root`
- `assets/site.js`: mobile menu toggle. Pages work without it
- `fonts/`: self-hosted Newsreader and Inter (SIL Open Font License, see `fonts/LICENSE.txt`)
- `images/`: screenshots. Use demo data only and remove names, student numbers and other personal data first.
- **CV:** replace `Khumbulani_Masuku_CV.pdf`. Keep it a public version without referees, phone numbers, street or suburb address, ID or licence details, or date of birth. (The site's contact section lists two phone numbers at the owner's request; the CV does not.)
- **Evidence:** headline figures are self-reported. When a figure changes, update `index.html`, `projects.html`, `evidence.html` and the CV together, and do not add a figure that cannot be explained on `evidence.html`.
- **Labels:** every case study and prototype carries a type (Professional, Academic research, Personal project, Experimental prototype) and a status. Do not describe prototypes as deployed commercially or inside an institution. Every finance page opens with its type, data and how to reproduce it.
