# EV sales data store

One store per company keeps everything the skills must remember between chats: company profile, settings, the lead log (so no lead is ever shown twice), runs, products added from datasheets, and company price overrides.

## Where it lives

**Primary: an artifact database.** It is an artifact page titled `<Company> EV sales data` whose page declares a database. Claude reads and writes it with the artifact tool's database actions. These are `read_db` / `write_db` on the built-in Artifact tool, or `db_get`, `db_list`, `db_query`, `db_write`, `db_write_files` where the tools have those names. The page itself is a read-only viewer of the log.

**Fallback: a workbook.** Use this only when no artifact database tools exist in the session. The file is `EV Sales Data.xlsx`, with sheets Settings, Lead log, Runs, Products and Price overrides. The user attaches it at the start of a run, and Claude sends the updated file back at the end of every run. Convert with `python scripts/store_tools.py from-workbook <in.xlsx> store.json` and `... to-workbook store.json "EV Sales Data.xlsx"`.

## Finding the store at the start of a run

1. List the user's artifacts with the query `EV sales data`. One match: use it. Several: use the one whose title starts with the company name in the profile, or ask once.
2. No match and artifact tools exist: run the setup skill (`ev-sales-setup`) first, or offer to.
3. No artifact tools: ask for `EV Sales Data.xlsx`. If the user has none (a first run), start from an empty store and send the workbook at the end.

If the store can't be read at all, say so in one line before starting. The lead finder must not run without the lead log unless the user explicitly says to run anyway; in that case, label every lead "not checked against the log".

## Paths and fields

| Path | Content |
|---|---|
| `config/settings` | currency, home_country, home_locations [..], lookback_first_run_months (6), lookback_default_months (3), first_run_done (bool), last_lead_run (date), default_margin_pct, margin_floor_pct, connectors_offered (bool), region_book (price book key, e.g. `usa`), region_option (country or state picked in that book, e.g. `Texas`), price_book_source (`plugin` or `company <date>`) |
| `config/profile` | company_name, legal_name, website, country, contacts, signature, registrations, offer_template ("default" or "company"), style {primary, accent, highlight, font}, logo_png_base64 (tiny logo only), references [..], notes |
| `leads/<key>` | key, company, domain, location, sublocation, country, segment, mode (commercial or domestic), signal, source_url, source_date, score, tier, first_seen, last_seen, status (shown, added, rejected, won, lost), run_id, validated_by |
| `runs/<run_id>` | run_id, date, location, mode, lookback_months, new_leads, skipped_repeats, returning |
| `products/<id>` | a catalog product object (same fields as catalog/products.json) plus added (date) |
| `prices/<code>` | code, item, unit_supply, unit_install, currency, updated, note (from the company's filled price book or per-project changes made default) |

Lead keys come from `python scripts/store_tools.py key "<company>" [domain]`. Always use it; never invent keys.

## Writing rules

- Create new documents without ifVersion. Change existing ones only with the version from the latest read (merge), one write call at a time, up to 50 operations per call, and wait 2 seconds between big calls.
- After every lead finder run, write in this order: the new leads, the returning leads (merge: last_seen, signal, source_url, source_date), the run document, then `config/settings` (merge first_run_done true and last_lead_run). Then tell the user in one line that the log was updated, with counts.
- When a rep marks a lead (added to tracker, rejected, won, lost), merge its status.
- Never store contact details of private individuals, and never store anything the user asked to keep out.
