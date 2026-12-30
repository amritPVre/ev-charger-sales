#!/usr/bin/env python3
"""Region price books bundled with the plugin (../../../pricebooks, listed in index.json).

  python pricebook.py list                                  -> the 10 books, currency, picker and options
  python pricebook.py pick "<country, state or region>"     -> {key, file, path, option}: which book and which Region!B7 option
  python pricebook.py copy <key> [--country X] --out F.xlsx -> a copy for the user to fill (country preset and recalculated)
  python pricebook.py check <filled.xlsx> [--out overrides.json]
        -> validates the format, counts the user's own prices (columns K/L) by category and writes overrides
           [{code, item, unit_supply, unit_install, currency, note}] for the data store (prices/<code>).
"""
import json
import os
import shutil
import subprocess
import sys

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
PB = next((os.path.abspath(p) for p in (os.path.join(HERE, "..", "..", "..", "pricebooks"), os.path.join(HERE, "..", "pricebooks"))
           if os.path.exists(os.path.join(p, "index.json"))), None)
REQUIRED = ["Code", "Category", "Item", "Specification / size", "Unit", "Unit supply price", "Unit installation price", "Currency",
            "Your supply price", "Your installation price", "Final supply price", "Final installation price"]
ALIASES = {"dubai": "uae", "abu dhabi": "uae", "united arab emirates": "uae", "saudi": "ksa", "saudi arabia": "ksa", "muscat": "oman",
           "britain": "uk", "england": "uk", "scotland": "uk", "wales": "uk", "great britain": "uk", "united kingdom": "uk",
           "us": "usa", "united states": "usa", "america": "usa", "eurozone": "europe-eur", "europe": "europe-eur", "eu": "europe-eur",
           "middle east": "me-usd", "gcc": "me-usd", "south asia": "south-asia-usd", "indian subcontinent": "south-asia-usd",
           "aus": "australia", "aussie": "australia"}
US_ABBR = {"tx": "Texas", "ca": "California", "ny": "New York", "fl": "Florida", "wa": "Washington", "il": "Illinois", "dc": "District of Columbia"}
AU_ABBR = {"nsw": "New South Wales", "vic": "Victoria", "qld": "Queensland", "wa": "Western Australia", "sa": "South Australia",
           "tas": "Tasmania", "act": "Australian Capital Territory", "nt": "Northern Territory", "sydney": "New South Wales",
           "melbourne": "Victoria", "brisbane": "Queensland", "perth": "Western Australia", "adelaide": "South Australia",
           "hobart": "Tasmania", "canberra": "Australian Capital Territory", "darwin": "Northern Territory"}


def index():
    if not PB:
        sys.exit(json.dumps({"error": "pricebooks/index.json not found next to the plugin"}))
    return json.load(open(os.path.join(PB, "index.json")))["books"]


def pick(q):
    books = index()
    s = q.strip().lower()
    if s in AU_ABBR:
        return dict(next(b for b in books if b["key"] == "australia"), option=AU_ABBR[s])
    if s in US_ABBR:
        return dict(next(b for b in books if b["key"] == "usa"), option=US_ABBR[s])
    key = ALIASES.get(s)
    for b in books:  # exact book key or name
        if s in (b["key"], b["name"].lower()) or key == b["key"]:
            return dict(b, option=b["default"])
    for b in books:  # a country or state inside a picker book (exact, then partial)
        for o in b["options"]:
            if o.lower() == s:
                return dict(b, option=o)
    for b in books:
        if b["key"] in ("oman", "uae", "ksa", "india", "uk") and s in b["name"].lower():
            return dict(b, option=b["default"])
    for b in books:
        for o in b["options"]:
            if s in o.lower():
                return dict(b, option=o)
    return {"error": f"No book matches '{q}'", "books": [(b["key"], b["name"]) for b in books],
            "hint": "Use the nearest region book and its 'Other' row, or the Middle East / South Asia / Europe USD-EUR books."}


