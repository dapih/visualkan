[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Mockup example 1: Mobile habit tracker home screen

- **Skill**: `visualkan-mockup`
- **Style settings**: `png` · `1024x1536` (Portrait) · `mobile` device · `polished` draw feel · `moderate` density (5 sections) · `single` frame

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
/visualkan-mockup Polished mobile UI wireframe for a daily habit tracker home screen with a greeting header, streak badge, circular progress summary card, today's habit checklist with toggles, and a bottom navigation bar
```

## 2. Interview summary

### Part 1: Deterministic options

- **Device**: `mobile` (`1024x1536` Portrait, default, pre-filled from "mobile")
- **Output format**: `png` (default)
- **Draw feel**: `polished` (pre-filled from "Polished")
- **Information density**: `moderate` (5 UI sections matching the prompt)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Specimen habit items**: Should we populate the today checklist with four everyday specimen habits (`Morning Walk`, `Read 20 Pages`, `Hydrate`, `Journal`) and mark two as completed?
   - *Accepted recommendation*: Yes, realistic specimen items make checkbox/progress ring states visually clear.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: A single mobile screen gives users an immediate view of today's habit completion progress and lets them check off items with one tap.
2. **Sections**:
   1. Top Greeting Header and Streak Pill
   2. Daily Progress Summary Card
   3. Today's Habit Checklist
   4. Quick Add Floating Action Button
   5. Bottom Tab Navigation Bar
   Count: 5
3. **Relationships**:
   - Top-to-bottom single-column vertical flow inside the smartphone frame: Greeting Header -> Progress Ring Card -> Habit Checklist -> Bottom Tab Bar, with a floating `+` button anchored bottom-right above the tab bar.
4. **Visual metaphors**: Clean grayscale wireframe conventions (dark charcoal `#333333` primary text, light gray `#DDDDDD` borders, blue `#4A90D9` active accents, crisp checkmark toggles, and circular progress arc).
5. **Layout strategy**: Portrait mobile viewport centered on pure white `#FFFFFF` background. Generous vertical spacing (16px card rhythm) inside a clean iPhone-style rounded bezel.
6. **Colors**: Pure white (`#FFFFFF`) background, dark charcoal (`#333333`), medium gray (`#888888`), border gray (`#DDDDDD`), and interactive blue (`#4A90D9` and `#E8F0FE` active fill).
7. **Exact text**:
   - Claims: Zero real user stats.
   - Specimen text: `"Good morning, Alex"`, `"7-day streak"`, `"2 of 4 completed"`, four habit titles (`"Morning Walk"`, `"Read 20 Pages"`, `"Drink Water"`, `"Evening Journal"`), and four bottom tabs (`"Today"`, `"Stats"`, `"Calendar"`, `"Settings"`).

### Confirmation gate (Step 4)

```text
Style: visualkan-mockup   Device: mobile   Format: png     Options: device=mobile, fidelity=wireframe, theme=light
Language: English     Quality: high
Size: 1024x1536           Draw feel: polished
Density: moderate         Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Mobile habit tracker home screen displaying daily progress and one-tap habit toggles.
Sections: 1. Top Greeting Header, 2. Progress Summary Card, 3. Today Checklist, 4. Quick Add Button, 5. Bottom Navigation Bar
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a crisp, high-precision Figma-style wireframe mockup of a mobile daily habit tracker home screen.

BACKGROUND: Completely pure clean white (#FFFFFF) with zero texture and zero gradients.

DEVICE FRAME: A modern smartphone outline (rounded rectangle, iPhone proportions, thin bezels) centered on the canvas, drawn with crisp medium-gray (#999999) lines and a refined soft drop shadow. Includes a clean top dynamic island pill and subtle bottom home indicator bar.

All UI components sit INSIDE the device frame.

SCREEN CONTENTS (top to bottom with clean 16px vertical spacing):
- Navigation/Header: Left-aligned greeting "Good morning, Alex" in bold dark charcoal (#333333) with smaller subtitle "Saturday, Dec 12" below in medium gray (#888888). On the right, a light blue (#E8F0FE) pill badge with a crisp flame outline icon reading "7-day streak" in blue (#4A90D9).
- Progress Summary Card: Full-width rounded card with 1px light gray (#DDDDDD) border and white fill. Inside on the left, a clean blue (#4A90D9) 50% circular progress ring reading "50%". Beside it, bold text "2 of 4 habits done" and smaller gray caption "Keep your momentum going".
- Today's Habit Checklist: Section header "Today's Habits" in semibold charcoal above four neatly stacked rounded list rows:
  - Row 1: Blue filled checkmark circle on left, "Morning Walk" (dark charcoal), small gray tag "Health", right arrow chevron.
  - Row 2: Blue filled checkmark circle on left, "Read 20 Pages" (dark charcoal), small gray tag "Learning", right arrow chevron.
  - Row 3: Unchecked 1.5px gray circle on left, "Drink Water" (dark charcoal), small gray tag "Wellness", right arrow chevron.
  - Row 4: Unchecked 1.5px gray circle on left, "Evening Journal" (dark charcoal), small gray tag "Mindset", right arrow chevron.
- Quick Add Button: Solid dark charcoal (#333333) circular floating action button with crisp white "+" icon anchored at bottom-right just above the navigation bar.
- Bottom Navigation Bar: Clean top border divider separating four horizontal icon+label tabs: "Today" (active, blue #4A90D9 icon and label), "Stats" (gray), "Calendar" (gray), and "Settings" (gray).

SPACING AND LAYOUT:
- Single-column scrollable mobile layout with consistent 16px side margins and even card spacing.
- Clear visual hierarchy separating the summary card from interactive checklist rows.

ANNOTATIONS (outside the device frame):
Minimal or no external annotations so the clean wireframe speaks for itself.

COLORS: Refined grayscale palette using #333333 primary elements, #888888 secondary text, #DDDDDD 1px borders, #4A90D9 interactive blue, and #E8F0FE active highlight.

TYPOGRAPHY: Crisp sans-serif (SF Pro / Inter style) with bold headings, semibold row titles, regular captions, exact baseline alignment, and consistent padding.

OVERALL FEEL: Like a senior UX designer's polished Figma wireframe export ready for design review. Pixel-perfect alignment and balanced whitespace.
```

</details>

## 4. Generated output

![Mobile habit tracker UI wireframe](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/mockup/01-mobile-habit-tracker/output.jpg`
- **Configuration**: `visualkan-mockup` (`mobile` device) · `png` · `Auto Mode (generate_image)` · `polished` draw feel · `moderate` density (`1024x1536`)
- **Sections**:
  1. Top Greeting Header and Streak Pill
  2. Progress Summary Card
  3. Today's Habit Checklist
  4. Quick Add Floating Action Button
  5. Bottom Navigation Bar
- **Specimen text to check**: Greeting (`Alex`), streak (`7-day streak`), progress (`50%`, `2 of 4`), four habit rows, and four tab labels are sample wireframe copy.
