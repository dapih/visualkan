[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Mindmap example 1: Learning piano (colorful variant)

- **Skill**: `visualkan-mindmap`
- **Style settings**: `png` · `1536x1024` (Landscape) · `colorful` variant · `normal` draw feel · `moderate` density (5 branches) · `single` frame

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
/visualkan-mindmap Build a colorful radial mind map for a beginner learning piano
```

## 2. Interview summary

### Part 1: Deterministic options

- **Variant**: `colorful` (organic radial, default, pre-filled from "colorful")
- **Output format**: `png` (default)
- **Size and orientation**: `1536x1024` Landscape (style default)
- **Draw feel**: `normal` (default)
- **Information density**: `moderate` (5 main branches)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Main branches**: Should we organize the beginner roadmap into five practical branches (`Posture & Keys`, `Reading Music`, `Rhythm & Timing`, `Basic Chords`, `Daily Practice`)?
   - *Accepted recommendation*: Yes, those five areas balance physical technique, theory, and practice habits for a beginner.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: Beginners build steady piano fluency by combining relaxed hand posture, basic music reading, steady rhythm, core chords, and short daily practice.
2. **Sections**:
   1. Posture and Keys
   2. Reading Music
   3. Rhythm and Timing
   4. Basic Chords
   5. Daily Practice
   Count: 5
3. **Relationships**:
   - All five main branches radiate from `Learning Piano`.
   - Cross-link from `Reading Music` to `Basic Chords`: `spot triad shapes`.
   - Cross-link from `Rhythm and Timing` to `Daily Practice`: `use a metronome`.
4. **Visual metaphors**:
   - Center node: Open grand piano keyboard crest inside a warm coral-teal hub.
   - Branch icons: Curved hand over keys, treble clef staff, brass pendulum metronome, three-finger chord triad, and small hourglass timer.
5. **Layout strategy**: Centered radial organic tree in landscape orientation. Five tapered curved branches radiate clockwise starting at top-left and fill the canvas evenly without overlapping.
6. **Colors**: Warm off-white textured background (`#FAF9F6`), cherry red (`Posture & Keys`), ocean blue (`Reading Music`), emerald green (`Rhythm & Timing`), golden amber (`Basic Chords`), and deep purple (`Daily Practice`).
7. **Exact text**:
   - Claims: Zero invented practice minute targets or grade levels.
   - Specimen text: Short horizontal leaf phrases ("Relaxed wrists", "Find middle C", "Treble & bass clefs", "Count steady beats", "Major & minor triads", "Slow hands separate").

### Confirmation gate (Step 4)

```text
Style: visualkan-mindmap   Variant: colorful   Format: png     Options: variant=colorful, theme=light
Language: English     Quality: high
Size: 1536x1024            Draw feel: normal
Density: moderate          Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Five connected practice areas help beginners learn piano steadily.
Sections: 1. Posture and Keys, 2. Reading Music, 3. Rhythm and Timing, 4. Basic Chords, 5. Daily Practice
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a bright, colorful radial mind map illustration. Organic curved branches radiate outward from a central concept with clear hierarchy and joyful visual personality.

CANVAS: Warm cream-white (#FAF9F6) landscape background with subtle fine paper texture and clean margins.

DRAW LEVEL: Keep the palette bright and saturated across every branch. Normal clean tapered vector curves with smooth stroke weights.

CENTER NODE: Prominent rounded pill in the exact center filled with deep teal (#0F766E) and soft drop shadow behind it:
- Text: "Learning Piano" in large, bold crisp white horizontal sans-serif text.
- Small crisp white piano-key icon above the title inside the center hub.

MAIN BRANCHES: Five thick, tapered, gracefully curved branches radiating outward from the center node:
- Branch 1 (top-left): Cherry red (#E11D48) curve ending at a light-rose pill node labeled "Posture & Keys" with a small curved-hand icon.
- Branch 2 (top-right): Ocean blue (#0284C7) curve ending at a sky-blue pill node labeled "Reading Music" with a treble clef icon.
- Branch 3 (right): Emerald green (#059669) curve ending at a mint-tinted pill node labeled "Rhythm & Timing" with a metronome pendulum icon.
- Branch 4 (bottom-right): Golden amber (#D97706) curve ending at a warm yellow pill node labeled "Basic Chords" with three highlighted piano keys icon.
- Branch 5 (bottom-left): Deep purple (#7C3AED) curve ending at a lavender pill node labeled "Daily Practice" with a small hourglass icon.

SUB-BRANCHES (Level 2): From each Level 1 pill, extend 3 thinner matching curved twigs ending in crisp horizontal text labels:
- From "Posture & Keys": "Bench height", "Curved relaxed fingers", "Find middle C".
- From "Reading Music": "Treble & bass clefs", "Note intervals", "Key signatures".
- From "Rhythm & Timing": "Quarter & eighth notes", "Count steady beats", "Metronome drills".
- From "Basic Chords": "Major & minor triads", "Chord inversions", "Left-hand roots".
- From "Daily Practice": "Short daily sessions", "Hands separate first", "Slow problem spots".

DECORATIVE ELEMENTS:
- Small colorful junction dots where Level 2 twigs split from Level 1 nodes.
- Two thin dashed gray cross-link curves with short labels: "spot triad shapes" joining Reading Music and Basic Chords, and "keep steady pulse" joining Rhythm & Timing and Daily Practice.

COLORS: Vivid saturated rainbow palette of cherry red, ocean blue, emerald green, golden amber, and deep purple around a deep teal center node.

TYPOGRAPHY: Clean rounded sans-serif kept strictly horizontal across every branch and leaf label (never rotated sideways). Clear size step-down from Center to Level 1 to Level 2.

OVERALL FEEL: Tasteful visual thinking tool export. Balanced, energetic, uncluttered, and encouraging for a music beginner.
```

</details>

## 4. Generated output

![Learning piano colorful mind map](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/mindmap/01-learning-piano-colorful/output.jpg`
- **Configuration**: `visualkan-mindmap` (`colorful` variant) · `png` · `Auto Mode (generate_image)` · `normal` draw feel · `moderate` density (`1536x1024`)
- **Sections**:
  1. Posture & Keys
  2. Reading Music
  3. Rhythm & Timing
  4. Basic Chords
  5. Daily Practice
- **Key relationships**: Radial branches around `Learning Piano`, plus cross-links `spot triad shapes` and `keep steady pulse`.
