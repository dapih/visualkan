### Infographic style template

Use this template structure to build the prompt. Replace every bracketed instruction with specific details from your Content Analysis, and remove all unquoted brackets before generating.

> Authoring notes:
> - **Lazy reference loading**: Read `<skill-dir>/references/layouts/<layout>.md` for the chosen layout (`numbered-steps`, `comparison`, `timeline`, `summary-cards`, `bento-grid`, `comparison-matrix`, `hierarchical-layers`, `funnel`, `circular-flow`, `dense-modules`) and `<skill-dir>/references/styles/<visual_style>.md` for the chosen style (`editorial-clean`, `craft-handmade`, `morandi-journal`, `blueprint-tech`, `bold-graphic`, `aged-academia`, `ikea-manual`, `retro-grid`). Skip the style file when `visual_style` is `custom`.
> - **Orientation defaults**: Prefer Landscape `1536x1024` for `timeline`, `comparison`, and `comparison-matrix` (and wide `bento-grid`); Portrait `1024x1536` fits vertical stacks, `numbered-steps`, `funnel`, `hierarchical-layers`, and `dense-modules`.
> - **Crowding cap**: Keep each section at `<=20` words. For `detailed` density (8 to 12 real sections) with longer notes, split across `multi-frame` progressive builds (3 to 5 frames recommended, up to 10 runtime max).
> - **Headers**: Use `NUMBERED SECTIONS:` for `numbered-steps`, `timeline`, `funnel`, or `circular-flow` when ordered, and `SECTIONS:` for `comparison`, `comparison-matrix`, `summary-cards`, `bento-grid`, `hierarchical-layers`, or `dense-modules` (remove the unused header before generating).
> - **Chart Beautify data integrity**: Copy every number, percentage, date, unit, and axis range verbatim from traced input; keep bars, slices, and funnel widths proportional to real values only (otherwise draw equal-width schematic steps); start bar axes at zero; never fabricate benchmarks, deltas, or trend lines.
> - **SVG output mode**: When `format` is `svg`, use flat solid fills, crisp closed paths, clean geometric icons, and zero paper grain, smudges, gradients, or drop shadows.
> - **`visual_style` vs `draw_feel` precedence**: `visual_style` sets palette, surface mood, typography voice, and icon aesthetic; `draw_feel` (`sketch`, `normal`, `polished`) adjusts only stroke finish and geometric precision inside that style (for example, `blueprint-tech` + `sketch` renders hand-ruled drafting lines on a blueprint palette; `craft-handmade` + `polished` renders crisp editorial craft geometry; in `svg` mode, flat solid fills always override paper grain and textures).

```text
Create a [If sketch: hand-drawn notebook infographic where every section stays ordered and legible. If normal: clean, well-organized editorial infographic suitable for an article or report. If polished: publication-grade graphic infographic with crisp geometry and clear hierarchy.] applying the chosen `visual_style` and `theme` (`light` or `dark`).

CANVAS: [Portrait or landscape] layout with a [theme-matched light or dark canvas color from references/styles/<visual_style>.md, or custom palette]. [If sketch: subtle paper grain and hand-ruled margins (flat solid fill in svg mode). If normal: flat, clean background. If polished: crisp editorial background with balanced outer margins.]

HEADER: "[Title]" in large, bold typography at the top, with "[Subtitle]" in lighter weight below. [If sketch: hand-lettered title above a drawn banner or double underline. If normal: bold sans-serif title over a clean colored band. If polished: tight typographic lockup with balanced spacing and geometric header block.]

COLOR PALETTE: Use the cohesive palette from the selected `visual_style` (or custom user palette), adapted cleanly for `light` or `dark` theme contrast with exact named colors and hex codes. [If sketch: limit to 3 or 4 pen colors. If normal: consistent color grouping across sections. If polished: refined tonal contrast and deliberate accent highlights.]

LAYOUT: Apply the selected layout archetype (`numbered-steps`, `comparison`, `timeline`, `summary-cards`, `bento-grid`, `comparison-matrix`, `hierarchical-layers`, `funnel`, `circular-flow`, or `dense-modules`) matching the exact spatial zones and reading path in `references/layouts/<layout>.md`.

NUMBERED SECTIONS:
[Use for ordered layouts; remove if using `SECTIONS:` below. For each numbered section, specify:]
- Number badge, stage label, or date marker
- "[Section Title]" in bold [font style] and [color] at [explicit spatial position]
- [Specific concrete icon or visual illustration]
- Concise copy (`<=20` words): [exact traced text]
- Container: [If sketch: hand-drawn box. If normal: clean rounded card. If polished: crisp card with subtle accent bar.]

SECTIONS:
[Use for non-sequential/matrix/bento/layered layouts; remove if using `NUMBERED SECTIONS:` above. For each section, card, layer, row, or column, specify:]
- "[Section / Card / Column / Layer Title]" in bold [font style] and [color] at [explicit spatial position]
- [Specific concrete icon or visual illustration]
- Concise copy (`<=20` words per block, `<=8` words per matrix cell): [exact traced text]
- Container: [If sketch: hand-drawn panel or column divider. If normal: clean card or table band. If polished: sharp geometric container with aligned gutters.]

ICONS AND ILLUSTRATIONS (optional — omit if text hierarchy alone is clearer):
- Style matching `visual_style` (flat vector paths in `svg` mode), sized consistently across peer sections.

FLOW AND CONNECTIONS:
- [Directional progression, timeline spine, matrix hairlines, funnel drop flow, or clockwise circular arcs matching the layout.]
- Connector style: [If sketch: neat hand-drawn arrows. If normal: straight arrows or clean dividers. If polished: thin precision lines or crisp arrowheads.]

DATA CALLOUTS (optional — include only when traced metrics exist; omit if none):
- [Exact traced numbers, units, and labels; obey Chart Beautify rules above — zero invented stats, zero-baseline bar axes, proportional geometry only for real values.]

FOOTER (optional — include only when source attribution or closing takeaway is traced; omit if none):
- [Short source attribution or takeaway bar at the bottom.]

TYPOGRAPHY:
- Voice matching `visual_style` across header and body levels, crisp and horizontal at all draw levels and sizes.

OVERALL FEEL: Clear, authoritative, and visually balanced with generous whitespace, honoring the selected `visual_style`, `layout`, and `theme`.
```
