---
name: ev-costing
description: >
  This skill should be used when someone asks to "run the EV costing", "what will this project cost us",
  "cost to company", "what margin should we quote", "price this EV charger job", "make the BOQ", "compare
  the cost with ABB / ChargePoint / a local brand", "send me the price book for <country>", "update the
  price book", or "change the price of <item> for this project". It builds a cost-to-company and
  sell-price BOQ in Excel from the region price book (10 bundled books) or the company's own filled copy,
  with per-project price changes, duty by country of origin, margin options, local currency and a costing dashboard.
metadata:
  version: "0.3.0"
---

# EV costing (cost to company, margin, sell price)

Turn a project's scope into an Excel BOQ with live formulas: direct cost, logistics, duty by country of origin, overheads, contingency, warranty, bond and finance costs, cost to company, sell price at the target margin, margin options, and the price in the local currency with VAT, GST or sales tax.

Read first: `references/data-store.md` and `references/dashboard-kit.md`. Load the **xlsx** skill before writing or recalculating Excel files.

## 1. Which price book

The plugin ships 10 region books in `pricebooks/` (listed in `pricebooks/index.json`). Each has the same 222 items, the same columns and a Rates sheet. Five of them have a picker for a country or state on the Region sheet:

| Book | Currency | Picker |
|---|---|---|
| Oman, UAE, KSA, India, UK | OMR, AED, SAR, INR, GBP | none |
| Middle East | USD | Qatar, Kuwait, Bahrain, Jordan, Egypt, Other |
| South Asia | USD | Pakistan, Bangladesh, Sri Lanka, Nepal, Bhutan, Maldives, Other |
| Europe | EUR | 30 countries + Other (non-euro countries convert to local currency) |
| USA | USD | 50 states + DC + Other |
| Australia | AUD | 6 states, 2 territories + Other |

Choose the book in this order:
1. The company's own filled book, if attached in this chat.
2. Otherwise the store setting `region_book` with `region_option` (set by the setup skill).
3. Otherwise run `python scripts/pricebook.py pick "<project country, state or city>"`. It returns the book and the picker option. Say which book you used in one line.

If the project's country has no book (the pick command says so), use the nearest book with its "Other" row, and tell the user which values to check.

## 2. Prices

Price sources, in order:
1. Per-project changes the user gives now.
2. The company's price overrides in the store (`prices/<code>`).
3. The book's **Final** columns: the company's own price (columns K/L) where filled, otherwise the reference price.

**Equipment from 10 makers.** TELD and Teison (China), ABB and Alpitronic (Europe), ChargePoint and BTC Power (USA), Exicom and Servotech (India), and Tritium and Evos (Australia). Codes A001–A064 are TELD, Teison and generic rows. A065–A091 are the other makers. Use `python ../ev-product-catalog/scripts/catalog.py search` to find a model's price book code.

When the user asks for a brand comparison, cost the same scope once per brand: change only the charger lines. Show the difference in cost to company and sell price, and the confidence of each charger price. Most non-Chinese prices are estimates (Confidence Low), so say so.

**Offer per-project changes:** after showing the price list for the chosen items, ask "Do you want to change any of these prices for this project?" Apply the changes to this project only, unless they say to make them the new company default. In that case, merge them into `prices/<code>`.

## 3. Scope

Build the item list from:
- the offer or tender scope;
- the charger choice;
- cable runs (lengths and sizes) from the engineer or cable-sizing sheet;
- trench length and surface;
- the number of sites and their distance;
- approvals.

Ask once for whatever's missing, in a short list. Never assume quantities silently: if a quantity is estimated, label it "est." in the item note.

## 4. Rates and duty

`cost_build.py` takes every rate from the book's Rates sheet:
- freight, insurance and default duty;
- overheads, contingency and warranty;
- bonds and finance;
- target and minimum margin;
- VAT, GST or sales tax.

Pass in `rates` only what the user changes, plus `duration_months` and `finance_months`. Store settings (default margin, minimum margin) override the book.

**Duty by country of origin:** each equipment row has a country of origin (CN, EU, US, IN, AU) and the duty for that origin from the book's Duty by origin sheet.
- Locally made equipment, for example ChargePoint in the USA book or Servotech in the India book, has "Imported = No". It gets no freight or duty.
- If the user's supplier ships from somewhere else, set `"duty_pct"` and `"imported"` on that item in project.json.

**US jobs:** say the China-made duty (≈39%), UL listing, and that Buy America funding (NEVI) rules out China-made chargers.

## 5. Run

1. Write `project.json`: items with code (or item/spec), qty, any per-project unit prices, and the rates the user changed.
2. Run:
   ```
   python scripts/cost_build.py project.json --pricebook "<book>.xlsx" [--country "<option>"] [--overrides overrides.json] --out "<Client>_EV_BOQ_<yyyymmdd>.xlsx"
   ```
   `--country` picks the country or state on a picker book and recalculates a copy first, using the xlsx skill's recalc.py. Leave it out when the book already shows the right option.
3. Recalculate the BOQ with the xlsx skill's recalc script, and fix any errors.
4. Read the JSON summary:
   - `missing_prices`: show these items and ask for prices. Don't price them at zero without saying so.
   - `rates_not_cached`: rates the book had without calculated values. Recalculate the book first.
   - `local_currency` / `sell_price_incl_vat_local`: report the sell price in that currency too.

## 6. Dashboard (dashboard-kit.md)

- **KPI tiles:** Cost to company · Sell price excl. tax · Margin (amount and %) · Items missing a price.
- **Breakdown:** the cost build-up: equipment, installation, logistics and duty, overheads, contingency, warranty, bonds and finance. Show the price book used (book and country/state) as a caption.
- **Rows:** margin options (8–20%) showing sell price and profit, flagged if below the minimum margin. Add a price-to-win note only if the team gives a competitor or budget figure.
- **Action bar:**
  - `Download BOQ ↗` (primary) → `Send me the EV costing BOQ file`
  - `Compare brands ↗` → `Cost this EV job with ABB, a local brand and TELD`
  - `Change prices ↗` → `Change item prices for this EV costing`
  - `Financial slides ↗` → `Make the EV client financial slides using this costing`
  - `Tech offer ↗` → `Build the EV technical offer using this costing`

## 7. The company's own price book (download and upload)

**Download (template).** When the user asks for their price book:
1. Run `python scripts/pricebook.py copy <key> [--country "<option>"] --out "EV Price Book <Region>.xlsx"` and send it.
2. Say how to fill it: on the Price book sheet, pick Fits / High, revise / Low, revise in J, and type their own prices in K and L. Changing a driver updates whole groups: copper, wages, fuel, freight, FX on the build-up sheets.

**Upload.** When the user sends a filled book:
1. Run `python scripts/pricebook.py check "<file>" --out overrides.json`. It checks the format (same columns, Rates sheet with five columns) and counts their own prices by category.
2. If `formulas_not_cached` > 0, recalculate the book with the xlsx skill before using it.
3. Show the counts and ask "Use these as your company prices?" On yes:
   - merge overrides.json into `prices/<code>` (with date);
   - set `region_book` and `region_option` from the check output;
   - set `price_book_source: company <date>`.
4. Tell them to attach the filled book when they want its rates and drivers too. The store keeps only their item prices.

Say that the plugin's own books are updated only in a new plugin version.

## Guardrails

- Costs and margins are internal. Never put them in client documents unless the user asks.
- Competitiveness: Claude can't see competitors' prices. Use the company's own won and lost history (tracker) and any figures the user gives, and say so.
- Reference prices are budget figures. Before a bid, ask for the supplier's quote for the chargers and anything marked Low.
