[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Presentation example 1: Async-first remote team habits

- **Skill**: `visualkan-presentation`
- **Style settings**: `png` · `1536x1024` (Landscape) · `polished` draw feel · `simple` density (3 sections) · `single` frame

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
/visualkan-presentation A polished keynote slide summarizing three async-first remote team habits: written decisions, focused work blocks, and clear handoffs
```

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `png` (default)
- **Size and orientation**: `1536x1024` Landscape (style default)
- **Draw feel**: `polished` (pre-filled from "polished")
- **Information density**: `simple` (3 takeaways, pre-filled)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Slide aesthetic**: Should we use a deep navy dark-mode keynote look with one bold central triangular flywheel graphic uniting the three habits?
   - *Accepted recommendation*: Yes, dark navy background with crisp geometric visual hierarchy fits an executive keynote slide.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: Remote teams move faster and stay calmer when written decisions, protected deep-work blocks, and explicit timezone handoffs reinforce one another.
2. **Sections**:
   1. Written Decisions First
   2. Protected Focus Blocks
   3. Clear Timezone Handoffs
   Count: 3
3. **Relationships**:
   - Written Decisions -> Focus Blocks -> Clear Handoffs -> Written Decisions (continuous triangular loop around the central goal: "High-Trust Async Team").
4. **Visual metaphors**:
   - Primary visual: Three interlocking geometric orbital arcs forming a clean glowing triangle around a bright center hub labeled "Async-First Culture".
   - Supporting icon 1: Document page with checkmark.
   - Supporting icon 2: Shielded hourglass / clock dial.
   - Supporting icon 3: Relay baton passing across a globe arc.
5. **Layout strategy**: Asymmetric keynote split: bold title top-left, dominant circular/triangular primary graphic on the left-center two-thirds, and three stacked crisp takeaway blocks on the right third.
6. **Colors**: Deep midnight navy background (`#0F172A`), crisp white headline text (`#F8FAFC`), electric cyan (`#38BDF8`), warm amber (`#FBBF24`), and mint green (`#34D399`).
7. **Exact text**:
   - Claims: Zero invented productivity percentages or meeting-hour numbers.
   - Specimen text: Concise slide bullet copy ("Write docs before meetings", "Guard uninterrupted maker time", "Leave context for the next zone").

### Confirmation gate (Step 4)

```text
Style: visualkan-presentation   Format: png     Options: theme=dark
Language: English     Quality: high
Size: 1536x1024                 Draw feel: polished
Density: simple                 Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Written decisions, protected focus blocks, and explicit timezone handoffs reinforce an async-first remote team.
Sections: 1. Written Decisions First, 2. Protected Focus Blocks, 3. Clear Timezone Handoffs
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a visually striking keynote presentation slide explaining async-first remote team habits. The composition should be bold, minimal, and immediately scannable from across a room.

CANVAS: Widescreen format with a deep midnight navy (#0F172A) solid background featuring smooth, controlled subtle vignetting toward the outer edges.

TITLE: "Async-First Remote Habits" in extra-large, bold modern sans-serif text positioned top-left in crisp white (#F8FAFC), with tight tracking, optical alignment, and a short electric cyan (#38BDF8) horizontal accent bar underneath.

VISUAL HIERARCHY: One dominant central-left geometric flywheel illustration supported by three balanced takeaway cards aligned along the right column and generous negative space.

PRIMARY VISUAL:
A large, clean geometric triangle cycle on the left-center of the slide built from three smooth, grid-aligned glowing curved arcs in electric cyan, warm amber (#FBBF24), and mint green (#34D399), all orbiting a refined dark-glass center circle reading "Calm Execution". Exact geometry with soft, subtle drop shadows and sharp directional arrowheads between arcs.

SUPPORTING ELEMENTS:
- Top-left arc node: Crisp cyan icon of a clean document page with a checkmark, labeled "Write Decisions".
- Bottom-left arc node: Crisp amber icon of a clean hourglass inside a shield outline, labeled "Protect Focus".
- Bottom-right arc node: Crisp mint green icon of a relay arc across two meridian lines, labeled "Clean Handoffs".

KEY POINTS:
Three crisp takeaway items stacked vertically along the right third with generous baseline spacing and custom colored square bullet glyphs:
- "01  Written Decisions First" in bold white with smaller slate-gray line "Document context and options so teammates read on their own clock."
- "02  Protected Focus Blocks" in bold white with smaller slate-gray line "Guard long uninterrupted blocks free from instant chat pings."
- "03  Clear Timezone Handoffs" in bold white with smaller slate-gray line "End every shift with explicit status, blockers, and next owner."

COLORS:
Deep midnight navy background (#0F172A), crisp white headline text (#F8FAFC), electric cyan (#38BDF8), warm amber (#FBBF24), and mint green (#34D399) accents.

DESIGN DETAILS:
- Zero clutter or background doodles, relying on deliberate dark negative space and clean geometric contrast.
- Consistent 1px subtle border lines around the three right-hand takeaway blocks.

TYPOGRAPHY: Sharp conference typographic scale in clean modern sans-serif (Inter style), tight header tracking, generous body leading, and crisp white-on-navy contrast.

OVERALL FEEL: Product-launch keynote slide from a world-class conference talk. Impeccable alignment, confident whitespace, understood within three seconds.
```

</details>

## 4. Generated output

![Remote work playbook presentation slide](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/presentation/01-remote-work-playbook/output.jpg`
- **Configuration**: `visualkan-presentation` · `png` · `Auto Mode (generate_image)` · `polished` draw feel · `simple` density (`1536x1024`)
- **Sections**:
  1. Written Decisions First
  2. Protected Focus Blocks
  3. Clear Timezone Handoffs
- **Key relationships**: Continuous cycle uniting written decisions, focus blocks, and timezone handoffs around calm execution.
