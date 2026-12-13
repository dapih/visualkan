### Infographic style template

Use this template structure to build the prompt. Replace every bracketed instruction with specific details from your Content Analysis, and remove all unquoted brackets before generating.

> Authoring notes:
> - `draw-level` changes line style lightly on infographics; keep typography crisp and legible across `sketch`, `normal`, and `polished`.
> - Fitting `detailed` density (8 to 12 sections) onto a single `1024x1536` frame risks small text—prefer `moderate` (5 to 7 sections) or split across `multi-frame` progressive builds when content is dense.
> - Use `NUMBERED SECTIONS:` for `numbered-steps` or `timeline` layouts, and `SECTIONS:` for non-sequential `comparison` or `summary-cards` layouts (remove the unused header before generating).

```text
Create a [If sketch: hand-drawn notebook infographic where every section stays ordered and legible. If normal: clean, well-organized editorial infographic suitable for an article or report. If polished: publication-grade graphic infographic with crisp geometry and clear hierarchy.]

CANVAS: [Portrait or landscape] layout with a [color] background. [If sketch: visible paper grain and slightly uneven hand-ruled margins. If normal: flat, clean background. If polished: clean background with subtle editorial texture or soft gradient.]

HEADER: "[Title]" in large, bold typography at the top, with "[Subtitle]" in lighter weight below. [If sketch: hand-lettered title above a drawn banner or double underline. If normal: bold sans-serif title over a clean colored band. If polished: tight typographic lockup with balanced spacing and geometric header block.]

COLOR PALETTE: Use a cohesive palette of named colors with hex codes where helpful (such as slate blue #4A6FA5, warm taupe #B8A898, olive green #6B7F3B, charcoal #3D3D3D, and cream #F5F0E8). [If sketch: limit to 3 or 4 pen colors. If normal: use consistent color grouping across related sections. If polished: use refined tonal contrast and deliberate accent highlights.]

LAYOUT: [Choose one layout archetype — `numbered-steps`, `comparison`, `timeline`, or `summary-cards` — and describe the grid or flow structure:]
- [If numbered-steps: vertical or two-column grid with sequential numbered badges flowing top-to-bottom or in a serpentine path.]
- [If comparison: side-by-side columns or split matrix with aligned row criteria and a clear central divider.]
- [If timeline: vertical or horizontal chronological spine with dated milestone nodes alternating or stacked cleanly.]
- [If summary-cards: modular card grid grouped by theme with distinct accent headers and equal whitespace gutters.]

NUMBERED SECTIONS:
[Use for `numbered-steps` or `timeline`; remove if using `SECTIONS:` below. For each numbered section, specify:]
- Number badge or date marker: [If sketch: hand-drawn circle with number/date inside. If normal: filled circle with number/date set inside. If polished: sharp geometric badge.]
- "[Section Title]" in bold [font style] and [color] at [explicit spatial position]
- [Specific icon or visual illustration description]
- Content formatted as: [concise bullet points / milestone note / stat callout]
- Container: [If sketch: hand-drawn box with slightly uneven corners. If normal: clean rounded rectangle. If polished: card container with subtle drop shadow or colored accent bar.]

SECTIONS:
[Use for `comparison` or `summary-cards`; remove if using `NUMBERED SECTIONS:` above. For each comparison column or summary card, specify:]
- "[Section / Card / Column Title]" in bold [font style] and [color] at [explicit spatial position]
- [Specific icon or visual illustration description]
- Content formatted as: [aligned comparison rows / concise summary bullets / category highlights]
- Container: [If sketch: hand-drawn card or column divider. If normal: clean rounded card or column panel. If polished: sharp card container with colored accent bar and balanced padding.]

ICONS AND ILLUSTRATIONS (optional — omit if text hierarchy alone is clearer):
- Style: [If sketch: pen-drawn line illustrations with visible strokes. If normal: clean flat-design icons. If polished: crisp duotone or isometric flat icons, never hand-drawn.]
- [Describe every section's icon specifically and note consistent sizing.]

FLOW AND CONNECTIONS:
- [Describe numbered progression, timeline spine, comparison alignment cues, or directional arrows linking sections.]
- Connector style: [If sketch: hand-drawn arrows with slight wobble and handwritten labels. If normal: straight arrows or clean dividers. If polished: thin precision lines, dotted connectors, or sharp directional arrows.]

DATA CALLOUTS (optional — include only when traced metrics or highlight stats exist; omit if none):
- [Any traced figures or highlight boxes, formatted cleanly: If sketch: large hand-written figure inside a drawn circle. If normal: clean metric box. If polished: editorial callout card.]

FOOTER (optional — include only when source attribution or a closing takeaway is traced; omit if none):
- [Short source attribution or takeaway bar at the bottom.]

TYPOGRAPHY:
- Headers: [If sketch: bold hand-lettering. If normal: bold sans-serif. If polished: bold geometric sans-serif with tight tracking.]
- Body: [If sketch: neat, legible hand-printing. If normal: clean sans-serif. If polished: crisp sans-serif with generous line spacing.]
- Keep every label sharp and readable at all draw levels.

OVERALL FEEL: Clear, authoritative, and visually balanced with intentional whitespace. [If sketch: like an organized visual notebook spread. If normal: like a strong figure in an internal report. If polished: like a museum or editorial poster.]
```
