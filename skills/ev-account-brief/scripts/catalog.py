#!/usr/bin/env python3
"""Product catalog helper. Built-in catalog = ../../catalog/products.json (relative to this script) plus any
products the user added (pass --extra extra.json, a list, e.g. from the data store's products collection).

  python catalog.py search [--category "DC charger"] [--min-kw 100] [--max-kw 250] [--connector CCS2] [--maker ABB] [--origin EU] [--use fleet]
  python catalog.py makers                                       -> the 10 manufacturers: region, origin, segments, approvals, model count
  python catalog.py spec-rows "TEC-DC001/120-CC250"            -> JSON rows for a spec slide + image paths
  python catalog.py validate new_product.json                    -> checks required fields before adding
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAT = None
for cand in [os.path.join(HERE, "..", "..", "..", "catalog", "products.json"), os.path.join(HERE, "..", "catalog", "products.json"),
             os.path.join(HERE, "catalog", "products.json")]:
    if os.path.exists(cand):
        CAT = os.path.abspath(cand); break
REQUIRED = ["id", "manufacturer", "family", "category", "power_kw", "connectors", "source"]
FIELDS = [("Manufacturer", "manufacturer"), ("Model", "id"), ("Type", "family"), ("Rated power", "power_kw"), ("Connectors", "connectors"),
          ("Outputs", "outputs"), ("Input supply", "input"), ("Input current", "input_current_a"), ("Output voltage", "output_voltage"),
          ("Max output current", "max_output_current_a"), ("Cooling", "cooling"), ("Protection", "ip"), ("Impact rating", "ik"),
          ("Display", "display"), ("User authentication", "start"), ("Communication", "comms"), ("Protocol", "ocpp"),
          ("Energy meter", "meter"), ("Residual current protection", "rcd"), ("Efficiency", "efficiency"), ("Cable length (m)", "cable_m"),
          ("Cable management", "cable_mgmt"), ("Dimensions W x D x H (mm)", "dims_mm"), ("Weight (kg)", "weight_kg"),
          ("Operating temperature", "op_temp"), ("Standards", "standards"), ("Certifications", "certifications"), ("Country of origin", "origin"),
          ("Notes", "notes")]


def load(extra=None):
    prods = json.load(open(CAT))["products"] if CAT else []
    if extra and os.path.exists(extra):
        add = json.load(open(extra))
        ids = {p["id"] for p in add}
        prods = [p for p in prods if p["id"] not in ids] + add
    return prods


def arg(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def main():
    a = sys.argv[1:]
    extra = arg(a, "--extra")
    prods = load(extra)
    if not a or a[0] == "search":
        res = prods
        if arg(a, "--category"): res = [p for p in res if p.get("category", "").lower() == arg(a, "--category").lower()]
        if arg(a, "--maker"): res = [p for p in res if p.get("manufacturer", "").lower() == arg(a, "--maker").lower()]
        if arg(a, "--connector"): res = [p for p in res if arg(a, "--connector").lower() in str(p.get("connectors", "")).lower()]
        if arg(a, "--use"): res = [p for p in res if any(arg(a, "--use").lower() in u for u in p.get("use_cases", []))]
        if arg(a, "--origin"): res = [p for p in res if str(p.get("origin", "CN")).lower() == arg(a, "--origin").lower()]
        num = lambda p: p.get("power_kw") if isinstance(p.get("power_kw"), (int, float)) else -1
        if arg(a, "--min-kw"): res = [p for p in res if num(p) >= float(arg(a, "--min-kw"))]
        if arg(a, "--max-kw"): res = [p for p in res if 0 <= num(p) <= float(arg(a, "--max-kw"))]
        print(json.dumps([{k: p.get(k) for k in ("id", "manufacturer", "family", "category", "power_kw", "connectors", "origin", "cooling", "ip", "ocpp", "source", "source_page")}
                          | {"price_book_item": f"{p['manufacturer']} {p['id']}"} for p in res], indent=1, ensure_ascii=False))
    elif a[0] == "makers":
        mk = json.load(open(CAT)).get("manufacturers", []) if CAT else []
        cnt = {}
        for p in prods:
            cnt[p["manufacturer"]] = cnt.get(p["manufacturer"], 0) + 1
        print(json.dumps([dict(m, models=cnt.get(m["short"], 0)) for m in mk], indent=1, ensure_ascii=False))
    elif a[0] == "spec-rows":
        p = next((x for x in prods if x["id"] == a[1]), None)
        if not p:
            print(json.dumps({"error": "not in catalog", "id": a[1]})); return
        rows = [[lab, f"{p[k]} kW" if k == "power_kw" and p.get(k) is not None else str(p[k])] for lab, k in FIELDS if p.get(k) not in (None, "", [])]
        img_dir = os.path.join(os.path.dirname(CAT), "images") if CAT else ""
        out = {"product": f"{p['manufacturer']} {p['id']}", "rows": rows,
               "image": os.path.join(img_dir, p["image"]) if p.get("image") else None,
               "datasheet_image": os.path.join(img_dir, p["datasheet_image"]) if p.get("datasheet_image") else None,
               "source": f"Source: {p.get('source')}" + (f", p. {p['source_page']}" if p.get("source_page") else "")}
        print(json.dumps(out, indent=1, ensure_ascii=False))
    elif a[0] == "validate":
        p = json.load(open(a[1]))
        missing = [k for k in REQUIRED if p.get(k) in (None, "")]
        dup = any(x["id"] == p.get("id") for x in load())
        print(json.dumps({"ok": not missing, "missing": missing, "already_in_builtin_catalog": dup}))


if __name__ == "__main__":
    main()
