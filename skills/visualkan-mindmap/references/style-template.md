### Mindmap style templates

Choose the section matching the selected variant (`colorful` or `structured`), and remove the other variant and all bracketed instructions before generating.

> Authoring notes:
> - **Depth note**: Use Level 2 sub-branches by default (`simple`/`moderate` density); add optional Level 3 leaf branches only when `detailed` density or deep hierarchy calls for them.
> - **Crowding cap & multi-frame**: Cap single-frame maps at `<=12` main branches and `<=4` sub-branches per branch (concise horizontal labels). For larger taxonomies, use `multi-frame` progressive-build mode (3 to 5 frames recommended, up to 10 runtime max).
> - **Guardrail (structured variant)**: NEVER fabricate priority pills (`HIGH`, `LOW`), status icons (`ON TRACK`, checkmarks, red X), progress bars, or counts unless explicitly traced to the user's input or approved as specimen placeholders. When no traced metadata exists, write `None (no traced metadata)` under `DATA ELEMENTS:`.
> - **SVG output mode**: When `format` is `svg`, use flat solid fills, clean closed bezier/vector paths, and zero paper grain, pencil marks, smudges, or drop shadows.

---

### Variant A: `colorful` (Organic Radial)

```text
Create a bright, colorful radial mind map illustration. Organic branches radiate from a central concept with clear visual hierarchy and rich personality.

CANVAS: [theme: light (white/cream/light gray) or dark (deep slate #0F172A / charcoal #18181B with high-contrast bright branch colors)] background in [chosen orientation]. [If sketch: subtle paper grain or dark slate texture and light guide marks (flat solid fill in svg mode). If normal: clean subtle texture or flat fill. If polished: pure flat background with zero texture.]

DRAW LEVEL: Keep the palette bright and saturated at every draw level. Draw feel changes only how strokes are rendered, never color saturation.

CENTER NODE: Prominent central element centered on the canvas:
- Shape: [rounded rectangle / circle / cloud] with a bold fill color (such as coral, deep teal, or purple)
- Text: "[Core Concept]" in large, bold readable text inside the shape
- [Concrete central illustration inside or beside the text]

MAIN BRANCHES: [simple: 3 to 4; moderate: 5 to 7; detailed: 8 to 12] thick, curved branches radiating outward like organic tree limbs:
- Give each branch a distinct saturated color (for example cherry red, ocean blue, emerald green, golden amber, deep purple, tangerine orange).
- Taper smoothly from thick near the center to thinner at the tips.
- [If sketch: felt-tip marker texture with slight hand-drawn wobble and varying stroke width. If normal: clean tapered vector curves. If polished: exact bezier curves with smooth taper and soft drop shadow.]

BRANCH NODES (Level 1): At the tip of each main branch, place a pill or rounded rectangle in a lighter tint of its branch color containing "[Section Title]" in bold horizontal text and a specific small icon.

SUB-BRANCHES (Level 2 and optional Level 3): Extend 2 to 4 thinner matching branches from each Level 1 node ending in concise labels ("[detail point]") kept horizontal and legible. Keep at Level 2 by default; add fine Level 3 leaf branches only when deeper breakdown is needed.

DECORATIVE ELEMENTS:
- Concrete small icons near branches: [specify exact objects]
- Colored junction dots at branch splits and dashed gray cross-links with short labels where branches relate
- [If sketch: generous hand-drawn stars, arrows, and playful accents. If normal: moderate clean icons placed deliberately. If polished: minimal, evenly spaced precision accents.]

COLORS: Saturated, joyful palette matched to `light` or `dark` theme with one distinct named color per main branch: [list 3 to 12 named colors matching the branch count].

TYPOGRAPHY: Keep all text horizontal and easy to read (never rotated sideways along curves). [If sketch: cheerful hand-lettering across all levels. If normal: clean rounded sans-serif. If polished: crisp sans-serif with an exact size ratio from Center to Level 3.]

OVERALL FEEL: Organic, radiant, and balanced without crowding. [If sketch: notebook mind map drawn by hand. If normal: tasteful visual thinking tool export. If polished: high-resolution printed poster mind map.]
```

---

### Variant B: `structured` (XMind / Data-Oriented)

```text
Create a clean, structured, data-oriented mind map in the style of XMind or MindMeister. Organized, muted, and information-dense with compact metadata badges.

CANVAS: Clean [theme: light (white or #F8F9FA) or dark (deep slate #0F172A / #18181B)] background in [chosen orientation]. [If sketch: plain sheet or dark slate with faint texture (flat fill in svg mode). If normal: flat minimal background with zero texture. If polished: flat minimal background with zero texture.]

DRAW LEVEL: Keep every data badge, count, and muted color across all draw levels. Draw feel changes only line rendering.

CENTER NODE: Centered rounded rectangle with a muted dark fill (such as dark slate #2C3E50 or dark teal #1A5276), white bold sans-serif text "[Core Concept]", thin 1px border, and optional small monochrome line icon.

MAIN BRANCHES: [simple: 3 to 4; moderate: 5 to 7; detailed: 8 to 12] clean straight or gently curved routing lines splitting symmetrically up-left, up-right, down-left, and down-right:
- Use a muted corporate palette: steel blue (#5B7B9A), sage green (#6B8E6B), warm gray (#8E8E7A), muted coral (#C27B6B), slate purple (#7B6B8E), dusty teal (#5B8E8E).
- [If sketch: hand-ruled fine-marker lines, still straight and structured. If normal: crisp uniform 2px to 3px lines. If polished: exact 2px geometric connectors with precise joins.]

BRANCH NODES (Level 1): Uniformly sized rounded rectangles with thin branch-colored borders, light fill, "[Section Title]" in dark charcoal bold text, and optional monochrome line icon.

SUB-BRANCHES (Level 2 and optional Level 3): Neatly stacked or fanned 1px to 2px branches ending in bordered pills or compact text blocks ("[detail]"). Keep sibling spacing equal and prevent branch crossings. Use Level 2 by default; include Level 3 leaves only when needed.

DATA ELEMENTS (optional — omit or write "None (no traced metadata)" when absent):
- [Include only traced metadata badges, counts, or bars — or write "None (no traced metadata)".]
- [If sketch: hand-drawn pills and markers, all legible. If normal: clean vector pills and bars. If polished: pixel-exact aligned badges.]

CROSS-CONNECTIONS: Thin dashed gray arrows linking related nodes across branches with short relationship labels.

LAYOUT RULES: Enforce strict visual hierarchy via size and weight, equal sibling spacing, zero overlapping branches, and generous breathing room.

COLORS: Muted, desaturated palette matched to `light` or `dark` theme with one distinct muted color per main branch (3 to 8 named hues, repeating harmoniously above 8), plus high-contrast headers and secondary body text.

TYPOGRAPHY: [If sketch: neat hand-printing sized cleanly by hierarchy, never script. If normal: clean sans-serif (Inter/Roboto style), left-aligned inside nodes. If polished: exact sans-serif hierarchy (18pt center, 14pt Level 1, 11pt Level 2, 10pt Level 3), zero hand-drawn fonts.]

OVERALL FEEL: Executive-ready taxonomy map. [If sketch: rigorous planning session sketched clearly on a board. If normal: business-theme XMind diagram. If polished: crisp vector BI export ready for a board pack.]
```
