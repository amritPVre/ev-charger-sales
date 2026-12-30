#!/usr/bin/env python3
"""High-level client financials for EV charging (2-3 slides), from a handful of inputs.

  python client_financials.py inputs.json [--slides slides.json]

inputs.json (anything missing falls back to the defaults below, which are labelled as assumptions):
{ "client": "Example Mall", "currency": "OMR", "use_case": "public_paid",   # public_paid | staff_free | fleet | guest
  "capex": 52000,                                                            # from the offer / costing
  "chargers": [{"type": "DC", "power_kw": 120, "qty": 2}, {"type": "AC", "power_kw": 22, "qty": 6}],
  "usage": "base",                                                           # low | base | high (or give sessions_per_day per charger)
  "sell_price_per_kwh": 0.120, "energy_cost_per_kwh": 0.030,
  "om_per_year": 1500, "platform_per_year": 400, "life_years": 10, "discount_rate_pct": 8, "days_per_year": 360,
  "emission_factor_kg_per_kwh": null,
  "fleet": {"vehicles": 20, "km_per_day": 120, "kwh_per_km": 0.18, "fuel_l_per_100km": 9, "fuel_price_per_l": 0.239} }
Prints the results; with --slides writes 3 deck-builder slides (KPIs, cash-flow chart, sensitivity table).
"""
import json
import sys

SESSIONS = {  # per charger per day: low, base, high (assumptions, shown on the slides)
    ("AC", "public_paid"): (1, 2, 4), ("DC", "public_paid"): (2, 5, 10),
    ("AC", "staff_free"): (0.8, 1, 1.5), ("DC", "staff_free"): (1, 2, 3),
    ("AC", "guest"): (0.5, 1, 1.5), ("DC", "guest"): (1, 2, 4),
    ("AC", "fleet"): (1, 1, 1), ("DC", "fleet"): (2, 3, 4)}


def kwh_per_session(kind, kw):
    if kind == "AC":
        return 15 if kw <= 7.4 else 20
    return 25 if kw <= 60 else 30 if kw <= 120 else 35 if kw <= 240 else 45


def npv(rate, flows):
    return sum(f / (1 + rate) ** i for i, f in enumerate(flows))


def irr(flows):
    lo, hi = -0.99, 1.0
    if npv(lo, flows) * npv(hi, flows) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(lo, flows) * npv(mid, flows) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def model(p, level):
    uc = p.get("use_case", "public_paid")
    days = p.get("days_per_year", 360)
    kwh = 0
    for c in p["chargers"]:
        kind = c.get("type", "AC").upper()
        spd = c.get("sessions_per_day")
        if spd is None or level != "base":
            lo, base, hi = SESSIONS.get((kind, uc), (1, 2, 3))
            spd = {"low": lo, "base": spd if spd is not None else base, "high": hi}[level]
        kwh += c["qty"] * spd * c.get("kwh_per_session", kwh_per_session(kind, c.get("power_kw", 22))) * days
    fleet = p.get("fleet")
    if uc == "fleet" and fleet:
        kwh = fleet["vehicles"] * fleet["km_per_day"] * fleet["kwh_per_km"] * days * {"low": 0.8, "base": 1, "high": 1.15}[level]
    sell = p.get("sell_price_per_kwh", 0) if uc == "public_paid" else 0
    revenue = kwh * sell
    energy = kwh * p.get("energy_cost_per_kwh", 0)
    fixed = p.get("om_per_year", 0) + p.get("platform_per_year", 0)
    fuel_saving = 0
    if uc == "fleet" and fleet:
        km = kwh / fleet["kwh_per_km"]
        fuel_saving = km * fleet["fuel_l_per_100km"] / 100 * fleet["fuel_price_per_l"]
    net = revenue + fuel_saving - energy - fixed
    life = p.get("life_years", 10)
    flows = [-p["capex"]] + [net] * life
    cum, payback = -p["capex"], None
    cumulative = [round(cum)]
    for yr in range(1, life + 1):
        prev = cum
        cum += net
        cumulative.append(round(cum))
        if payback is None and cum >= 0 and net > 0:
            payback = yr - 1 + (-prev / net)
    r = irr(flows) if net > 0 else None
    co2 = kwh * p["emission_factor_kg_per_kwh"] / 1000 if p.get("emission_factor_kg_per_kwh") else None
    return {"level": level, "kwh_per_year": round(kwh), "revenue": round(revenue), "fuel_saving": round(fuel_saving), "energy_cost": round(energy),
            "fixed_costs": round(fixed), "net_per_year": round(net), "payback_years": round(payback, 1) if payback else None,
            "npv": round(npv(p.get("discount_rate_pct", 8) / 100, flows)), "irr_pct": round(r * 100, 1) if r is not None else None,
            "cumulative": cumulative, "co2_t_per_year": round(co2, 1) if co2 else None}


