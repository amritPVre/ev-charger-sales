---
name: ev-sales-setup
description: >
  This skill should be used when someone first uses the EV charger sales plugin, or asks to "set up
  the EV sales plugin", "set up my company profile", "connect lead tools", "upload our offer template",
  "change our currency or home cities", or "update our company details". It creates the company's EV
  sales data store (lead log, settings, products, prices), records the company profile, offers optional
  lead-data connectors and the company's own offer template, and shows a setup dashboard.
metadata:
  version: "0.3.0"
---

# EV sales setup

Get a company ready to use the EV charger sales skills in a few minutes. Ask only what's needed, keep the defaults visible, and leave the rest for later.

Read first: `references/data-store.md` and `references/dashboard-kit.md`.

## 1. Check what exists

Look for the data store (see data-store.md). If it exists, read `config/settings` and `config/profile` and go straight to the setup dashboard (step 5), showing what's done and what's missing.

## 2. Ask the essentials (one round)

Ask in one round, using the question tool if available (with options), or a short form otherwise:
- Company name and website
- Home country and the cities or regions you sell in
- Currency (default: the home country's currency)
- Default margin (default 15%) and minimum margin (default: none)
- Default modes for the lead finder: commercial, domestic or both (default both)

Then pick their region price book without a new question:
1. Run `python ../ev-costing/scripts/pricebook.py pick "<home country, state or city>"`.
2. Show the book and option it picked, for example "USA book, Texas" or "South Asia book (USD), Sri Lanka". Change it only if they correct you.

There are 10 books: Oman, UAE, KSA, Middle East (USD), India, South Asia (USD), Europe (EUR), UK, USA and Australia.

Don't ask for anything else now.

## 3. Create the store

- **Artifact tools available:** create an artifact from `assets/store-page.html`, titled `<Company> EV sales data`, declaring a database (`capabilities: {"db": {}}`). Then write `config/settings` and `config/profile`:
  - lookback_first_run_months 6
  - lookback_default_months 3
  - first_run_done false
  - connectors_offered true
  - region_book and region_option (from the pick above), price_book_source "plugin"
- **No artifact tools:** build `EV Sales Data.xlsx` with `python scripts/store_tools.py to-workbook store.json "EV Sales Data.xlsx"`, send it, and say it must be attached at the start of each run so leads aren't repeated.

## 4. Optional extras: offer, don't force

- **Lead connectors (optional, recommended).** Say they improve finding and validating leads, and that each needs its own paid account. Search the connector directory for Apollo.io, ZoomInfo, Lusha and Clay, and show the ones that exist as connect suggestions. Also suggest Microsoft 365 (or Google Drive) if the team keeps its tracker there, and their email tool for drafts. Note which ones are connected in the settings.
- **Offer template (optional).** Ask whether they want offers built on their own PowerPoint template. If yes:
  1. Ask them to attach it.
  2. Read its theme colours, fonts and layout names with the pptx skill.
  3. Save `offer_template: "company"`, the style (primary colour, accent, font) and a small logo (PNG under 100 KB) to the profile.
  4. Tell them the .pptx itself can't be stored, so they attach it when they want an offer built on it. Otherwise offers use the plugin's default template in their colours.
- **Price book (optional).** Offer their region book:
  1. Run `python ../ev-costing/scripts/pricebook.py copy <region_book> --country "<region_option>" --out "EV Price Book <Region>.xlsx"`.
  2. Say it already has reference prices for all 222 items, including 84 charger models from 10 makers. Their team only checks each row (column J), types their own price where it differs (K and L), and sends it back.
  3. On return, the costing skill's upload flow stores their prices as `prices/<code>` overrides.
- **Profile details (optional).** Legal name, contacts, registrations and approvals, signature, warranty and O&M terms, and reference projects (with permission to cite). Anything left empty stays as a bracketed placeholder in drafts.

## 5. Setup dashboard

Follow dashboard-kit.md:
- **KPI tiles:** Store (ready, or workbook mode) · Profile (x of 6 essentials) · Connectors connected · Template (default or company).
- **Rows, one per setup item:** store, profile, home locations, connectors, template, price book, products added. Each gets a status chip and a button:
  - `Fill profile ↗` → `Update the EV sales company profile`
  - `Connect tools ↗` → `Show the lead-data connectors for the EV sales plugin`
  - `Use our template ↗` → `Set up our company PowerPoint template for EV offers`
  - `Get price book ↗` → `Send me our EV charger price book for <region>`
  - `Add datasheet ↗` → `Add a new charger datasheet to the EV product catalog`
- **Action bar:** `Find leads ↗` (primary) → `Run the EV lead finder` · `Check tenders ↗` → `Run the EV tender radar` · `Open pipeline ↗` → `Show the EV pipeline dashboard`.

## Guardrails

- Never ask for passwords or API keys in chat; connectors are connected through Claude's own connector settings.
- Never store anything about private individuals beyond business contact roles the user gives.
