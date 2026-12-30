---
name: ev-lead-finder
description: >
  This skill should be used when someone asks to "run the EV lead finder", "find EV charger leads",
  "find commercial leads" or "find domestic leads" for chargers, "who should we pitch EV chargers to in
  <city>", "find fleet / hotel / mall leads for chargers", or wants scored prospects for EV charger
  installation in any city or region worldwide. It researches dated public signals within a look-back
  window, never repeats a lead already in the company's lead log, breaks leads down by local area, and
  shows a dashboard with next-step buttons.
metadata:
  version: "0.3.0"
---

# EV lead finder

Find organisations likely to buy EV charger installation, back each one with a dated public source, score them, skip anything already logged, and show an EV sales dashboard. Then update the lead log.

Read before starting:
- `references/data-store.md`: finding, reading and updating the lead log
- `references/location-guide.md`: any city, local breakdown units, market context
- `references/signals-and-scoring.md`: segments, search bank, scoring, evidence rules
- `references/dashboard-kit.md`: required dashboard layout (read before rendering)
- `references/markets/`: market packs such as `oman.md`, if one exists for the country

## 1. Set the scope (state it in one line, don't stop to ask)

- **Location:** the city or region in the request. If none, use `home_locations` from the store. If there's no store either, ask once.
- **Mode:**
  - **Commercial:** businesses and institutions with their own sites or fleets.
  - **Domestic:** organisations that reach homeowners (EV dealers, villa developers and compounds, real-estate agents, facility-management firms, rooftop-solar installers, electrical contractors). Never individual homeowners.
  - **Both** (default unless the request or settings say otherwise).
- **Look-back window:** the user's number if they give one. Otherwise run `python scripts/store_tools.py lookback settings.json`, which gives 6 months on the company's first run and 3 months after that. Only signals dated inside the window count. Drop older ones and say how many were dropped.
- **List size:** default 15, max 25.

## 2. Load the lead log (required)

Read the store's `leads` collection, or the attached `EV Sales Data.xlsx`, into `known.json`. If there's no log at all and this isn't a first run, ask for it before searching. Run without it only if the user says so, and then label every lead "not checked against the log".

## 3. Research

1. If the country is new to this company, build the market context first (location-guide.md).
2. Run 1–2 searches for EV news in the location within the window, then 2–3 searches per segment in scope from the search bank. Add the year or month to queries so results stay inside the window.
3. Keep only candidates with a dated public source that sits inside the window and supports a concrete signal. For each, record: company, domain if known, location, sublocation (local unit), segment, mode, signal (own words, 15 words max), source_url, source_date.
4. Aim for about 1.5× the list size, then run `python scripts/store_tools.py dedupe candidates.json known.json`:
   - `new`: keep.
   - `returning`: keep, labelled "Returning: new signal". The previous signal is shown too.
   - `repeats`: drop. Report the count.

## 4. Validate (optional, when a lead-data connector is connected)

If Apollo.io, ZoomInfo, Lusha, Clay or a similar connector is available, look up the top leads to confirm the company exists, its website, size and location. Record `validated_by` and drop any lead the connector shows doesn't fit (closed, wrong country). Without a connector, say once that leads are validated by public sources only. Never ask for API keys in chat.

## 5. Score and render

Score each lead with the rubric, set the tier, estimate the charger need (`est.`) and list the roles to approach. Then render the dashboard as dashboard-kit.md describes:

- **Meta row:** `EV sales · Lead finder` and `<location> · <mode> · last <n> months · as of <date> · <n> sources`.
- **KPI tiles:** New leads · Hot leads · Skipped as repeats · Top area (sublocation with most leads).
- **Breakdown:** leads by sublocation, labelled with the local unit (for example "Leads by wilayat").
- **Filter chips:** `hot`, `commercial`, `domestic`, plus up to 2 segment tags.
- **One row per lead:** company, segment badge, sublocation, signal with dated source link, `Returning` badge if applicable, `Validated` badge if a connector confirmed it, and a tier/score chip. Buttons:
  - `Brief ↗` → `Run the EV account brief for <Company>, <sublocation>, <location> – signal: <signal>`
  - `Intro deck ↗` → `Build the EV intro deck for <Company>, <sublocation>, <location> – signal: <signal>`
  - `Add to tracker ↗` → `Add <Company> (<segment>, <sublocation>) to the EV tracker as a new lead from the lead finder, signal: <signal>, source <url>`
- **Action bar:**
  - `Export leads (xlsx) ↗` (primary) → `Export these EV lead finder results to an Excel file in tracker format`
  - `Find more ↗` → `Run the EV lead finder for <next sublocation or mode not covered>`
  - `Check tenders ↗` → `Run the EV tender radar for <location>`
  - `Open pipeline ↗` → `Show the EV pipeline dashboard`

After the dashboard, add 2–4 sentences: the strongest pattern, thin segments or areas, how many repeats or old signals were skipped, and one first move.

## 6. Update the lead log (every run, no exceptions)

Write the new leads (status `shown`), merge the returning ones, write `runs/<date>-<location-slug>`, and merge the settings (`first_run_done: true`, `last_lead_run`). This follows data-store.md. In workbook mode, send the updated `EV Sales Data.xlsx`. Confirm in one line, for example `Lead log updated: 12 new, 3 returning, 9 skipped as repeats.`

## Button follow-ups

- **Export / Add to tracker:** write rows with `python scripts/export_rows.py --kind pipeline --in leads.json --out "EV leads <date>.xlsx" --prefix LF` and send the file. Merge the lead's status to `added` in the log. The team's tracker itself is only changed by the user.

## Guardrails

- No invented companies, figures, dates or contacts; anything a source doesn't give is `not stated`.
- Never search for, list or profile private individuals. Name people only from official company pages or news, and never guess emails or phone numbers.
- Never present the company's bids or quotes as completed projects.
