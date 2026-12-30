# Deck structures

Both decks follow the order of a standard EPC technical offer. Keep the order and drop what doesn't apply. Spec slide types are in brackets.

## Technical offer (about 20–30 slides)

1. Cover: offer title, "Prepared for <client>", date, reference, product image (cover)
2. About us: profile text in 3 icon rows (bullets, style icons)
3. Vision or what drives us: optional, only if the profile has it (bullets)
4. Business lines or capabilities: optional (twocol)
5. Project references: photos or placeholders, cited only with permission (gallery or table)
6. Offer summary: configuration table (item, description, qty) plus a note that drawings are conceptual (table)
7. Section: Technical solution (section)
8. Charger technical details: one per model, 12 spec rows plus image and source (spec)
9. Actual device view or datasheet extract: the catalog's datasheet image (image)
10. Key features and protection functions: from the catalog fields (bullets, style icons)
11. Conceptual site, foundation and canopy layout: tentative (image)
12. OEM foundation drawing: placeholder unless supplied (image)
13. Single line diagram: tentative (image)
14. Feeder and cable sizing: preliminary table (table)
15. Communication architecture and monitoring: OCPP, network, platform (steps)
16. Connector type: CCS2, Type 2 or GB/T explained in 2–3 points with the device image (bullets)
17. Compliance statement for tenders: requirement / compliance / remark, auto-split (table)
18. Installation pictures: the company's own photos or placeholders (gallery)
19. Section: Execution (section)
20. Execution schedule: weeks from notice to proceed (gantt)
21. Execution methodology: phases and activities (table)
22. HSE management: key hazards and controls (table)
23. Key assumptions: included versus excluded or client scope (twocol), plus the table form when long
24. Technical deviations and clarification requests for tenders: CL-01, CL-02… (table)
25. Optional financial slides for commercial clients: section plus kpis, chart and table from ev-client-financials
26. Closing: thank you and contacts (closing)

## Intro deck for a first meeting (8–12 slides)

1. Cover (cover)
2. About us (bullets, style icons)
3. Why now for <client>: their signals in plain words, with dates (bullets or steps)
4. What we propose: 2–3 concept options, such as visitor DC plus staff AC, or a fleet depot (twocol or table)
5. Recommended chargers: one spec slide per model, 8–10 rows (spec)
6. How it works: survey → design → approvals → installation → commissioning (steps)
7. Indicative timeline (gantt)
8. Optional investment snapshot for commercial clients: kpis slide from ev-client-financials
9. Next steps and what we need from you: site access, the single-line diagram, bills, contact (bullets)
10. Closing (closing)

## Writing rules

- One message per slide, and titles without a full stop.
- Client-specific claims come from sources checked in this chat.
- Marking:
  - estimates are marked "est.";
  - tentative drawings are marked "tentative";
  - placeholders say what to add ("Reference photo to be added").
- Spec slides use `catalog.py spec-rows` output; keep 12 rows or fewer by dropping notes and duplicate fields first.
