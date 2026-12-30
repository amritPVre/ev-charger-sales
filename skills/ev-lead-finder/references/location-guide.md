# Locations: any city, broken down the local way

The lead finder works for any city or region in the world. Every lead carries `location` (the city or region searched) and `sublocation` (the local unit inside it). The dashboard breaks leads down by sublocation, named with the local term.

## Picking the local unit

Use the unit people in that place actually use for addresses and planning. Some examples:

| Country | Search area | Breakdown unit |
|---|---|---|
| Oman | Governorate (e.g. Muscat) or wilayat | Wilayat (Seeb, Bawshar, Muttrah, Muscat, Al Amerat, Quriyat; Barka, Nakhal…) |
| UAE | Emirate or city | Area or community (e.g. Dubai Marina, Al Quoz) |
| Saudi Arabia | Region or city | District (hay) |
| Qatar, Bahrain, Kuwait | Country or municipality | Zone, area or block |
| India | State or city | Zone, ward or locality |
| UK | City or county | Borough or postcode district |
| USA | State, metro or county | City or neighbourhood |
| Other | City | District, zone or neighbourhood, whichever local news and maps use |

If unsure, use "Area" and the names the sources themselves use. Never invent a sublocation: write `not stated` when a source gives none.

## Defaults

- No location in the request: use `home_locations` from the store settings. With no settings either, ask for one city or region (one short question) before searching.
- "Nearby cities": cities within roughly 100 km that local sources treat as part of the same market. List them in the one-line scope statement so the user can correct it.
- National programmes (a ministry plan, a national fleet deal) appear only if they clearly cover the searched area. Their sublocation is `National`.
- Leads whose site is outside the searched area are left out. Mention how many were left out, in one line.

## Market context for a new location

Before the first run in a new country, run 2–3 searches on: EV registrations or sales, charging regulations (who approves a charger connection, metering, tariffs), and current incentives or mandates. Keep the findings for the dashboard reply and the account briefs, each with a dated source. If a market pack exists in `references/markets/` (for example `oman.md`), start from it and re-check anything time-sensitive.
