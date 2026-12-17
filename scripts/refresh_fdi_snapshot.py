#!/usr/bin/env python3
"""Refresh sadc-fdi-monitor/snapshot.json from the World Bank API.

The page falls back to this file when the live API is slow or down. The file is
only rewritten when the observations change, and never from an incomplete download.
Standard library only. Run from the repository root: python scripts/refresh_fdi_snapshot.py
"""
import datetime, json, pathlib, sys, time, urllib.request

COUNTRIES = "AGO;BWA;COM;COD;SWZ;LSO;MDG;MWI;MUS;MOZ;NAM;SYC;ZAF;TZA;ZMB;ZWE".split(";")
INDICATORS = {
    "fdi": "BX.KLT.DINV.CD.WD",
    "fdi_gdp": "BX.KLT.DINV.WD.GD.ZS",
    "gdp": "NY.GDP.MKTP.KD.ZG",
    "unemployment": "SL.UEM.TOTL.ZS",
}
FIRST, LAST = 1996, 2025
OUT = pathlib.Path(__file__).resolve().parent.parent / "sadc-fdi-monitor" / "snapshot.json"


def fetch(code, tries=4):
    url = (f"https://api.worldbank.org/v2/country/{';'.join(COUNTRIES)}/indicator/{code}"
           f"?format=json&date={FIRST}:{LAST}&per_page=20000")
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                j = json.load(r)
            if isinstance(j, list) and len(j) > 1 and isinstance(j[1], list):
                return j[1]
            last = f"unexpected response: {str(j)[:200]}"
        except Exception as e:  # network error, timeout, bad JSON
            last = repr(e)
        time.sleep(10 * (i + 1))
    raise SystemExit(f"{code}: giving up after {tries} tries ({last})")


def main():
    data = {}
    for key, code in INDICATORS.items():
        rows = [[d["countryiso3code"], int(d["date"]), d["value"]]
                for d in fetch(code) if FIRST <= int(d["date"]) <= LAST]
        rows.sort(key=lambda r: (r[0], r[1]))
        # Guard against a partial download replacing good data.
        if len({r[0] for r in rows}) < len(COUNTRIES) or sum(r[2] is not None for r in rows) < 0.5 * len(rows):
            raise SystemExit(f"{code}: incomplete data ({len(rows)} rows); keeping the existing snapshot")
        data[key] = rows

    if OUT.exists() and json.loads(OUT.read_text()).get("data") == json.loads(json.dumps(data)):
        print("No change in observations; snapshot left as is.")
        return 0
    snap = {"retrieved": datetime.date.today().isoformat(),
            "source": "World Bank API (api.worldbank.org)", "data": data}
    OUT.write_text(json.dumps(snap, separators=(",", ":")))
    print(f"Wrote {OUT} ({sum(len(v) for v in data.values())} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
