# Khumbulani Lindani Masuku: Portfolio

Live site: https://masukundani-png.github.io/ | [Projects](https://masukundani-png.github.io/projects.html) | [Prompt engineering](https://masukundani-png.github.io/prompt-engineering.html)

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

#### Petrol price outlook

A dashboard of the South African petrol price, its 12-month likely range and what R100 buys. It reports that the model does no better than assuming the price stays the same.

*Python, Streamlit*

<img src="images/petrol-outlook.jpg" alt="Petrol price history with a 12-month forecast range" width="600">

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

#### Bank Job

A climbing arcade game: collect coins, dodge boulders and reach the vault. Built for Android.

*HTML5 Canvas, Capacitor, GitHub Actions*

<img src="images/bank-job.jpg" alt="Two phone screenshots: the first level and a boss level" width="600">

#### Brick Breaker

A brick breaker with normal and maze modes, power-ups and unit-tested game physics.

*JavaScript, Canvas, Capacitor*

<img src="images/brick-breaker.jpg" alt="Level 1 in play with rows of bricks, ball and paddle" width="600">

## Maintaining this site

Static HTML and CSS with no build step. GitHub Pages publishes from `main`.

- `index.html`, `projects.html`, `prompt-engineering.html`: content
- `styles.css`: styling
- `images/`: screenshots. Use demo data only and remove names, student numbers and other personal data first.
- **CV:** replace `Khumbulani_Masuku_CV.pdf`. Keep it a public version without referees, phone numbers, ID details or date of birth.
