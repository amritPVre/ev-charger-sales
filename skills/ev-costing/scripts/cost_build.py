#!/usr/bin/env python3
"""Cost-to-company and sell price for one EV charger project, written as an Excel BOQ with live formulas.

  python cost_build.py project.json --pricebook "<book>.xlsx" [--country "<country or state>"] [--overrides overrides.json] --out "BOQ.xlsx"

project.json:
{ "project": "Example Business Park - 2 x 120 kW DC + 6 x 22 kW AC",
  "items": [ {"code": "A004", "qty": 2}, {"item": "Trenching and reinstatement", "spec": "Interlock paving", "qty": 60},
             {"code": "A068", "qty": 1, "duty_pct": 0, "imported": "No"},
             {"item": "Something not in the book", "unit": "Lot", "qty": 1, "unit_supply": 120, "unit_install": 0} ],
  "rates": {"duration_months": 4, "finance_months": 0} }

Prices: the book's Final columns (the company's own price where given, else the reference), then company overrides, then per-item prices in
project.json. Rates: the book's Rates sheet, overridden by any key given in project.json "rates" (freight_pct, insurance_pct, duty_pct,
overhead_pct, contingency_pct, warranty_pct, bond_pct, bg_commission_pct, duration_months, finance_pct_month, finance_months,
margin_pct, margin_floor_pct, vat_pct). Duty: each imported item pays the duty for its country of origin (Price book 'Import duty %
(origin)' column); duty_pct is only the fallback. Region books: --country picks the country or state on the Region sheet and recalculates
the book first (needs LibreOffice and the xlsx skill's recalc.py). The summary also gives the sell price in the local currency.
Prints a JSON summary (cost to company, sell price, margin table, items missing a price).
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import tempfile

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

BLUE = Font(name="Arial", size=10, color="0000FF")
BOLD = Font(name="Arial", size=10, bold=True)
BODY = Font(name="Arial", size=10)
HDR = PatternFill("solid", fgColor="1F3A5F")
YEL = PatternFill("solid", fgColor="FFFF00")
EQUIP_CATS = ("A.", "B.")
DEFAULT_RATES = {"freight_pct": 0, "insurance_pct": 0, "duty_pct": 0, "overhead_pct": 0, "contingency_pct": 0, "warranty_pct": 0,
                 "bond_pct": 0, "bg_commission_pct": 0, "duration_months": 0, "finance_pct_month": 0, "finance_months": 0,
                 "margin_pct": 15, "margin_floor_pct": 0, "vat_pct": 0}
BOOK_RATE = {"freight_pct": "Freight (if not priced per item)", "insurance_pct": "Marine insurance", "duty_pct": "Customs duty on chargers",
             "overhead_pct": "Company overheads", "contingency_pct": "Contingency", "warranty_pct": "Warranty / DLP provision",
             "bond_pct": "Performance bond", "bg_commission_pct": "Bank guarantee commission",
             "finance_pct_month": "Cost of money for payment terms", "margin_pct": "Target margin",
             "margin_floor_pct": "Minimum margin (floor)", "vat_pct": "VAT"}
RATE_LABELS = [("freight_pct", "Freight (% of imported equipment)"), ("insurance_pct", "Marine insurance (% of imported equipment)"),
               ("duty_pct", "Default customs duty (% for imported items without an origin duty)"), ("overhead_pct", "Overheads (% of direct cost)"),
               ("contingency_pct", "Contingency (% of direct cost)"), ("warranty_pct", "Warranty / DLP provision (% of direct cost)"),
               ("bond_pct", "Performance bond (% of sell price)"), ("bg_commission_pct", "Bank guarantee commission (% per year)"),
               ("duration_months", "Bond duration (months)"), ("finance_pct_month", "Cost of money (% per month)"),
               ("finance_months", "Months of funding needed"), ("margin_pct", "Target margin (% of sell price)"),
               ("margin_floor_pct", "Minimum margin (% of sell price)"), ("vat_pct", "VAT / GST / sales tax (%)")]


def num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def find_recalc():
    for pat in ("/mnt/skills/*/xlsx/scripts/recalc.py", "/mnt/skills/*/*/xlsx/scripts/recalc.py", os.path.expanduser("~/.claude/skills/xlsx/scripts/recalc.py")):
        hits = glob.glob(pat)
        if hits:
            return hits[0]
    return None


def select_country(path, country):
    """Copy the book, set Region!B7 and recalculate it. Returns the new path."""
    wb = load_workbook(path)
    if "Region" not in wb.sheetnames or not wb["Region"]["B7"].value:
        raise SystemExit(json.dumps({"error": "This price book has no country picker (Region!B7)."}))
    opts = [c.value for c in wb["Lists"]["C"][1:] if c.value] if "Lists" in wb.sheetnames else []
    match = next((o for o in opts if str(o).lower() == country.lower()), None) or next((o for o in opts if country.lower() in str(o).lower()), None)
    if not match:
        raise SystemExit(json.dumps({"error": f"'{country}' is not in this book's list", "options": opts}))
    if match == wb["Region"]["B7"].value:
        return path, match
    wb["Region"]["B7"] = match
    tmp = os.path.join(tempfile.mkdtemp(), os.path.basename(path))
    wb.save(tmp)
    rc = find_recalc()
    if not rc:
        raise SystemExit(json.dumps({"error": "Cannot recalculate the book here (xlsx skill recalc.py not found). Ask the user to pick the country in Region!B7, save, and attach the book."}))
    res = subprocess.run(["python3", rc, tmp, "300"], capture_output=True, text=True)
    try:
        out = json.loads(res.stdout)
    except ValueError:
        raise SystemExit(json.dumps({"error": "Recalculation failed", "detail": res.stdout[-500:] + res.stderr[-500:]}))
    if out.get("status") != "success":
        raise SystemExit(json.dumps({"error": "Recalculation reported errors", "detail": out}))
    return tmp, match


def read_pricebook(path):
    wb = load_workbook(path, data_only=True)
    ws = wb["Price book"]
    hdr = [c.value for c in ws[1]]
    ix = {h: i for i, h in enumerate(hdr)}
    g = lambda r, name: r[ix[name]] if name in ix else None
    book = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[ix["Code"]]:
            continue
        sup = g(r, "Final supply price") if "Final supply price" in ix else g(r, "Unit supply price")
        ins = g(r, "Final installation price") if "Final installation price" in ix else g(r, "Unit installation price")
        if sup is None and "Final supply price" in ix:
            sup = g(r, "Unit supply price")
        if ins is None and "Final installation price" in ix:
            ins = g(r, "Unit installation price")
        cat = r[ix["Category"]]
        imported = g(r, "Imported")
        book.append({"code": r[ix["Code"]], "category": cat, "item": r[ix["Item"]], "spec": r[ix["Specification / size"]],
                     "unit": r[ix["Unit"]], "unit_supply": num(sup), "unit_install": num(ins), "currency": g(r, "Currency"),
                     "origin": g(r, "Country of origin"), "duty_pct": num(g(r, "Import duty % (origin)")),
                     "imported": imported if imported in ("Yes", "No") else ("Yes" if str(cat).startswith(EQUIP_CATS) else "No")})
    rates = {}
    if "Rates" in wb.sheetnames:
        for row in wb["Rates"].iter_rows(min_row=2, values_only=True):
            if row and row[1]:
                rates[row[1]] = row[2]
    region = {}
    if "Region" in wb.sheetnames:
        rg = wb["Region"]
        region = {"region": rg["B4"].value, "selected": rg["B7"].value}
        if rg["B32"].value and num(rg["B19"].value):
            region.update(local_currency=rg["B32"].value, local_rate=rg["B19"].value)
    return book, rates, region


def find(book, it):
    if it.get("code"):
        return next((b for b in book if b["code"] == it["code"]), None)
    name = str(it.get("item", "")).lower()
    spec = str(it.get("spec", "")).lower()
    cands = [b for b in book if name and name in str(b["item"]).lower()]
    if spec:
        cands = [b for b in cands if spec in str(b["spec"]).lower()] or cands
    return cands[0] if cands else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--pricebook", required=True)
    ap.add_argument("--country", help="Country or state to pick on a region book's Region sheet")
    ap.add_argument("--overrides")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pj = json.load(open(a.project))
    book_path, picked = (select_country(a.pricebook, a.country) if a.country else (a.pricebook, None))
    book, brates, region = read_pricebook(book_path)
    ov = {o["code"]: o for o in json.load(open(a.overrides))} if a.overrides else {}
    rates = dict(DEFAULT_RATES)
    missing_rates = []
    for k, name in BOOK_RATE.items():
        if name in brates:
            if num(brates[name]) is not None:
                rates[k] = brates[name]
            else:
                missing_rates.append(name)
    rates.update(pj.get("rates") or {})
    cur = pj.get("currency") or brates.get("Company currency") or ""

    lines, missing = [], []
    for it in pj["items"]:
        b = find(book, it) or {}
        o = ov.get(b.get("code"), {})
        sup = it.get("unit_supply", o.get("unit_supply", b.get("unit_supply")))
        ins = it.get("unit_install", o.get("unit_install", b.get("unit_install")))
        src = "project" if ("unit_supply" in it or "unit_install" in it) else ("company override" if o else ("price book" if b else "not in price book"))
        cat = b.get("category", it.get("category", ""))
        imported = it.get("imported", b.get("imported", "Yes" if str(cat).startswith(EQUIP_CATS) else "No"))
        duty = it.get("duty_pct", b.get("duty_pct"))
        if imported == "Yes" and duty is None:
            duty = rates["duty_pct"]
        line = {"code": b.get("code", ""), "category": cat, "item": b.get("item", it.get("item")),
                "spec": b.get("spec", it.get("spec", "")), "unit": b.get("unit", it.get("unit", "")), "qty": it.get("qty", 1),
                "unit_supply": sup, "unit_install": ins, "source": src, "imported": imported, "origin": b.get("origin") or "",
                "duty_pct": duty if imported == "Yes" else None}
        if sup is None and ins is None:
            missing.append({"code": line["code"], "item": line["item"], "spec": line["spec"]})
        lines.append(line)

    wb = Workbook()
    ws = wb.active
    ws.title = "BOQ"
    cols = ["Code", "Item", "Specification", "Unit", "Qty", f"Unit supply ({cur})", f"Unit install ({cur})",
            f"Supply total ({cur})", f"Install total ({cur})", f"Line total ({cur})", "Price source", "Imported equipment",
            "Import duty % (origin)", "Origin"]
    ws.append([pj.get("project", "EV charger project")])
    ws["A1"].font = Font(name="Arial", size=12, bold=True)
    ws.append(cols)
    for c in ws[2]:
        c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = HDR; c.alignment = Alignment(wrap_text=True)
    first = 3
    for i, l in enumerate(lines):
        r = first + i
        ws.append([l["code"], l["item"], l["spec"], l["unit"], l["qty"], l["unit_supply"], l["unit_install"], None, None, None,
                   l["source"], l["imported"], l["duty_pct"], l["origin"]])
        ws[f"H{r}"] = f"=E{r}*N(F{r})"
        ws[f"I{r}"] = f"=E{r}*N(G{r})"
        ws[f"J{r}"] = f"=H{r}+I{r}"
        for col in "FGM":
            ws[f"{col}{r}"].font = BLUE
            if col in "FG" and ws[f"{col}{r}"].value is None:
                ws[f"{col}{r}"].fill = YEL
        for col in "EFGHIJ":
            ws[f"{col}{r}"].number_format = "#,##0.000"
        ws[f"M{r}"].number_format = "0.0"
    last = first + len(lines) - 1
    for row in ws.iter_rows(min_row=3, max_row=last):
        for c in row:
            if c.font != BLUE:
                c.font = BODY
    for col, w in zip("ABCDEFGHIJKLMN", [8, 40, 34, 8, 8, 14, 14, 15, 15, 15, 16, 12, 12, 8]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "C3"

    s = wb.create_sheet("Summary")
    s["A1"] = "Inputs (blue = editable)"; s["A1"].font = BOLD
    rrow = {}
    for i, (k, lab) in enumerate(RATE_LABELS, start=2):
        s[f"A{i}"] = lab; s[f"B{i}"] = rates.get(k, 0); s[f"B{i}"].font = BLUE; rrow[k] = i
        s[f"A{i}"].font = BODY
    R = lambda k: f"Summary!$B${rrow[k]}"
    rng = lambda col: f"BOQ!{col}{first}:{col}{last}"
    y = len(RATE_LABELS) + 3
    s[f"A{y}"] = f"Cost build-up ({cur})"; s[f"A{y}"].font = BOLD
    calc = [("Direct supply", f"=SUM({rng('H')})"), ("Direct installation", f"=SUM({rng('I')})"),
            ("Direct cost", "={a}+{b}"),
            ("Imported equipment value", f'=SUMIFS({rng("H")},{rng("L")},"Yes")'),
            ("Logistics (freight, insurance, duty by origin)",
             f'={{imp}}*({R("freight_pct")}+{R("insurance_pct")})/100+SUMPRODUCT(({rng("L")}="Yes")*{rng("H")}*{rng("M")})/100'),
            ("Overheads", f"={{dc}}*{R('overhead_pct')}/100"), ("Contingency", f"={{dc}}*{R('contingency_pct')}/100"),
            ("Warranty / DLP provision", f"={{dc}}*{R('warranty_pct')}/100"),
            ("Cost before bonds and finance", "={dc}+{log}+{oh}+{cg}+{wr}"),
            ("Target margin", f"={R('margin_pct')}/100"),
            ("Bond cost", f"={{cbf}}/(1-{{m}})*{R('bond_pct')}/100*{R('bg_commission_pct')}/100*{R('duration_months')}/12"),
            ("Finance cost", f"=({{cbf}})*{R('finance_pct_month')}/100*{R('finance_months')}"),
            ("Cost to company", "={cbf}+{bc}+{fc}"),
            ("Sell price excl. tax", "=IF({m}<1,{ctc}/(1-{m}),0)"),
            ("Profit", "={sp}-{ctc}"), ("VAT / GST / sales tax", f"={{sp}}*{R('vat_pct')}/100"), ("Sell price incl. tax", "={sp}+{vat}")]
    keys = ["a", "b", "dc", "imp", "log", "oh", "cg", "wr", "cbf", "m", "bc", "fc", "ctc", "sp", "pf", "vat", "spv"]
    ref = {k: f"B{y + 1 + i}" for i, k in enumerate(keys)}
    for i, (lab, f) in enumerate(calc):
        r = y + 1 + i
        s[f"A{r}"] = lab; s[f"A{r}"].font = BODY
        s[f"B{r}"] = f.format(**ref)
        s[f"B{r}"].number_format = "0.0%" if keys[i] == "m" else "#,##0.000"
        s[f"B{r}"].font = BOLD if keys[i] in ("ctc", "sp", "pf") else BODY
    t = y + len(calc) + 3
    s[f"A{t}"] = "Margin options"; s[f"A{t}"].font = BOLD
    s[f"A{t + 1}"] = "Margin"; s[f"B{t + 1}"] = f"Sell price excl. tax ({cur})"; s[f"C{t + 1}"] = f"Profit ({cur})"
    for c in ("A", "B", "C"):
        s[f"{c}{t + 1}"].font = BOLD
    for j, mg in enumerate([0.08, 0.10, 0.12, 0.15, 0.18, 0.20]):
        r = t + 2 + j
        s[f"A{r}"] = mg; s[f"A{r}"].number_format = "0%"; s[f"A{r}"].font = BLUE
        s[f"B{r}"] = f"={ref['ctc']}/(1-A{r})"; s[f"C{r}"] = f"=B{r}-{ref['ctc']}"
        s[f"B{r}"].number_format = s[f"C{r}"].number_format = "#,##0.000"
    s[f"A{t + 9}"] = "Below minimum margin?"; s[f"B{t + 9}"] = f'=IF({R("margin_pct")}<{R("margin_floor_pct")},"Yes - needs approval","No")'
    s[f"A{t + 10}"] = "Note: bond and finance costs are scaled on the target-margin sell price; other margin options reuse the same cost to company."
    lc = region.get("local_currency")
    if lc and lc != cur:
        u = t + 12
        s[f"A{u}"] = f"Local currency ({lc})"; s[f"A{u}"].font = BOLD
        s[f"A{u + 1}"] = f"{lc} per {cur} (Region sheet)"; s[f"B{u + 1}"] = region["local_rate"]; s[f"B{u + 1}"].font = BLUE
        s[f"A{u + 2}"] = f"Sell price excl. tax ({lc})"; s[f"B{u + 2}"] = f"={ref['sp']}*B{u + 1}"
        s[f"A{u + 3}"] = f"Sell price incl. tax ({lc})"; s[f"B{u + 3}"] = f"={ref['spv']}*B{u + 1}"
        for k in (u + 2, u + 3):
            s[f"B{k}"].number_format = "#,##0.00"
    if region.get("selected"):
        s["D1"] = f"Price book: {region.get('region')} · {picked or region.get('selected')}"; s["D1"].font = BOLD
    s.column_dimensions["A"].width = 52; s.column_dimensions["B"].width = 22; s.column_dimensions["C"].width = 18
    wb.active = 1
    wb.save(a.out)

    # Same arithmetic in Python for the dashboard summary
    sup = sum((l["qty"] or 0) * (l["unit_supply"] or 0) for l in lines)
    ins = sum((l["qty"] or 0) * (l["unit_install"] or 0) for l in lines)
    imp_lines = [l for l in lines if l["imported"] == "Yes"]
    imp = sum((l["qty"] or 0) * (l["unit_supply"] or 0) for l in imp_lines)
    duty = sum((l["qty"] or 0) * (l["unit_supply"] or 0) * (l["duty_pct"] or 0) for l in imp_lines) / 100
    dc = sup + ins
    log = imp * (rates["freight_pct"] + rates["insurance_pct"]) / 100 + duty
    oh, cg, wr = (dc * rates[k] / 100 for k in ("overhead_pct", "contingency_pct", "warranty_pct"))
    cbf = dc + log + oh + cg + wr
    m = rates["margin_pct"] / 100
    bc = cbf / (1 - m) * rates["bond_pct"] / 100 * rates["bg_commission_pct"] / 100 * rates["duration_months"] / 12 if m < 1 else 0
    fc = cbf * rates["finance_pct_month"] / 100 * rates["finance_months"]
    ctc = cbf + bc + fc
    sp = ctc / (1 - m) if m < 1 else 0
    out = {"currency": cur, "price_book": {**region, "selected": picked or region.get("selected")}, "direct_supply": round(sup, 3),
           "direct_install": round(ins, 3), "imported_equipment": round(imp, 3), "duty": round(duty, 3), "logistics": round(log, 3),
           "overheads": round(oh, 3), "contingency": round(cg, 3), "warranty": round(wr, 3), "bond_cost": round(bc, 3),
           "finance_cost": round(fc, 3), "cost_to_company": round(ctc, 3), "margin_pct": rates["margin_pct"],
           "sell_price_excl_vat": round(sp, 3), "vat_pct": rates["vat_pct"], "sell_price_incl_vat": round(sp * (1 + rates["vat_pct"] / 100), 3),
           "profit": round(sp - ctc, 3), "below_floor": rates["margin_pct"] < rates["margin_floor_pct"],
           "margin_options": [{"margin_pct": int(g * 100), "sell_price": round(ctc / (1 - g), 3), "profit": round(ctc / (1 - g) - ctc, 3)} for g in (0.08, 0.10, 0.12, 0.15, 0.18, 0.20)],
           "duty_by_line": [{"code": l["code"], "origin": l["origin"], "duty_pct": l["duty_pct"]} for l in imp_lines],
           "lines": len(lines), "missing_prices": missing, "rates_used": {k: rates[k] for k in DEFAULT_RATES},
           "rates_not_cached": missing_rates, "out": a.out}
    if lc and lc != cur:
        out.update(local_currency=lc, local_rate=region["local_rate"], sell_price_excl_vat_local=round(sp * region["local_rate"], 2),
                   sell_price_incl_vat_local=round(sp * (1 + rates["vat_pct"] / 100) * region["local_rate"], 2))
    if book_path != a.pricebook:
        shutil.rmtree(os.path.dirname(book_path), ignore_errors=True)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
