---
name: ev-tender-radar
description: >
  This skill should be used when someone asks to "run the EV tender radar", "check tenders", "any EV
  charger tenders in <country or city>", "tenders closing this week", "go/no-go for tender <ref>",
  "should we bid on this tender", or shares a tender notice for EV chargers or charging stations
  anywhere. It finds and scores open tenders on the country's public and company portals, tracks
  deadlines, and runs go/no-go checks, shown as a dashboard with next-step buttons.
metadata:
  version: "0.3.0"
---

# EV tender radar

Find open tenders where the company can bid for EV charger supply and installation, rank them by fit and deadline, and show an EV sales dashboard. A second mode runs a go/no-go check on one tender.

Read before starting:
- `references/tender-sources.md`: finding portals for any country, keywords, fields, fit score, go/no-go checklist
- `references/markets/`: a market pack for the country, if there is one (for example `oman.md`)
- `references/data-store.md`: company profile and settings
- `references/dashboard-kit.md`: required dashboard layout (read before rendering)

Pick the mode: **Radar** (a list of tenders) or **Go/no-go** (one named tender, or a notice the user shared).

## Radar mode

1. **Scope.** Default to the home country from settings, covering tenders open now or published in the last 30 days, with charging in full or partial scope. Narrow it if the user names a city, entity or window. State the scope in one line.
2. **Collect.** Search the portals and issuers from tender-sources.md (or the market pack), in English plus the local language. Include notices the user attached first. Capture the listed fields and never invent a date, ref, fee or bond: write `not stated`.
3. **Compare with the tracker.** If the team's tracker (Tenders sheet) is attached or reachable through a connector, mark tenders already there as `Tracked`, with their decision.
4. **Score.** Apply the fit score, and compute days to closing from today's date.
5. **Dashboard** (dashboard-kit.md):
   - **Meta row:** `EV sales · Tender radar` and `<country/area> · <window> · as of <date> · <n> sources`.
   - **KPI tiles:** Open tenders · Closing in 7 days or less · Strong fit (70+) · Not yet tracked.
   - **Breakdown:** tenders by days to closing (≤7, 8–14, 15–30, 30+ or not stated).
   - **Filter chips:** `closing-soon`, `strong-fit`, `untracked`.
   - **One row per tender, by closing date:** title, entity badge, ref, closing date, one-line scope, source link, days-left chip (danger ≤7, warning ≤14) and fit score. Buttons:
     - `Go/no-go ↗` → `Run an EV go/no-go check for tender <ref> – <title> (<entity>), closing <date>, link <url>`
     - `Questions ↗` → `Draft pre-bid clarification questions for EV tender <ref> – <title> (<entity>)`
     - `Tech offer ↗` → `Build the EV technical offer for tender <ref> – <title> (<entity>)`
   - **Action bar:** `Export tenders (xlsx) ↗` (primary) · `Weekly radar ↗` → `Set up a scheduled task that runs the EV tender radar every week` · `Find leads ↗` → `Run the EV lead finder` · `Open pipeline ↗` → `Show the EV pipeline dashboard`.

   With no tenders found, still render the dashboard with zeros and list the sources checked, plus any that couldn't be read.

## Go/no-go mode

1. Get the details from the message, an attached notice or document, or the issuer page. Rate what's missing as `Risk – document needed`.
2. Rate every checklist item Pass, Risk or Fail, citing the section or source.
3. Recommend Go, Go with conditions, or No-go, with 2–3 deciding reasons.
4. **Dashboard:**
   - **KPI tiles:** Recommendation · Fit score · Days to closing · Items at risk.
   - **Breakdown:** Pass / Risk / Fail counts.
   - **Rows:** one per checklist item, with a chip and a one-line reason.
   - **Action bar:** `Questions ↗` (primary) · `Tech offer ↗` · `Costing ↗` → `Run the EV costing for tender <ref>` · `Compliance matrix ↗` → `Build a compliance matrix for EV tender <ref> from its technical specification`.

## Follow-ups

- **Export:** run `python scripts/export_rows.py --kind tenders --in tenders.json --out "EV tenders <date>.xlsx"` and send the file. The user pastes the rows into their tracker.
- **Weekly radar:** use the session's scheduling tool if there is one. Otherwise say it can't be scheduled from here.

## Guardrails

Only report tenders backed by a source; a tender seen only in the news is labelled `news only – verify`. Never register, buy documents, submit anything or contact the issuer. Never present bids or quotes as completed projects.
