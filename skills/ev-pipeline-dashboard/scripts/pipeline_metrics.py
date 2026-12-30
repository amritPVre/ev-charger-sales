#!/usr/bin/env python3
"""Compute EV pipeline metrics from the tracker workbook (or a CSV export).

Usage:
  python pipeline_metrics.py "EV Pipeline Tracker.xlsx" [--today 2026-12-22] [--out metrics.json]

Reads the "Pipeline" sheet (and "Tenders" if present). Column names are matched loosely,
so small header changes still work. Rows with no Company, or a Lead ID starting with "EX-"
(the template's example row), are ignored. Prints JSON.
"""
import argparse
import datetime as dt
import json
import math
import re
import sys

import pandas as pd

STAGES = ["New", "Contacted", "Site survey", "Quoted", "Negotiation", "Won", "Lost", "On hold"]
DEFAULT_PROB = {"New": 10, "Contacted": 15, "Site survey": 30, "Quoted": 50,
                "Negotiation": 70, "Won": 100, "Lost": 0, "On hold": 5}
CLOSED = {"Won", "Lost"}
GRID_WAIT = {"POC capacity check", "Load approval applied"}

PIPE_COLS = {
    "lead_id": ["lead id", "id"], "company": ["company", "account", "client"],
    "segment": ["segment"], "site": ["site / wilayat", "site", "wilayat", "location"],
    "source": ["source"], "stage": ["stage", "status"], "value": ["est. value", "est. value (omr)", "value (omr)", "est value", "value"],
    "prob": ["probability %", "probability"], "owner": ["owner", "rep", "salesperson"],
    "last_contact": ["last contact", "last contacted"], "next_action": ["next action"],
    "next_date": ["next action date", "next step date", "follow-up date"],
    "poc": ["poc / utility status", "poc / nama status", "poc status", "nama status"], "created": ["created", "date created"],
    "charger_mix": ["charger mix", "chargers"],
}
TENDER_COLS = {
    "ref": ["tender ref", "ref", "tender no"], "entity": ["entity", "issuer"], "title": ["title"],
    "closing": ["closing date", "closing"], "fit": ["fit score", "fit"], "decision": ["decision"],
    "status": ["status"], "owner": ["owner"], "link": ["link", "url"],
}


def match_cols(df, spec):
    norm = {re.sub(r"\s+", " ", str(c)).strip().lower(): c for c in df.columns}
    out = {}
    for key, names in spec.items():
        for n in names:
            if n in norm:
                out[key] = norm[n]
                break
    return out