def fmt(v, cur):
    return f"{cur} {v:,.0f}" if v is not None else "n/a"


def main():
    p = json.load(open(sys.argv[1]))
    cur = p.get("currency", "")
    lvl = p.get("usage", "base")
    res = {lv: model(p, lv) for lv in ("low", "base", "high")}
    b = res[lvl]
    out = {"inputs": p, "results": res, "headline": b}
    print(json.dumps(out, indent=1))
    if "--slides" in sys.argv:
        path = sys.argv[sys.argv.index("--slides") + 1]
        uc = p.get("use_case", "public_paid")
        first = "Annual charging revenue" if uc == "public_paid" else ("Annual fuel saving" if uc == "fleet" else "Annual energy delivered")
        firstv = fmt(b["revenue"], cur) if uc == "public_paid" else (fmt(b["fuel_saving"], cur) if uc == "fleet" else f"{b['kwh_per_year']:,} kWh")
        assumptions = [f"Investment {fmt(p['capex'], cur)} (from the offer)",
                       f"{b['kwh_per_year']:,} kWh a year at {lvl} usage",
                       (f"Selling price {cur} {p.get('sell_price_per_kwh', 0):.3f}/kWh; " if uc == "public_paid" else "") + f"electricity cost {cur} {p.get('energy_cost_per_kwh', 0):.3f}/kWh",
                       f"O&M and platform {fmt(b['fixed_costs'], cur)} a year; {p.get('life_years', 10)}-year life; {p.get('discount_rate_pct', 8)}% discount rate"]
        slides = [
            {"type": "section", "title": "Investment case", "number": ""},
            {"type": "kpis", "title": f"Investment summary for {p.get('client', 'the client')}", "kicker": "High-level estimate, to be refined after the site survey",
             "tiles": [{"label": "Investment", "value": fmt(p["capex"], cur), "note": "Supply, installation and commissioning"},
                       {"label": first, "value": firstv, "note": f"{lvl.capitalize()} usage case"},
                       {"label": "Simple payback", "value": f"{b['payback_years']} years" if b["payback_years"] else "n/a", "note": "Undiscounted"},
                       {"label": "Net per year", "value": fmt(b["net_per_year"], cur), "note": "After energy, O&M and platform"}],
             "items": assumptions},
            {"type": "chart", "title": "Cumulative cash position over the project life", "kicker": f"{cur}, {lvl} usage case",
             "chart": {"kind": "bar", "labels": [f"Y{i}" for i in range(len(b["cumulative"]))], "series": [{"name": "Cumulative cash", "values": b["cumulative"]}], "value_format": "#,##0"},
             "items": [f"Payback in about {b['payback_years']} years" if b["payback_years"] else "No payback within the project life at this usage",
                       f"NPV {fmt(b['npv'], cur)}" + (f", IRR {b['irr_pct']}%" if b["irr_pct"] is not None else "")] + ([f"About {b['co2_t_per_year']} t CO₂ avoided a year"] if b["co2_t_per_year"] else [])},
            {"type": "table", "title": "How usage changes the result", "kicker": "Sessions per charger per day are assumptions; the client's own data replaces them",
             "columns": ["Case", "Energy a year", "Net a year", "Payback", "NPV"],
             "rows": [[lv.capitalize(), f"{r['kwh_per_year']:,} kWh", fmt(r["net_per_year"], cur), f"{r['payback_years']} yrs" if r["payback_years"] else "n/a", fmt(r["npv"], cur)] for lv, r in res.items()],
             "note": "Estimates only. Regulated tariffs, the site's electricity tariff and actual usage decide the final figures."}]
        json.dump(slides, open(path, "w"), indent=1)


if __name__ == "__main__":
    main()
