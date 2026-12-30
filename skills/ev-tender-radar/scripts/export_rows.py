#!/usr/bin/env python3
"""Write leads or tenders to an .xlsx whose columns match the EV Pipeline Tracker,
so a rep can paste the rows straight into the tracker (paste at column A of the first empty row).

Usage:
  python export_rows.py --kind pipeline --in rows.json --out "EV leads 2026-12-22.xlsx"
  python export_rows.py --kind tenders  --in rows.json --out "EV tenders 2026-12-22.xlsx"

rows.json is a JSON list of objects. Keys may be the tracker headers (e.g. "Company",
"Site / wilayat") or snake_case equivalents (company, site, wilayat, segment, source, stage,
charger_mix, qty, est_value_omr, probability, owner, last_contact, next_action,
next_action_date, poc_status, created, notes, contact_role, contact_name, lead_id).
For tenders: tender_ref, entity, title, published, closing_date, prebid, bid_bond,
fit_score, decision, status, owner, link, notes.
Missing Lead IDs are generated as <prefix>-<yymmdd>-<nn> (prefix from --prefix, default LF).
"""
import argparse
import datetime as dt
import json
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

PIPELINE = ["Lead ID", "Company", "Segment", "Site / wilayat", "Contact role", "Contact name",
            "Source", "Stage", "Charger mix", "Qty", "Est. value", "Probability %",
            "Owner", "Last contact", "Next action", "Next action date", "POC / utility status",
            "Created", "Notes"]
TENDERS = ["Tender ref", "Entity", "Title", "Published", "Closing date", "Pre-bid / site visit",
           "Bid bond", "Fit score", "Decision", "Status", "Owner", "Link", "Notes"]

ALIASES = {
    "lead_id": "Lead ID", "id": "Lead ID", "company": "Company", "segment": "Segment",
    "site": "Site / wilayat", "wilayat": "Site / wilayat", "location": "Site / wilayat",
    "contact_role": "Contact role", "contact_name": "Contact name", "source": "Source",
    "stage": "Stage", "charger_mix": "Charger mix", "chargers": "Charger mix", "qty": "Qty",
    "est_value_omr": "Est. value", "value": "Est. value", "value_omr": "Est. value",
    "probability": "Probability %", "owner": "Owner", "last_contact": "Last contact",
    "next_action": "Next action", "next_action_date": "Next action date",
    "poc_status": "POC / utility status", "created": "Created", "notes": "Notes",
    "tender_ref": "Tender ref", "ref": "Tender ref", "entity": "Entity", "title": "Title",
    "published": "Published", "closing_date": "Closing date", "closing": "Closing date",
    "prebid": "Pre-bid / site visit", "site_visit": "Pre-bid / site visit", "bid_bond": "Bid bond",
    "fit_score": "Fit score", "fit": "Fit score", "decision": "Decision", "status": "Status",
    "link": "Link", "url": "Link",
}
DATE_COLS = {"Last contact", "Next action date", "Created", "Published", "Closing date"}


def norm_key(k, headers):
    if k in headers:
        return k
    low = {h.lower(): h for h in headers}
    if k.lower() in low:
        return low[k.lower()]
    return ALIASES.get(re.sub(r"[^a-z0-9]+", "_", k.lower()).strip("_"))


def to_date(v):
    if v in (None, ""):
        return None
    if isinstance(v, (dt.date, dt.datetime)):
        return v
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return dt.datetime.strptime(str(v).strip(), fmt).date()
        except ValueError:
            pass
    return str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["pipeline", "tenders"], required=True)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--prefix", default="LF")
    a = ap.parse_args()

    headers = PIPELINE if a.kind == "pipeline" else TENDERS
    rows = json.load(open(a.inp, encoding="utf-8"))
    today = dt.date.today()

    wb = Workbook()
    ws = wb.active
    ws.title = "Pipeline" if a.kind == "pipeline" else "Tenders"
    hdr_font = Font(name="Arial", bold=True, color="FFFFFF")
    hdr_fill = PatternFill("solid", fgColor="1F3A5F")
    body = Font(name="Arial")
    ws.append(headers)
    for c in ws[1]:
        c.font, c.fill = hdr_font, hdr_fill
        c.alignment = Alignment(vertical="center", wrap_text=True)

    for i, r in enumerate(rows, start=1):
        rec = {}
        for k, v in r.items():
            h = norm_key(k, headers)
            if h:
                rec[h] = v
        if a.kind == "pipeline":
            defaults = {"Lead ID": f"{a.prefix}-{today:%y%m%d}-{i:02d}", "Stage": "New", "Created": today}
        else:
            defaults = {"Decision": "Pending", "Status": "Reviewing"}
        for h, v in defaults.items():
            if rec.get(h) in (None, ""):
                rec[h] = v
        line = []
        for h in headers:
            v = rec.get(h)
            line.append(to_date(v) if h in DATE_COLS else v)
        ws.append(line)

    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = body
            if isinstance(c.value, (dt.date, dt.datetime)):
                c.number_format = "dd-mmm-yyyy"
        for c in row:
            if headers[c.column - 1] == "Est. value":
                c.number_format = "#,##0"
    for idx, h in enumerate(headers, start=1):
        width = 34 if h in ("Company", "Title", "Notes", "Next action", "Link") else 16
        ws.column_dimensions[ws.cell(1, idx).column_letter].width = width
    ws.freeze_panes = "A2"
    wb.save(a.out)
    print(json.dumps({"written": len(rows), "out": a.out, "sheet": ws.title}))


if __name__ == "__main__":
    main()
