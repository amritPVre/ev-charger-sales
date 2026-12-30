#!/usr/bin/env python3
"""Helpers for the EV sales data store (lead log, settings, products, prices).

  python store_tools.py key "Oman Taxi / Obar Smart Cities LLC"            -> stable lead key
  python store_tools.py dedupe candidates.json known.json [--today YYYY-MM-DD]
        candidates.json: list of leads [{company, domain?, signal, source_date?, ...}]
        known.json: list of logged leads (from the store's leads collection or the workbook's Lead log sheet)
        prints {"new": [...], "repeats": [...], "returning": [...]}; returning = known lead with a newer signal date
  python store_tools.py lookback settings.json [--asked N]
        prints the look-back in months: N if asked, 6 on the first run, else lookback_default_months (3)
  python store_tools.py to-workbook store.json out.xlsx     (fallback: write the store as an Excel workbook)
  python store_tools.py from-workbook in.xlsx store.json    (fallback: read the workbook back)

store.json = {"settings": {...}, "profile": {...}, "leads": [...], "runs": [...], "products": [...], "prices": [...]}
"""
import json
import re
import sys
import unicodedata

SUFFIXES = r"\b(llc|l\.l\.c|saog|saoc|spc|co|company|ltd|limited|plc|inc|corp|corporation|group|holding|holdings|est|establishment|wll|fze|fzco|pjsc|psc|the)\b"


def norm_name(name):
    s = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = s.replace("&", " and ")
    s = re.sub(SUFFIXES, " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def norm_domain(d):
    d = str(d or "").lower().strip()
    d = re.sub(r"^https?://", "", d)
    d = re.sub(r"^www\.", "", d)
    return d.split("/")[0]


def lead_key(name, domain=None):
    dom = norm_domain(domain)
    if dom:
        return re.sub(r"[^a-z0-9]+", "-", dom).strip("-")
    first = re.split(r"\s*/\s*", re.sub(r"\(.*?\)", " ", str(name or "")))[0]
    return re.sub(r"\s+", "-", norm_name(first))[:80] or "unnamed"


def same_lead(a, b):
    if a.get("key") and b.get("key") and a["key"] == b["key"]:
        return True
    da, db = norm_domain(a.get("domain")), norm_domain(b.get("domain"))
    if da and db and da == db:
        return True
    na, nb = norm_name(a.get("company")), norm_name(b.get("company"))
    if na and nb and (na == nb or (len(na) > 6 and len(nb) > 6 and (na in nb or nb in na))):
        return True
    return False


def dedupe(cands, known):
    out = {"new": [], "repeats": [], "returning": []}
    for c in cands:
        c.setdefault("key", lead_key(c.get("company"), c.get("domain")))
        hit = next((k for k in known if same_lead(c, k)), None)
        if not hit:
            out["new"].append(c)
        elif c.get("source_date") and hit.get("source_date") and str(c["source_date"]) > str(hit["source_date"]) \
                and c.get("source_url") != hit.get("source_url") and hit.get("status") not in ("rejected",):
            c["key"] = hit.get("key", c["key"])
            c["previous_signal"] = hit.get("signal")
            out["returning"].append(c)
        else:
            out["repeats"].append({"company": c.get("company"), "key": hit.get("key"), "status": hit.get("status")})
    return out


def lookback(settings, asked=None):
    if asked:
        return int(asked)
    if not settings or not settings.get("first_run_done"):
        return int((settings or {}).get("lookback_first_run_months", 6))
    return int(settings.get("lookback_default_months", 3))


SHEETS = {"leads": ["key", "company", "domain", "location", "sublocation", "country", "segment", "mode", "signal",
                    "source_url", "source_date", "score", "tier", "first_seen", "last_seen", "status", "run_id"],
          "runs": ["run_id", "date", "location", "mode", "lookback_months", "new_leads", "skipped_repeats", "returning"],
          "products": ["id", "manufacturer", "family", "category", "power_kw", "connectors", "source", "source_page", "added", "json"],
          "prices": ["code", "item", "unit_supply", "unit_install", "currency", "updated", "note"]}


def to_workbook(store, path):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = "Settings"
    ws.append(["Section", "Field", "Value"])
    for sec in ("settings", "profile"):
        for k, v in (store.get(sec) or {}).items():
            ws.append([sec, k, json.dumps(v) if isinstance(v, (list, dict)) else v])
    for name, cols in SHEETS.items():
        sh = wb.create_sheet({"leads": "Lead log", "runs": "Runs", "products": "Products", "prices": "Price overrides"}[name])
        sh.append(cols)
        for row in store.get(name) or []:
            if name == "products":
                row = dict(row, json=json.dumps(row, ensure_ascii=False))
            sh.append([row.get(c) if not isinstance(row.get(c), (list, dict)) else json.dumps(row.get(c)) for c in cols])
    for sh in wb.worksheets:
        for c in sh[1]:
            c.font = Font(name="Arial", bold=True)
    wb.save(path)


def from_workbook(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, data_only=True)
    store = {"settings": {}, "profile": {}}
    if "Settings" in wb.sheetnames:
        for sec, k, v in list(wb["Settings"].iter_rows(min_row=2, values_only=True)):
            if sec in store and k:
                try:
                    v = json.loads(v) if isinstance(v, str) and v[:1] in "[{" else v
                except ValueError:
                    pass
                store[sec][k] = v
    names = {"Lead log": "leads", "Runs": "runs", "Products": "products", "Price overrides": "prices"}
    for sheet, key in names.items():
        store[key] = []
        if sheet not in wb.sheetnames:
            continue
        rows = list(wb[sheet].iter_rows(values_only=True))
        if not rows:
            continue
        hdr = rows[0]
        for r in rows[1:]:
            if not any(r):
                continue
            d = {h: v for h, v in zip(hdr, r) if h}
            if key == "products" and d.get("json"):
                d = json.loads(d["json"])
            store[key].append(d)
    return store


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    if a[0] == "key":
        print(lead_key(a[1], a[2] if len(a) > 2 else None))
    elif a[0] == "dedupe":
        print(json.dumps(dedupe(json.load(open(a[1])), json.load(open(a[2]))), indent=1, ensure_ascii=False))
    elif a[0] == "lookback":
        asked = a[a.index("--asked") + 1] if "--asked" in a else None
        print(lookback(json.load(open(a[1])), asked))
    elif a[0] == "to-workbook":
        to_workbook(json.load(open(a[1])), a[2])
        print("ok")
    elif a[0] == "from-workbook":
        json.dump(from_workbook(a[1]), open(a[2], "w"), indent=1, default=str, ensure_ascii=False)
        print("ok")


if __name__ == "__main__":
    main()