def clean_str(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return ""
    return str(v).strip()


def to_num(v):
    try:
        f = float(str(v).replace(",", "").replace("OMR", "").replace("USD", "").replace("AED", "").replace("SAR", "").strip())
        return None if math.isnan(f) else f
    except (TypeError, ValueError):
        return None


def to_date(v):
    if v is None or (isinstance(v, float) and math.isnan(v)) or v == "":
        return None
    try:
        d = pd.to_datetime(v, dayfirst=True, errors="coerce")
    except Exception:
        return None
    return None if pd.isna(d) else d.date()


def norm_stage(s):
    s = clean_str(s).lower()
    for st in STAGES:
        if s == st.lower():
            return st
    if "survey" in s:
        return "Site survey"
    if "quot" in s or "proposal" in s or "offer" in s:
        return "Quoted"
    if "nego" in s:
        return "Negotiation"
    if "hold" in s:
        return "On hold"
    if "contact" in s:
        return "Contacted"
    if s in ("won", "closed won", "awarded"):
        return "Won"
    if s in ("lost", "closed lost", "dropped"):
        return "Lost"
    return "New" if not s else s.title()


def load(path, sheet):
    if path.lower().endswith(".csv"):
        return pd.read_csv(path) if sheet == "Pipeline" else None
    xl = pd.ExcelFile(path)
    names = {n.lower(): n for n in xl.sheet_names}
    if sheet.lower() in names:
        return xl.parse(names[sheet.lower()])
    if sheet == "Pipeline":
        return xl.parse(xl.sheet_names[0])
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--today")
    ap.add_argument("--out")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()

    df = load(a.path, "Pipeline")
    if df is None or df.empty:
        print(json.dumps({"error": "No Pipeline sheet or no rows found"}))
        sys.exit(0)
    c = match_cols(df, PIPE_COLS)
    if "company" not in c:
        print(json.dumps({"error": "No Company column found", "columns": [str(x) for x in df.columns]}))
        sys.exit(0)

    leads = []
    for _, r in df.iterrows():
        g = lambda k: r[c[k]] if k in c else None
        company = clean_str(g("company"))
        lead_id = clean_str(g("lead_id"))
        if not company or lead_id.upper().startswith("EX-"):
            continue
        stage = norm_stage(g("stage"))
        value = to_num(g("value"))
        prob = to_num(g("prob"))
        if prob is not None and prob <= 1:
            prob *= 100
        eff_prob = prob if prob is not None else DEFAULT_PROB.get(stage, 10)
        leads.append({
            "lead_id": lead_id, "company": company, "segment": clean_str(g("segment")) or "Unassigned",
            "site": clean_str(g("site")), "source": clean_str(g("source")), "stage": stage,
            "value": value, "prob": eff_prob, "weighted": (value or 0) * eff_prob / 100,
            "owner": clean_str(g("owner")) or "Unassigned", "last_contact": to_date(g("last_contact")),
            "next_action": clean_str(g("next_action")), "next_date": to_date(g("next_date")),
            "poc": clean_str(g("poc")), "charger_mix": clean_str(g("charger_mix")),
        })

    open_ = [l for l in leads if l["stage"] not in CLOSED]
    won = [l for l in leads if l["stage"] == "Won"]
    lost = [l for l in leads if l["stage"] == "Lost"]
    week = today + dt.timedelta(days=7)
    month_end = (today.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)

    attention = []
    for l in open_:
        reasons = []
        sev = 0
        if l["next_date"] and l["next_date"] < today:
            reasons.append(f"next action overdue {(today - l['next_date']).days}d")
            sev = max(sev, 3)
        if not l["last_contact"] or (today - l["last_contact"]).days > 14:
            d = "no contact logged" if not l["last_contact"] else f"no contact {(today - l['last_contact']).days}d"
            reasons.append(d)
            sev = max(sev, 2)
        if l["stage"] == "Quoted" and l["last_contact"] and (today - l["last_contact"]).days > 7:
            reasons.append("quote awaiting reply")
            sev = max(sev, 2)
        if l["poc"] in GRID_WAIT:
            reasons.append(f"waiting on grid: {l['poc']}")
            sev = max(sev, 1)
        if not l["next_date"]:
            reasons.append("no next action date")
            sev = max(sev, 1)
        if reasons:
            attention.append({"lead_id": l["lead_id"], "company": l["company"], "stage": l["stage"],
                              "owner": l["owner"], "value": l["value"], "severity": sev,
                              "reasons": reasons, "next_action": l["next_action"]})
    attention.sort(key=lambda x: (-x["severity"], -(x["value"] or 0)))

    def group(key):
        out = {}
        for l in open_:
            k = l[key]
            o = out.setdefault(k, {"count": 0, "value": 0.0, "weighted": 0.0, "overdue": 0})
            o["count"] += 1
            o["value"] += l["value"] or 0
            o["weighted"] += l["weighted"]
            if l["next_date"] and l["next_date"] < today:
                o["overdue"] += 1
        return out

    by_stage = []
    for st in STAGES:
        rows = [l for l in leads if l["stage"] == st]
        by_stage.append({"stage": st, "count": len(rows), "value": round(sum(l["value"] or 0 for l in rows))})

    tenders = None
    tdf = load(a.path, "Tenders")
    if tdf is not None and not tdf.empty:
        tc = match_cols(tdf, TENDER_COLS)
        tl = []
        for _, r in tdf.iterrows():
            g = lambda k: r[tc[k]] if k in tc else None
            ref, title = clean_str(g("ref")), clean_str(g("title"))
            if not (ref or title) or ref.upper().startswith("EX-"):
                continue
            status = clean_str(g("status")) or "Reviewing"
            closing = to_date(g("closing"))
            if status in ("Won", "Lost", "Cancelled"):
                continue
            tl.append({"ref": ref, "entity": clean_str(g("entity")), "title": title,
                       "closing": closing.isoformat() if closing else None,
                       "days_left": (closing - today).days if closing else None,
                       "fit": to_num(g("fit")), "decision": clean_str(g("decision")) or "Pending",
                       "status": status, "owner": clean_str(g("owner")), "link": clean_str(g("link"))})
        active = [t for t in tl if t["status"] != "Submitted" and (t["days_left"] is None or t["days_left"] >= 0)]
        active.sort(key=lambda t: (t["days_left"] is None, t["days_left"] if t["days_left"] is not None else 0))
        tenders = {"active": len(active),
                   "closing_7d": sum(1 for t in active if t["days_left"] is not None and t["days_left"] <= 7),
                   "submitted": sum(1 for t in tl if t["status"] == "Submitted"),
                   "list": active[:10]}

    issues = {"missing_value": sum(1 for l in open_ if l["value"] is None),
              "missing_owner": sum(1 for l in open_ if l["owner"] == "Unassigned"),
              "missing_next_date": sum(1 for l in open_ if not l["next_date"])}

    res = {
        "as_of": today.isoformat(), "source_file": a.path,
        "totals": {
            "leads": len(leads), "open": len(open_),
            "open_value": round(sum(l["value"] or 0 for l in open_)),
            "weighted_value": round(sum(l["weighted"] for l in open_)),
            "won": len(won), "lost": len(lost),
            "won_value": round(sum(l["value"] or 0 for l in won)),
            "win_rate_pct": round(100 * len(won) / (len(won) + len(lost))) if (won or lost) else None,
            "overdue": sum(1 for l in open_ if l["next_date"] and l["next_date"] < today),
            "due_7d": sum(1 for l in open_ if l["next_date"] and today <= l["next_date"] <= week),
            "stale_14d": sum(1 for l in open_ if not l["last_contact"] or (today - l["last_contact"]).days > 14),
            "quotes_waiting": sum(1 for l in open_ if l["stage"] == "Quoted" and l["last_contact"] and (today - l["last_contact"]).days > 7),
            "grid_waiting": sum(1 for l in open_ if l["poc"] in GRID_WAIT),
            "actions_by_month_end": sum(1 for l in open_ if l["next_date"] and today <= l["next_date"] <= month_end),
        },
        "by_stage": by_stage,
        "by_owner": {k: {kk: round(vv) for kk, vv in v.items()} for k, v in group("owner").items()},
        "by_segment": {k: {kk: round(vv) for kk, vv in v.items()} for k, v in group("segment").items()},
        "attention": attention[:12], "attention_total": len(attention),
        "tenders": tenders, "data_issues": issues,
        "notes": ["Weighted value = est. value x probability (stage default when Probability % is blank).",
                  "Win rate counts all Won and Lost rows in the tracker."],
    }
    text = json.dumps(res, indent=2, default=str)
    if a.out:
        open(a.out, "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
