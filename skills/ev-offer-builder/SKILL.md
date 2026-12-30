---
name: ev-offer-builder
description: >
  This skill should be used when someone asks to "build the EV intro deck for <company>", "make a
  first-meeting deck", "build the EV technical offer", "prepare a tech offer for tender <ref>", "make
  the proposal PPT", or clicks an Intro deck or Tech offer button. It builds a PowerPoint (.pptx) on
  the company's own template if they upload one, otherwise on the plugin's clean default template.
  It uses the product catalog for charger specs and images, and can add 2–3 financial slides for
  commercial clients.
metadata:
  version: "0.3.0"
---

# EV offer builder (intro deck and technical offer)

Build a ready-to-edit PowerPoint for one client: a short **intro deck** for a first meeting, or a full **technical offer**.

Read first:
- `references/deck-structures.md`: slide order and content for both decks (same order as a standard EPC technical offer)
- `references/company-template.md`: how to build on an uploaded company template
- `references/data-store.md`: company profile, style, references and added products
- Load the **pptx** skill before building or editing any .pptx

## 1. Template choice (ask first, once per deck)

Ask: "Should I build this on your company's PowerPoint template? If so, attach it. Otherwise I'll use the default template in your colours." If the profile already says `offer_template: company`, remind them to attach the .pptx. If none is attached, use the default.

## 2. Gather the content

- **Client and context:** from the request, the lead log, and the account brief if one was run in this chat. For a tender, use its scope, compliance requirements and dates.
- **Products:** pick catalog models that fit the need with `python scripts/catalog.py search …` (add `--extra products.json` with the store's added products). Get the spec rows and image with `python scripts/catalog.py spec-rows "<model>"`. Never put manufacturer prices in an offer.
- **Company:** name, website, about text, references and contacts come from the profile. Missing items stay as clearly marked placeholders (for example "Reference photo to be added"), never invented.
- **Drawings** (site layout, foundation, SLD) are placeholders marked tentative unless the user attached them.
- **Cable sizing and BOQ:** use the values from the costing or the engineer if this chat has them. Otherwise mark them preliminary or leave the slide as a placeholder.
- **Financial slides** (commercial clients only, and only if asked or ticked): run the `ev-client-financials` flow and add its 3 slides before the closing slide.

## 3. Build

**Default template:**
1. Write the deck spec JSON (slide types: cover, section, bullets, twocol, table, spec, image, gallery, gantt, steps, kpis, chart, closing; see deck-structures.md).
2. Set `style` from the profile (primary, accent, highlight, font, logo saved as a file) and `company.confidential` = `<Company> – Confidential`.
3. Run `node scripts/build_deck.js spec.json <pptx-skill-dir>/scripts/apply_theme.js`, then `python <pptx-skill-dir>/scripts/office/validate.py <deck>.pptx`.

**Company template:** follow company-template.md (unpack, map each section to a layout, duplicate, fill, clean, validate with `--original`).

**QA (required):**
1. Render to images as the pptx skill describes and look at every slide.
2. Fix any overflow, overlap or leftover sample text.
3. Check every spec against the catalog and every number against its source.

## 4. Deliver

Name the file `<Company>_EV_<Intro|Technical_Offer>_<Client>_<yyyymmdd>.pptx` and send it. In the reply, give 2–3 lines on what's included and what's still a placeholder (drawings, photos, prices). Offer `Add financial slides ↗` if they weren't included and the client is commercial.

## Guardrails

- Specs come only from the catalog or datasheets the user supplied.
- Never claim certifications, approvals, warranties or references that aren't in the profile.
- Never present bids or quotes as completed projects.
- Drawings are always marked tentative until engineering confirms them.
