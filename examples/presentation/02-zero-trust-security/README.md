[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Presentation example 2: Zero Trust security pillars

- **Skill**: `visualkan-presentation`
- **Style settings**: `png` · `1536x1024` (Landscape) · `normal` draw feel · `moderate` density (5 sections) · `single` frame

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
/visualkan-presentation Explain the core pillars of Zero Trust architecture for an engineering briefing: verify explicitly, least privilege, assume breach, micro-segmentation, and continuous monitoring
```

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `png` (default)
- **Size and orientation**: `1536x1024` Landscape (style default)
- **Draw feel**: `normal` (default)
- **Information density**: `moderate` (5 pillars matching the prompt)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Visual metaphor**: Should we center the slide on a layered security shield protecting an internal app core, surrounded by the five enforcement pillars?
   - *Accepted recommendation*: Yes, one crisp layered shield diagram in the center-right paired with five short takeaway callouts on the left keeps the technical briefing scannable.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: Zero Trust replaces implicit network trust with continuous verification, least-privilege access, and isolated blast zones around every resource.
2. **Sections**:
   1. Verify Explicitly
   2. Least Privilege Access
   3. Assume Breach
   4. Micro-Segmentation
   5. Continuous Monitoring
   Count: 5
3. **Relationships**:
   - All five enforcement pillars feed inward into the central "Protected Workload" perimeter gate before any request reaches data.
4. **Visual metaphors**:
   - Primary visual: Concentric security shield in the center-right showing an outer identity checkpoint, segmented hexagonal zones inside, and a central data core.
   - Supporting callout markers: ID badge, scoped key, blast-door partition, segmented grid cells, and radar pulse wave.
5. **Layout strategy**: Clean conference slide on a crisp light background. Top-left title, five compact numbered bullet points stacked cleanly on the left half, and one dominant layered Zero Trust shield graphic anchored on the right half.
6. **Colors**: Crisp off-white background (`#F8FAFC`), deep slate navy (`#1E293B`), cobalt blue (`#2563EB`), emerald green (`#059669`), and muted amber (`#D97706`).
7. **Exact text**:
   - Claims: `"Never trust, always verify"` (well-known Zero Trust maxim). Zero invented breach or latency statistics.
   - Specimen text: Short pillar taglines ("Check identity and device posture", "Grant minimum needed scope", "Contain lateral movement").

### Confirmation gate (Step 4)

```text
Style: visualkan-presentation   Format: png     Options: theme=light
Language: English     Quality: high
Size: 1536x1024                 Draw feel: normal
Density: moderate               Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Zero Trust enforces continuous verification, least privilege, and micro-segmentation around every request.
Sections: 1. Verify Explicitly, 2. Least Privilege Access, 3. Assume Breach, 4. Micro-Segmentation, 5. Continuous Monitoring
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a visually striking keynote presentation slide explaining Zero Trust security architecture. This should look like a crisp engineering conference briefing slide.

CANVAS: Widescreen format on a clean solid light slate background (#F8FAFC) with one subtle pale-blue geometric corner accent shape at bottom-right.

TITLE: "Zero Trust Architecture" in large, bold clean sans-serif text positioned top-left in deep slate navy (#1E293B) with a clean cobalt blue (#2563EB) underline rule and subtitle "Never trust, always verify" directly below in medium gray.

VISUAL HIERARCHY: One dominant concentric shield diagram on the right half of the slide paired with five clean numbered takeaways stacked down the left half.

PRIMARY VISUAL:
A large, crisp vector concentric security shield centered on the right half of the slide with consistent stroke weight. Outer cobalt blue ring labeled "Identity & Device Check", middle emerald green segmented hexagon ring showing isolated cells labeled "Micro-Segmented Zones", and inner dark navy core vault labeled "Protected Apps & Data". Small clean incoming arrows stop at checkpoint gates around the ring.

SUPPORTING ELEMENTS:
- Top-right badge beside the shield showing a small radar wave icon labeled "Continuous Telemetry".
- Left-to-right thin horizontal connector line linking the takeaways list into the shield's outer checkpoint ring.

KEY POINTS:
Five concise takeaways displayed vertically on the left half with round cobalt blue numbered bullets:
- "1. Verify Explicitly": Authenticate user, device, and context on every call.
- "2. Least Privilege": Grant just-enough, just-in-time access scope.
- "3. Assume Breach": Design every boundary assuming an attacker is inside.
- "4. Micro-Segmentation": Isolate workloads to shrink lateral blast radius.
- "5. Continuous Monitoring": Watch live signals and revoke risky sessions fast.

COLORS:
Crisp off-white background (#F8FAFC), deep slate navy text (#1E293B), cobalt blue (#2563EB), emerald green (#059669), and muted amber (#D97706) accents.

DESIGN DETAILS:
- Restrained geometric accents only, crisp 1.5px vector outlines, ample white space around both halves of the slide.

TYPOGRAPHY: Clean sans-serif (Inter / Helvetica style) in bold headings and regular body weight. Every label horizontal, aligned, and easy to read from the back row.

OVERALL FEEL: Clean, authoritative engineering conference deck. Structured, legible, and free of decorative clutter.
```

</details>

## 4. Generated output

![Zero Trust security presentation slide](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/presentation/02-zero-trust-security/output.jpg`
- **Configuration**: `visualkan-presentation` · `png` · `Auto Mode (generate_image)` · `normal` draw feel · `moderate` density (`1536x1024`)
- **Sections**:
  1. Verify Explicitly
  2. Least Privilege Access
  3. Assume Breach
  4. Micro-Segmentation
  5. Continuous Monitoring
- **Key relationships**: All five enforcement pillars feed into the outer verification ring protecting segmented workloads and core data.
