[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Infographic example 2: Pour-over coffee brewing guide

- **Skill**: `visualkan-infographic`
- **Style settings**: `png` · `1024x1536` (Portrait) · `normal` draw feel · `simple` density (4 sections) · `single` frame

## Provenance

| Field | Value |
| --- | --- |
| `visualkan_version` | `0.1.0` (walkthrough refreshed for `0.2.0`) |
| `date` | `2026-12-12` |
| `agent_harness` | `Antigravity` |
| `llm_model` | `unknown` |
| `image_model` | `built-in generate_image` |
| `route` | `Auto Mode (generate_image)` |
| `est_cost` | `$0.00 (Auto Mode)` |

## 1. Initial prompt

```text
/visualkan-infographic A simple 4-step guide to brewing pour-over coffee at home
```

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `png` (default)
- **Size and orientation**: `1024x1536` Portrait (style default)
- **Draw feel**: `normal` (default)
- **Information density**: `simple` (4 sections, pre-filled from "simple 4-step")
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Focus**: Should we emphasize clean visual steps without assuming one brand of brewer or locking in strict gram recipes the user did not supply?
   - *Accepted recommendation*: Yes, describe medium-fine grounds, wet the filter, bloom briefly, and pour slowly in circles without inventing exact temperatures or gram ratios.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: Home pour-over coffee relies on four calm steps: rinsing the filter, adding grounds, blooming with a small pour, and pouring steadily in circles.
2. **Sections**:
   1. Rinse Paper Filter
   2. Add Ground Coffee
   3. Bloom the Grounds
   4. Pour in Slow Circles
   Count: 4
3. **Relationships**:
   - Step 1 -> Step 2 -> Step 3 -> Step 4 (top-to-bottom numbered brewing sequence).
4. **Visual metaphors**:
   - Step 1: Glass cone dripper over a mug with hot water rinsing a white paper filter.
   - Step 2: Small wooden scoop pouring medium-fine roasted grounds into the cone.
   - Step 3: Gooseneck kettle wetting the dry coffee bed as tiny CO2 bubbles rise.
   - Step 4: Smooth spiral stream pouring evenly over the dark crema bed into a warm mug below.
5. **Layout strategy**: Single-column portrait editorial layout flowing top-to-bottom across four clean rounded cards connected by plain numbered circles and downward arrows.
6. **Colors**: Warm ivory paper background (`#FAF6F0`), roasted espresso brown (`#4A2C2A`), terracotta copper (`#C06C47`), warm caramel (`#D99B52`), and sage leaf green (`#6B8E6B`).
7. **Exact text**:
   - Claims: Zero invented temperatures, gram ratios, or timers.
   - Specimen text: Concise step captions ("Removes papery taste", "Level the coffee bed", "Wait for bubbles to settle", "Keep steady circular pours").

### Confirmation gate (Step 4)

```text
Style: visualkan-infographic   Format: png     Options: layout=numbered-steps, theme=light
Language: English     Quality: high
Size: 1024x1536                Draw feel: normal
Density: simple                Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Four sequential steps brew clean pour-over coffee at home.
Sections: 1. Rinse Paper Filter, 2. Add Ground Coffee, 3. Bloom the Grounds, 4. Pour in Slow Circles
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a clean, well-organized editorial infographic suitable for a lifestyle article or kitchen poster.

CANVAS: Portrait format with a flat, clean warm ivory (#FAF6F0) background and generous margins.

HEADER: "Pour-Over Coffee at Home" in large, bold warm espresso brown (#4A2C2A) sans-serif typography at the top center, set over a clean caramel (#D99B52) colored band, with a crisp subtitle "Four simple steps for a clean, balanced cup" in deep charcoal below.

COLOR PALETTE: Warm coffee-inspired palette of ivory (#FAF6F0), roasted espresso brown (#4A2C2A), terracotta copper (#C06C47), warm caramel (#D99B52), and sage green (#6B8E6B). Use colors consistently across step badges and card accents.

LAYOUT: Single-column top-to-bottom sequence featuring four stacked rounded white cards with thin warm gray borders, leaving comfortable breathing room around every step.

NUMBERED SECTIONS:
- "1. Rinse Paper Filter": Plain filled terracotta copper circle containing white numeral "1" at the left of the card. Flat illustration of a clear glass V-cone dripper holding a white paper filter as hot water pours in. Body text in clean espresso sans-serif reads: "Wet the paper filter and warm the mug, then discard rinse water."
- "2. Add Ground Coffee": Filled caramel circle with numeral "2". Flat illustration of a small wooden coffee scoop adding medium-fine brown grounds into the cone. Body text reads: "Pour in fresh medium-fine grounds and gently shake to level."
- "3. Bloom the Grounds": Filled sage green circle with numeral "3". Flat illustration of a copper gooseneck kettle pouring a thin stream over the grounds as tiny rising bubbles expand. Body text reads: "Wet all grounds evenly and pause while fresh coffee degasses."
- "4. Pour in Slow Circles": Filled espresso brown circle with numeral "4". Flat illustration of a slow spiral pour draining clear amber coffee into a ceramic mug below. Body text reads: "Pour gently from center outward in concentric circles until finished."

ICONS AND ILLUSTRATIONS:
- Style: Clean flat-design editorial illustrations with uniform line weight, matching warm colors across all four cards.

FLOW AND CONNECTIONS:
- Plain straight downward terracotta arrows connecting Card 1 to Card 2, Card 2 to Card 3, and Card 3 to Card 4 along the center spine.

DATA CALLOUTS:
- Small sage green rounded highlight pill at top-right of the fourth card reading "Enjoy fresh!".

FOOTER: Thin espresso rule across the bottom with note "Clean equipment and fresh grounds make the biggest difference."

TYPOGRAPHY: Bold clean sans-serif headings paired with crisp sans-serif body sentences. High contrast and easy to scan at arm's length.

OVERALL FEEL: Like a clear, inviting figure in a coffee shop handbook or weekend magazine. Calm, organized, and uncluttered.
```

</details>

## 4. Generated output

![Pour-over coffee guide infographic](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/infographic/02-pour-over-coffee-guide/output.jpg`
- **Configuration**: `visualkan-infographic` · `png` · `Auto Mode (generate_image)` · `normal` draw feel · `simple` density (`1024x1536`)
- **Sections**:
  1. Rinse Paper Filter
  2. Add Ground Coffee
  3. Bloom the Grounds
  4. Pour in Slow Circles
- **Key relationships**: Sequential steps 1 through 4 linked downward along the central spine.
