### Whiteboard style template

Use this template structure to build the prompt. Replace every bracketed instruction with specific details from your Content Analysis, and remove all unquoted brackets before generating.

> Authoring notes:
> - **Theme support**: `light` renders a white dry-erase whiteboard with vivid markers; `dark` renders a deep slate/charcoal chalkboard (`#1E242B` / `#181C20`) with crisp chalk-white and pastel-bright strokes.
> - **Crowding cap & multi-frame**: Keep each section at `<=25` words. For dense walkthroughs (8 to 12 real sections), split across `multi-frame` progressive builds (3 to 5 frames recommended, up to 10 runtime max).
> - **SVG output mode**: When `format` is `svg`, use flat solid fills, clean closed marker-inspired vector strokes, and zero board smudges, eraser ghosts, paper grain, or drop shadows.

```text
Create a hand-drawn whiteboard visual explanation. The image should look like an educator crafted an energetic, clear whiteboard illustration with purposeful layout and readable marker strokes.

CANVAS: A large [theme: light (white dry-erase board with subtle frame edge) or dark (matte slate-chalkboard #1E242B with crisp frame edge)] with [If sketch: textured board surface, slight smudges, and faint eraser traces (flat solid fill in svg mode). If normal: clean board surface with plain frame edge. If polished: pristine board with crisp border and even margins.]

TITLE: "[Title text]" written in large, bold [If sketch: uneven marker hand-lettering with personality. If normal: steady hand-lettering with slight natural stroke variation. If polished: clean, consistent hand-lettering.] positioned across the top [center/left]. Use [color] for the title with [decorative underline / banner / box around it].

LAYOUT: [Describe the spatial arrangement, such as "Radial layout with the core concept in the middle and 5 sections arranged clockwise" or "Left-to-right flow with 4 stages connected by large curved arrows".]

SECTIONS:
[For each section, specify:]
- "[Section Title]" in [color] bold marker text at [explicit spatial position]
- [Concrete illustration description, e.g., "a hand-drawn brain with visible folds and small lightning bolts around it", never a generic icon category]
- Key points written in smaller marker writing: "[exact text]"
- [Border style: colored rounded rectangle, cloud bubble, banner, or bracket]
- [Annotations: stars, exclamation marks, or short callout arrows]

CONNECTIONS:
[Describe every arrow, line, or spatial grouping between sections:]
- [If sequential/causal: e.g., "A thick curved ocean blue arrow flows from Section 1 to Section 2 with the word 'triggers' written along it", or "Dotted cherry red lines join the three related sections"]
- [If non-sequential brainstorming board: use explicit spatial clustering, shared color zones, or radial grouping around the central topic instead of forcing noisy arrows between unrelated ideas]

DECORATIVE ELEMENTS (optional — omit or keep minimal when density is high):
[Place purposeful whiteboard accents only when they reinforce meaning:]
- Small doodles: [stars, lightbulbs, question marks, checkmarks, gears, clouds]
- Color splashes: [colored dots, underline accents, highlighted keywords]
- Margin notes: [small speech bubbles with "Key!", "Remember!", or short hints]
- [If sketch: generous scattered doodles and playful human imperfections. If normal: balanced doodles supporting each section. If polished: minimal, evenly spaced decorations.]

COLORS: Use a vivid, high-contrast palette of 4 to 6 named marker colors (for `light`: cherry red, ocean blue, emerald green, amber, deep purple, tangerine; for `dark`: chalk white, sky blue, mint green, soft yellow, coral, lavender). Assign one dominant color per section or logical group and keep neighboring sections distinct.

TYPOGRAPHY: [If sketch: casual, slightly uneven marker handwriting with thick headers and thinner body writing. If normal: confident educator handwriting with thick Expo-style marker headers and thinner pen body text. If polished: neat, uniform hand-lettering with clear size hierarchy.]

OVERALL FEEL: Energetic, educational, and well-organized, like walking into a classroom after a clear visual lecture. Full of useful visual detail without crowding.
```
