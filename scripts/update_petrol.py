#!/usr/bin/env python3
"""Prepare the monthly update of petrol-outlook/index.html.

The Minister's fuel price statement on gov.za gives the change in cents per litre
and the date it takes effect. New price = last month's price + change. The page's
own data block (const D=...) is the stored series, so nothing else is needed.

  python scripts/update_petrol.py          add new months and rerun the forecast
  python scripts/update_petrol.py --check  change nothing; test that the newest
                                           statement can be read and agrees

Exits 1 when a statement cannot be read, looks wrong, or a month is overdue.
"""
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

PAGE = Path(__file__).resolve().parents[1] / "petrol-outlook" / "index.html"
BASE = "https://www.gov.za"
SEARCH = (BASE + "/search?search_query=announces+adjustment+of+fuel+prices+effective"
          "&sort_by=gov_search_result_date_desc")
DATA = re.compile(r"^const D=(\{.*\});$", re.M)
MONTHS = ("january february march april may june july august september "
          "october november december").split()
MAX_CHANGE = 6.0  # rand per litre in one month


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "petrol-outlook-updater/1.0"})
    for attempt in range(1, 5):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read().decode("utf-8", "replace")
        except OSError as error:  # gov.za is sometimes slow to answer
            if attempt == 4:
                fail(f"could not read {url}: {error}")
            time.sleep(30 * attempt)


def plain(page):
    page = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", page)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", page)).split())


def parse(text):
    """Return (month "YYYY-MM", change in R/l for 95 petrol) from one statement."""
    when = re.search(r"effective (?:from )?(?:Wednesday,? )?(?:the )?(\d{1,2})(?:st|nd|rd|th)? "
                     r"(?:of )?([A-Za-z]+),? (\d{4})", text, re.I)
    if not when or when[2].lower() not in MONTHS:
        fail("no effective date found in the statement")
    month = f"{when[3]}-{MONTHS.index(when[2].lower()) + 1:02d}"
    # The wording varies: "(352.00 c/l) decrease", "196.00 c/l decrease" or
    # "(R3,27 per litre) increase", sometimes under "Petrol 93 and 95".
    for label in re.finditer(r"Petrol (?:93 (?:and|&) )?95\b", text):
        nearby = text[label.end():label.end() + 200]
        nearby = re.split(r"Diesel|Paraffin|LPG", nearby)[0]
        found = re.search(r"(?:(\d+(?:[.,]\d+)?)\s*c/l|R\s?(\d+(?:[.,]\d+)?)\s*per litre)"
                          r"\s*\)?\s*(increase|decrease)", nearby, re.I)
        if found:
            rand = (float(found[1].replace(",", ".")) / 100 if found[1]
                    else float(found[2].replace(",", ".")))
            rand = rand if found[3].lower() == "increase" else -rand
            if abs(rand) > MAX_CHANGE:
                fail(f"implausible change of R{rand:.2f} for {month}")
            return month, round(rand, 4)
        if re.match(r"[^.;]{0,80}(no change|unchanged)", nearby, re.I):
            return month, 0.0
    fail(f"no 95 petrol change found in the statement for {month}")


def statement_links():
    links = dict.fromkeys(re.findall(r'href="(/news/media-statements/[^"]*fuel-prices[^"]*)"', get(SEARCH)))
    if not links:
        fail("the gov.za search returned no fuel price statements")
    return [BASE + link for link in links]


def statements(last):
    """{month: (change, url)} for the statements newer than month `last`."""
    result = {}
    for url in statement_links()[:6]:
        month, change = parse(plain(get(url)))
        if month <= last:
            break  # newest first, so the rest are older still
        if month in result and result[month][0] != change:
            fail(f"two statements disagree for {month}")
        result[month] = (change, url)
    return result


def check_statements(data):
    """Compare every recent statement with the page. Changes nothing."""
    problems = agreed = 0
    for url in statement_links()[:10]:
        try:
            month, change = parse(plain(get(url)))
        except SystemExit:
            problems += 1
            print(f"NOT READ   {url}")
            continue
        if month not in data["months"][1:]:
            print(f"{month}  R{change:+.2f}  not on the page yet  {url}")
            continue
        i = data["months"].index(month)
        stored = round(data["price"][i] - data["price"][i - 1], 4)
        if abs(stored - change) > 0.001:
            problems += 1
            print(f"{month}  DIFFERS: statement R{change:+.2f}, page R{stored:+.2f}  {url}")
        else:
            agreed += 1
            print(f"{month}  R{change:+.2f}  agrees with the page")
    print(f"{agreed} months agree, {problems} problems.")
    if problems or not agreed:
        sys.exit(1)


def next_month(month):
    year, number = map(int, month.split("-"))
    return f"{year + number // 12}-{number % 12 + 1:02d}"


def first_wednesday(day):
    start = day.replace(day=1)
    return start + dt.timedelta(days=(2 - start.weekday()) % 7)


def model(months, prices):
    """The forecast and backtest from the petrol-outlook model."""
    import numpy as np
    import pandas as pd
    from statsmodels.tsa.arima.model import ARIMA

    series = pd.Series(prices, index=pd.date_range(months[0] + "-01", periods=len(prices), freq="MS"))

    def forecast(history, horizon=12):
        result = ARIMA(np.log(history), order=(1, 1, 1), trend="t").fit().get_forecast(horizon)
        interval = result.conf_int(alpha=0.20)
        return (np.exp(result.predicted_mean), np.exp(interval.iloc[:, 0]), np.exp(interval.iloc[:, 1]))

    model_errors, naive_errors = [], []
    for fold in range(5):
        cut = len(series) - 12 - fold * 6
        if cut < 24:
            break
        train, test = series.iloc[:cut], series.iloc[cut:cut + 12].to_numpy()
        model_errors.append(np.mean(np.abs(forecast(train)[0].to_numpy() - test)))
        naive_errors.append(np.mean(np.abs(train.iloc[-1] - test)))

    mean, low, high = (list(round(float(v), 4) for v in part) for part in forecast(series))
    ahead, month = [], months[-1]
    for _ in range(12):
        month = next_month(month)
        ahead.append(month)
    return dict(fmonths=ahead, mean=mean, low=low, high=high,
                bt={"model_mae": float(np.mean(model_errors)), "naive_mae": float(np.mean(naive_errors)),
                    "folds": len(model_errors)})


def main(check):
    page = PAGE.read_text()
    block = DATA.search(page)
    if not block:
        fail("data block not found in the page")
    data = json.loads(block[1])
    if check:
        check_statements(data)
        return

    found = statements(data["months"][-1])

    added = []
    while (month := next_month(data["months"][-1])) in found:
        change, url = found[month]
        price = round(data["price"][-1] + change, 4)
        if not 10 < price < 60:
            fail(f"implausible price R{price} for {month}")
        data["months"].append(month)
        data["price"].append(price)
        data["real"].append(None)  # no CPI for this month
        added.append(month)
        print(f"{month}: R{price:.2f}/l (change R{change:+.2f}) from {url}")

    if any(m > data["months"][-1] for m in found):
        fail(f"a month is missing after {data['months'][-1]}; add it by hand")
    if not added:
        today = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=2)).date()
        if today >= first_wednesday(today) and data["months"][-1] < f"{today:%Y-%m}":
            fail(f"the price for {today:%Y-%m} is overdue and no statement was found")
        print("No new statement.")
        return

    data.update(model(data["months"], data["price"]))
    line = "const D=" + json.dumps(data, allow_nan=False) + ";"
    PAGE.write_text(page[:block.start()] + line + page[block.end():])


if __name__ == "__main__":
    main("--check" in sys.argv[1:])
