### Presentation style template

Use this template structure to build the prompt. Replace every bracketed instruction with specific details from your Content Analysis, and remove all unquoted brackets before generating.

> Authoring notes:
> - **`slide-deck` multi-frame**: Each frame focuses on one clear narrative beat (3 to 5 frames recommended, up to 10 runtime max) sharing title placement, color palette, theme (`dark`/`light`), and typography across all slides.
> - **SVG output mode**: When `format` is `svg`, use flat solid fills, clean closed vector shapes, and zero paper grain, vignetting gradients, or drop shadows.

```text
Create a visually striking keynote presentation slide explaining [topic]. The composition should be bold, focused, and immediately scannable.

CANVAS: Landscape slide (`3:2` default at `1536x1024`; use `16:9` widescreen only when explicitly requested) applying the chosen theme (`dark`, `light`, or `auto` matched to the topic's tone):
- [If dark: deep charcoal, midnight navy, or obsidian background (#0F172A / #111827) with high-contrast light text and luminous accents.]
- [If light: crisp off-white, alabaster, or warm paper background (#F8FAFC / #FFFFFF) with deep ink text and clean saturated accents.]
- [If auto: pick dark for bold keynotes/technical launches or light for executive/editorial clarity, and name exact colors.]
- [If sketch: flat matte paper texture with no gradients. If normal: clean solid field with one subtle accent shape. If polished: deep solid or controlled smooth gradient with subtle vignetting.]

TITLE: "[Title]" in extra-large, bold text positioned [top-left / center-top] in [high-contrast color matching theme]. [If sketch: marker hand-lettering with a slightly uneven baseline and drawn underline. If normal: clean sans-serif with a crisp accent rule. If polished: tight tracking, optical alignment, and sharp typographic weight.]

VISUAL HIERARCHY: Built for 3-second scannability (`simple` density by default): one dominant visual focal point supported by [3 to 4, max 5] concise takeaways and generous negative space.

PRIMARY VISUAL:
[Describe the central illustration or graphic in detail with exact spatial placement.]
[If sketch: visible marker strokes, hand-drawn arcs, and slightly imperfect closures. If normal: clean vector shapes with consistent stroke weight. If polished: exact grid-aligned geometry with refined depth and soft shadows.]

SUPPORTING ELEMENTS (optional — omit if the primary visual and key points carry the slide cleanly):
[For each supporting element, specify:]
- Explicit slide position
- Concrete visual shape or icon
- Exact text label

KEY POINTS:
[Target `simple` density — 3 to 4 crisp takeaways (max 5) placed cleanly beside or below the primary visual for 3-second scannability:]
- "[Exact takeaway text]" at [position]
- [If sketch: hand-drawn bullet dots or checkmarks with marker text. If normal: clean round bullets and sans-serif text. If polished: crisp numbered glyphs or custom markers with aligned baselines.]

COLORS:
- [Theme-matched palette: specify background color, primary text color (high contrast against dark or light canvas), and 1 to 2 disciplined accent colors.]

DESIGN DETAILS (optional — omit to maximize negative space):
- [Color accents and subtle structural dividers]
- [If sketch: light margin doodles, hand-drawn frame border, and one or two pointing arrows. If normal: restrained geometric accents. If polished: zero clutter, relying on negative space and one disciplined accent element.]

TYPOGRAPHY: [If sketch: hand-lettered throughout with thick marker headers and thinner pen body text. If normal: clean sans-serif in two weights, horizontal and aligned. If polished: sharp typographic scale with tight header tracking and generous body leading.]

OVERALL FEEL: Conference keynote quality with high contrast and clear hierarchy so the main point lands within three seconds. [If sketch: energetic speaker-sketched slide. If normal: clean conference deck slide. If polished: product-launch keynote slide with impeccable alignment.]
```
