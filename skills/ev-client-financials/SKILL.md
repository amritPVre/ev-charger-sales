---
name: ev-client-financials
description: >
  This skill should be used when someone asks to "make the EV client financial slides", "add financial
  slides to the offer", "show the client the payback", "investment case for EV chargers", or "ROI for
  this charger project", for a commercial client (mall, office, hotel, fleet, fuel station, campus).
  It asks a few questions in one form with default dropdowns, computes payback, NPV and sensitivity,
  and adds 2–3 slides to the offer deck or makes them stand-alone.
metadata:
  version: "0.3.0"
---

# EV client financials (2–3 slides for commercial clients)

Give a commercial client a clear, high-level investment case: investment, yearly benefit, payback, and how usage changes the result. Not for homeowners.

Read first: `references/input-form.md` (the questions and defaults).

## 1. Collect inputs in one go

- **Prefill everything you already know:**
  - investment from the costing (sell price incl. or excl. VAT, as the client sees it);
  - charger mix from the offer;
  - currency from settings;
  - O&M and platform cost from the price book.
- **Ask the remaining questions once:**
  - **Question tool available:** use it (up to 4 questions per call, with the defaults as the first option).
  - **Otherwise:** render the input form from input-form.md as an inline widget with dropdowns and number fields. Its submit button sends the answers back as one message.
- **Never ask more than the form holds.** Leave out anything that doesn't apply (no selling price for free staff charging; fleet questions only for fleets).

## 2. Compute

1. Write `inputs.json`.
2. Run `python scripts/client_financials.py inputs.json --slides fin_slides.json`.
3. Check the results make sense:
   - payback within the project life;
   - energy per charger plausible for the use.

   If they don't, say why in one line.

## 3. Slides

- **Section divider and three slides:**
  - Investment summary: KPI tiles plus assumptions.
  - Cumulative cash position chart.
  - Sensitivity table (low, base and high usage).
- **Adding to an existing offer:**
  - offer built in this chat: rebuild it with these slides inserted before the closing slide;
  - offer built elsewhere: append the slides after its last slide.
- **Stand-alone:** build a short deck with `node scripts/build_deck.js` (cover, the three slides, closing).
- **QA:** render the slides and check them as the pptx skill describes.

## 4. Reply

In 2–3 sentences: the payback and net figure at base usage, the main assumption that drives them, and what would change them.

## Guardrails

- Every assumption appears on the slides.
- Tariffs:
  - regulated public charging prices come from the market pack or a source checked now;
  - the site's electricity tariff comes from the client or the user.
- Label results as estimates. Never promise returns.
