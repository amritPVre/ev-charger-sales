# Input form for client financial slides

Ask only these, prefilled where known. The defaults are assumptions and appear on the slides.

| # | Question | Control | Options / default |
|---|---|---|---|
| 1 | How will the chargers be used? | Dropdown | Paid public charging (default for malls and fuel stations) · Free staff or visitor charging · Fleet depot · Hotel guests |
| 2 | How busy do you expect them to be? | Dropdown | Low · Base (default) · High. Sessions per charger per day: public AC 1/2/4, public DC 2/5/10, staff AC 0.8/1/1.5, fleet from vehicles and km |
| 3 | Selling price per kWh (paid public only) | Number | Default from the market pack's regulated tariff, or the user's figure |
| 4 | Site electricity cost per kWh | Number | No default: ask. The client's bill or tariff class |
| 5 | Project life | Dropdown | 8 · 10 (default) · 12 years |
| 6 | Fleet only: vehicles, km per day, current fuel use (L/100 km) and fuel price | Numbers | Ask only if the use is "Fleet depot" |

Prefilled, without asking: investment (from costing), charger mix (from offer), O&M and platform per year (price book; ask only if blank), currency, 8% discount rate, 360 days a year.

## Inline form (when no question tool is available)

Render with the Visualizer and follow the dashboard kit's styling. Use a `<label for>` on every field. On submit, check that required numbers are filled and show an inline error if not. Then call `sendPrompt` with a single line such as:

`Make the EV client financial slides with: use=public_paid; usage=base; sell_price=0.100; energy_cost=0.030; life=10` (plus fleet fields when used).

Keep it to one card: the dropdowns and number fields in a 2-column grid, then the primary button `Build financial slides ↗`.
