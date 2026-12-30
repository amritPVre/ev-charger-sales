---
name: ev-product-catalog
description: >
  This skill should be used when someone shares a new EV charger datasheet or asks to "add this charger
  to the catalog", "update the product catalog", "which chargers do we have for <use>", "recommend a
  charger for <site>", "compare ABB, ChargePoint and TELD", "which local brands do we have", "send me the
  manufacturer catalogue", or "show the product catalog". It keeps the company's charger catalog (84
  built-in models from 10 manufacturers in China, Europe, the USA, India and Australia, plus any added
  datasheets), recommends products for a use case, and makes new products available to every other skill.
metadata:
  version: "0.3.0"
---

# EV product catalog

The built-in catalog (`catalog/products.json` in the plugin, with images in `catalog/images/`) holds 84 models without prices:

| Region | Makers | Models |
|---|---|---|
| China | TELD (44), Teison (13) | from datasheets the user supplied |
| Europe | ABB (4), Alpitronic (3) | from manufacturer pages and datasheets |
| USA | ChargePoint (3), BTC Power (3) | from manufacturer pages and datasheets |
| India | Exicom (4), Servotech (4) | from manufacturer pages and datasheets |
| Australia | Tritium (4), Evos (2) | from manufacturer pages and datasheets |

Each product has a country of origin (CN, EU, US, IN or AU). Duty in the price books follows the origin, not the brand's home: Tritium is set to US production. Products added later live in the company's data store (`products/<id>`), so every skill sees them in every chat.

`catalog/EV-Charger-Manufacturer-Catalogue.xlsx` is the same catalogue as a workbook for people. It has one sheet per manufacturer, reference prices with their basis and confidence, each model's price in all 10 region books, and duty by origin. Send it when the user asks for the manufacturer catalogue or a brand comparison table.

Read first: `references/data-store.md`.

## Using the catalog

Before searching:
1. Export the store's `products` collection to `products.json`.
2. Pass it with `--extra products.json`, so added products count.

Commands:
- **Search:** `python scripts/catalog.py search [--category "DC charger"|"AC charger"|"DC power cabinet"|"DC dispenser"] [--min-kw] [--max-kw] [--connector CCS2] [--maker ABB] [--origin IN] [--use fleet]`. Each result has `price_book_item`, the item name in the price books.
- **Manufacturers:** `python scripts/catalog.py makers`
- **Spec rows and image for a model:** `python scripts/catalog.py spec-rows "<model>"`

## Recommending

1. Match the need:
   - power and number of vehicles;
   - the connector standard used locally (CCS2, CCS1, NACS, GB/T or Type 2);
   - indoor or outdoor, and heat;
   - payment and OCPP needs;
   - approvals the market needs (UL in the US, CE in Europe, RCM in Australia, BIS/ARAI in India);
   - funding rules (US Buy America rules out China-made units on NEVI sites);
   - budget.
2. Give 1–3 options with the trade-offs: integrated charger or split cabinet with dispensers, air or liquid cooling, AC or DC mix. When the user wants a choice of brands, include one local or regional maker and one Chinese maker. Cost them with the costing skill, since duty and freight depend on the origin.
3. Cite each spec's source and page.

## Adding a datasheet (the update flow)

1. **Read** the datasheet the user shared (PDF or image). Extract one product object per model with the catalog fields:
   - id, manufacturer, family, category, power_kw, connectors, outputs;
   - input, input_current_a, output_voltage, max_output_current_a;
   - cooling, ip, ik, display, start, comms, ocpp, meter, rcd, efficiency;
   - cable_m, cable_mgmt, dims_mm, weight_kg, op_temp;
   - standards, certifications, use_cases, notes;
   - source (document title and date) and source_page.

   Leave out any price that appears in the datasheet.
2. **Validate** each object with `python scripts/catalog.py validate new.json`, and fill what's missing from the datasheet. If the datasheet doesn't give a value, leave the field out; never guess.
3. **Show** the new rows in a compact table, and ask "Add these N products to your catalog?"
4. **On yes:**
   - With the artifact store: write each to `products/<id>` with `added: <date>`.
   - In workbook mode: add them to the Products sheet and send the updated workbook.
5. **Confirm:** "Added N products. Lead briefs, offers and costing will use them from now on." If prices came with the datasheet, offer to put them in the company's price overrides. Never put them in the catalog itself.

## Dashboard (when asked to show the catalog)

Follow `references/dashboard-kit.md`:
- **KPI tiles:** Products · Manufacturers · DC models · Added by your company.
- **Breakdown:** products by category.
- **Rows:** one per family, showing power range and connectors. Buttons: `Spec sheet ↗` → `Show the spec rows for <model>` and `Use in offer ↗` → `Build the EV technical offer with <model>`.
- **Action bar:** `Add datasheet ↗` (primary) · `Recommend ↗` → `Recommend EV chargers for <use case>`.

## Guardrails

Specs come only from datasheets and manufacturer pages; prices never go in `products.json` (the price books and the manufacturer catalogue workbook hold reference prices, labelled with their basis). Flag conflicts between documents (for example, different warranty years) instead of choosing one.