def recalc(path):
    import glob
    hits = glob.glob("/mnt/skills/*/xlsx/scripts/recalc.py") + glob.glob("/mnt/skills/*/*/xlsx/scripts/recalc.py")
    if not hits:
        return {"error": "recalc.py not found: ask the user to open the file in Excel and save it once"}
    r = subprocess.run(["python3", hits[0], path, "300"], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {"error": r.stdout[-300:] + r.stderr[-300:]}


def check(path, out=None):
    wb = load_workbook(path, data_only=True)
    if "Price book" not in wb.sheetnames:
        return {"ok": False, "error": "No 'Price book' sheet: this isn't the plugin's price book format"}
    ws = wb["Price book"]
    hdr = [c.value for c in ws[1]]
    miss = [h for h in REQUIRED if h not in hdr]
    if miss:
        return {"ok": False, "error": "Missing columns", "missing": miss}
    ix = {h: i for i, h in enumerate(hdr)}
    rates_ok = "Rates" in wb.sheetnames and wb["Rates"].max_column == 5
    region = wb["Region"]["B3"].value if "Region" in wb.sheetnames else None
    selected = wb["Region"]["B7"].value if "Region" in wb.sheetnames else None
    per_cat, overrides, checked, uncached = {}, [], 0, 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        code = r[ix["Code"]]
        if not code:
            continue
        cat = r[ix["Category"]]
        c = per_cat.setdefault(cat, {"items": 0, "own_prices": 0, "checked": 0})
        c["items"] += 1
        if "Your check" in ix and r[ix["Your check"]]:
            c["checked"] += 1
            checked += 1
        ys, yi = r[ix["Your supply price"]], r[ix["Your installation price"]]
        if r[ix["Final supply price"]] is None and r[ix["Unit supply price"]] is not None:
            uncached += 1
        if isinstance(ys, (int, float)) or isinstance(yi, (int, float)):
            c["own_prices"] += 1
            overrides.append({"code": code, "item": r[ix["Item"]], "spec": r[ix["Specification / size"]],
                              "unit_supply": ys if isinstance(ys, (int, float)) else None,
                              "unit_install": yi if isinstance(yi, (int, float)) else None,
                              "currency": r[ix["Currency"]], "note": r[ix["Your comment"]] if "Your comment" in ix else None})
    if out:
        json.dump(overrides, open(out, "w"), indent=1, ensure_ascii=False)
    return {"ok": True, "region_key": region, "selected": selected, "rates_sheet_ok": rates_ok, "items": sum(v["items"] for v in per_cat.values()),
            "own_prices": len(overrides), "checked": checked, "by_category": per_cat, "formulas_not_cached": uncached,
            "overrides_file": out, "note": "formulas_not_cached > 0 means the file was saved without calculated values: recalculate before costing."}


def main():
    a = sys.argv[1:]
    if not a or a[0] == "list":
        print(json.dumps([{k: b[k] for k in ("key", "name", "currency", "picker", "default", "tax", "covers")} | {"options": len(b["options"])}
                          for b in index()], indent=1, ensure_ascii=False))
    elif a[0] == "pick":
        res = pick(" ".join(a[1:]))
        if "file" in res:
            res["path"] = os.path.join(PB, res["file"])
        print(json.dumps(res, indent=1, ensure_ascii=False))
    elif a[0] == "copy":
        key = a[1]
        out = a[a.index("--out") + 1]
        b = next((x for x in index() if x["key"] == key), None)
        if not b:
            sys.exit(json.dumps({"error": f"unknown book {key}"}))
        shutil.copy(os.path.join(PB, b["file"]), out)
        res = {"out": out, "book": b["name"], "option": b["default"]}
        if "--country" in a:
            want = a[a.index("--country") + 1]
            opt = next((o for o in b["options"] if o.lower() == want.lower()), None) or next((o for o in b["options"] if want.lower() in o.lower()), None)
            if not opt:
                sys.exit(json.dumps({"error": f"'{want}' is not in {b['name']}", "options": b["options"]}))
            if opt != b["default"]:
                wb = load_workbook(out)
                wb["Region"]["B7"] = opt
                wb.save(out)
                res["recalc"] = recalc(out)
            res["option"] = opt
        print(json.dumps(res, indent=1))
    elif a[0] == "check":
        out = a[a.index("--out") + 1] if "--out" in a else None
        print(json.dumps(check(a[1], out), indent=1, ensure_ascii=False))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
