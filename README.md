# EV charger sales toolkit (v0.3.0)

Claude skills for any company that sells and installs EV chargers, in any city. Every skill ends in a dashboard with headline numbers and buttons for the next step. Everything runs in Claude chat.

See **[WORKFLOW.md](WORKFLOW.md)** for the workflow diagrams, the inputs each skill needs and the deliverables you get.

## Install

Download `ev-charger-sales.plugin` from the [latest release](../../releases/latest) and add it to Claude as a plugin. To build it yourself, zip the contents of this folder (with `.claude-plugin/` at the top level) and rename the zip to `ev-charger-sales.plugin`.

## Skills

| Skill | Ask Claude… | What you get |
|---|---|---|
| `ev-sales-setup` | "Set up the EV sales plugin" | Company profile, home cities, currency, margin, optional connectors, optional own template, data store |
| `ev-lead-finder` | "Run the EV lead finder for Dubai Marina, commercial" | Scored leads with dated sources, broken down by local area, with no repeats from earlier runs |
| `ev-tender-radar` | "Run the EV tender radar for Saudi Arabia" · "Go/no-go for tender 123/2026" | Open tenders by deadline and fit; go/no-go checklist |
| `ev-pipeline-dashboard` | "Show the EV pipeline dashboard" | Pipeline value, win rate, overdue and stale deals from your Excel tracker |
| `ev-account-brief` | "Run the EV account brief for <company>" | Why now, approach, charger estimate, email and LinkedIn drafts (and other languages) |
| `ev-offer-builder` | "Build the EV intro deck for <company>" · "Build the EV technical offer for tender <ref>" | PowerPoint on your own template, or on the clean default template |
| `ev-costing` | "Run the EV costing for this project" · "Compare it with ABB and a local brand" · "Send me our price book for Texas" | Excel BOQ with live formulas from the region price book: cost to company, duty by country of origin, sell price, margin options, local currency |
| `ev-client-financials` | "Make the EV client financial slides" | 2–3 investment-case slides (payback, cash position, sensitivity) from a short form |
| `ev-product-catalog` | "Add this datasheet to the catalog" · "Recommend a charger for a fleet depot" · "Send me the manufacturer catalogue" | 84 models from 10 makers (China, Europe, USA, India, Australia), specs without prices, plus your own additions; a manufacturer catalogue workbook |

## How it remembers

- **Data store.** Each company gets a private data page, `<Company> EV sales data`. It holds:
  - the profile and settings;
  - the lead log (every lead ever shown, so none is repeated);
  - past runs;
  - products added from datasheets;
  - price overrides.

  The skills read it at the start of each run and update it at the end.
- **Fallback without artifact database tools:** an `EV Sales Data.xlsx` workbook that you attach to each run. Claude sends back the updated copy every time.
- **Look-back window:** 6 months on the first lead-finder run, then 3 months by default, unless you ask for something else.

## Setup

1. Install the plugin, then say "Set up the EV sales plugin".
2. Optional:
   - **Lead-data connectors** for finding and validating leads: Apollo.io, ZoomInfo, Lusha, Clay. Each needs its own account.
   - **Microsoft 365 or Google Drive**, for the team tracker.
3. Optional: attach your company PowerPoint template. Otherwise offers use the default template in your colours.
4. Optional: ask for your region price book ("Send me our EV price book"), check it, type your own prices where they differ, and send it back. Your prices become the defaults, and you can still change any price for one project.
5. Optional: copy `skills/ev-pipeline-dashboard/assets/EV-Pipeline-Tracker.xlsx` to your shared drive as the team tracker.

## Price books

`pricebooks/` holds 10 region books with the same 222 items. All financial calculations use them until you upload your own filled copy.

| Book | Currency | Picker on the Region sheet |
|---|---|---|
| Oman · UAE · KSA | OMR · AED · SAR | none |
| Middle East | USD | Qatar, Kuwait, Bahrain, Jordan, Egypt, Other |
| India | INR | none |
| South Asia | USD | Pakistan, Bangladesh, Sri Lanka, Nepal, Bhutan, Maldives, Other |
| Europe | EUR | 30 countries + Other (with local-currency conversion) |
| UK | GBP | none |
| USA | USD | 50 states + DC + Other (sales tax, wages, fuel, port) |
| Australia | AUD | 6 states, 2 territories + Other |

What's in each book:
- **Reference prices:** each row says how it was priced and how sure it is.
- **Your own prices:** columns K and L, used through the Final columns.
- **Build-up sheets:** labour, cable, logistics and charger pricing.
- **Rates sheet:** freight, duty, overheads, bonds, margin and tax.
- **Duty by origin sheet:** the import duty on chargers from China, the EU, the US, India and Australia.

`catalog/EV-Charger-Manufacturer-Catalogue.xlsx` lists every model with its reference price, its basis and its price in all 10 books.

## Good to know

- Specs come from manufacturer datasheets and product pages; the catalog itself holds no prices. Reference prices for non-Chinese brands are mostly estimates (marked Low): replace them with your supplier quotes.
- Market packs (`references/markets/`) hold dated facts. Oman is included. The skills re-check time-sensitive facts before using them.
- Tender portals that need a login can't be read. The radar asks you to paste or upload the notice.
- Nothing is sent, submitted or written to your shared files without you.
