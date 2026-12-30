# Building on the company's own PowerPoint template

Use the pptx skill's template workflow. The company template defines the look; deck-structures.md defines the content order.

1. **Look at it.** Run `python <pptx-skill-dir>/scripts/thumbnail.py template.pptx template-thumbs` and `slide_text.py template.pptx`. Note which slides or layouts serve as cover, section divider, title-plus-content, table, picture, and closing.
2. **Map** each slide in deck-structures.md to the closest template slide. Vary layouts; don't put everything on one.
3. **Build the structure first.**
   1. Unpack the file.
   2. Duplicate slides with `add_slide.py` (never copy slide files by hand).
   3. Reorder `<p:sldIdLst>` and delete unused slides.
   4. Run `clean.py`.
4. **Fill the content.** Replace text run by run (keep formatting), with one `<a:p>` per bullet. For product images, insert the catalog image. For spec and compliance tables, reuse a template table or add a table in the template's style.
5. **Clean up the template's own content.** Remove its sample text, old client names and figures. Its fixed company slides (about us, references, installation photos) may stay only if they belong to this company.
6. **Validate** with `validate.py out.pptx --original template.pptx`, then render and check every slide.

## Saving the style for next time

The .pptx itself can't be stored between chats. When a template is used, read its theme colours (dk2, accent1, accent2) and fonts. Save them to `config/profile.style`, plus a small logo PNG (under 100 KB) if the template has one. Then the default template can match the brand when the file isn't attached.
