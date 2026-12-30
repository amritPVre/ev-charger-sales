---
name: ev-account-brief
description: >
  This skill should be used when someone asks to "run the EV account brief for <company>", "brief me on
  <company>", "research <company> for EV chargers", "prep me for a meeting with <company>", "draft
  outreach to <company> about EV charging", or wants an Arabic or other-language version, a follow-up or
  a site survey checklist for an EV charger prospect anywhere. It researches one organisation, estimates
  its charger need, drafts outreach, and shows an account dashboard with next-step buttons.
metadata:
  version: "0.3.0"
---

# EV account brief and outreach

Research one prospect, work out why and how it might buy EV charging, draft the first outreach, and show an EV sales account dashboard.

Read before starting:
- `references/outreach-playbook.md`: angles by segment, email and LinkedIn rules, other languages, follow-ups, survey checklist
- `references/data-store.md`: company profile (what may be claimed and cited) and the lead log
- `references/dashboard-kit.md`: required dashboard layout (read before rendering)
- `references/markets/`: the country's market pack, if there is one

## 1. Identify the account

Take the company and site from the request. If the name is ambiguous, pick the most likely match, say which in one line, and carry on. Read the company's lead log entry if one exists (signal, status, history).

## 2. Research (5–10 searches; open the key pages)

With a dated source for each, find:
- What the organisation does locally and its sites in the target area (local unit, site type, parking or depot).
- Triggers from the last 12 months: new sites, expansions, fleet news, net-zero commitments, EV or solar moves, tenders.
- How it buys: public tender, its own portal or vendor registration, or through a facility-management contractor.
- Who to approach, by role. Name people only from official pages or news, and never guess emails or phones.

If a lead-data connector (Apollo.io, ZoomInfo, Lusha, Clay) is connected, use it to confirm the company's details and find role-based contacts. Note what it confirmed.

## 3. Work out the opportunity

- **Segment and angle** (from the playbook).
- **Fit score** using the lead finder rubric: trigger 30, fit 25, location 15, timing 15, access 15.
- **Charger need** (`est.`), with its assumptions, and matching catalog products. To find them, run `python scripts/catalog.py search --category "DC charger" --min-kw 100 --max-kw 180 --connector CCS2` or similar, adding `--extra products.json` with the store's added products.
- **Grid step:** a point-of-connection check and utility approval come before final sizing.

## 4. Draft outreach

Write a first-touch email (subject plus 80–120 words) and a LinkedIn connection note (under 300 characters), following the playbook. Put both in the reply below the dashboard as plain text the rep can copy. Use the company profile for the signature. Keep unfilled fields in brackets and say so.

## 5. Dashboard (dashboard-kit.md)

- **Meta row:** `EV sales · Account brief` and `<company> · as of <date> · <n> sources`.
- **KPI tiles:** Fit score (tier) · Signals found · Sites in target area · Charger need (est.).
- **Breakdown:** fit-score factors against their maximums.
- **Rows:** each "why now" signal (dated, linked, recency chip), the recommended approach (channel, roles, opening angle), and the charger estimate with suggested products.
- **Action bar:** `Intro deck ↗` (primary) → `Build the EV intro deck for <company>, <site>` · `Other language ↗` → `Write the <language> version of the EV outreach email to <company>` (use Arabic by default in Arabic-speaking markets) · `Follow-up 2 ↗` → `Draft follow-up 2 for the EV outreach to <company>` · `Add to tracker ↗` → `Add <company> (<segment>, <site>) to the EV tracker as a new lead with fit score <n>`.

After the dashboard: the drafts, then one or two sentences on the best next move.

## 6. Update the log

Merge the lead (status unchanged unless the rep says otherwise; set last_seen). If the company wasn't in the log, add it with status `shown` and run_id `brief-<date>`.

## Guardrails

No invented facts, figures, contacts or quotes. Never present bids as wins, or name a client unless the profile allows it. Domestic prospects are organisations, never private individuals. Drafts only: send or create email drafts only on request, through a connected email tool, after confirming the recipient.
