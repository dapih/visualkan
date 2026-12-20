[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Mindmap example 2: Q3 product roadmap (structured variant)

- **Skill**: `visualkan-mindmap`
- **Style settings**: `png` · `1536x1024` (Landscape) · `structured` variant · `polished` draw feel · `moderate` density (5 branches) · `single` frame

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
/visualkan-mindmap Create a polished structured XMind-style map for a Q3 product roadmap covering Core API, Onboarding, Mobile App, Reliability, and Billing with priority and status badges
```

## 2. Interview summary

### Part 1: Deterministic options

- **Variant**: `structured` (XMind/data-oriented, pre-filled from "structured XMind-style")
- **Output format**: `png` (default)
- **Size and orientation**: `1536x1024` Landscape (style default)
- **Draw feel**: `polished` (pre-filled from "polished")
- **Information density**: `moderate` (5 main branches)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Specimen metadata**: Since you did not list specific dates or owner teams, should we use clean specimen status pills (`ON TRACK`, `IN REVIEW`, `PLANNED`) and priority tags (`HIGH`, `MED`) and disclose them in the summary?
   - *Accepted recommendation*: Yes, mark specimen badges clearly in the delivery summary while keeping roadmap deliverables concise.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: The Q3 product roadmap balances five workstreams (Core API, Onboarding, Mobile App, Reliability, Billing) tracked by explicit priority and status badges.
2. **Sections**:
   1. Core API
   2. Onboarding
   3. Mobile App
   4. Reliability
   5. Billing
   Count: 5
3. **Relationships**:
   - All five branches connect symmetrically from `Q3 Product Roadmap`.
   - Cross-dependency dashed arrow from `Core API` to `Mobile App`: `v2 endpoints`.
   - Cross-dependency dashed arrow from `Onboarding` to `Billing`: `trial handoff`.
4. **Visual metaphors**: Crisp corporate XMind-style rounded boxes, thin orthogonal/curved 2px connectors, muted color-coded borders, and aligned inline metadata pills.
5. **Layout strategy**: Symmetrical left-and-right structured tree centered on `Q3 Product Roadmap` (3 branches on the right, 2 branches on the left) with even vertical spacing and zero branch crossings.
6. **Colors**: Flat light gray `#F8F9FA` background, dark slate center node (`#2C3E50`), steel blue (`#5B7B9A`), sage green (`#6B8E6B`), dusty teal (`#5B8E8E`), muted coral (`#C27B6B`), and slate purple (`#7B6B8E`), with `#333333` headers and `#666666` body text.
7. **Exact text**:
   - Claims: Five roadmap pillars traced from prompt.
   - Specimen text: Sub-deliverables (`Batch webhooks`, `Guided checklist`, `Offline draft sync`, `Multi-region failover`, `Usage alerts`) and specimen badges (`HIGH`, `MED`, `ON TRACK`, `IN REVIEW`, `PLANNED`, item counts).

### Confirmation gate (Step 4)

```text
Style: visualkan-mindmap   Variant: structured   Format: png     Options: variant=structured, theme=light
Language: English     Quality: high
Size: 1536x1024            Draw feel: polished
Density: moderate          Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Five Q3 product workstreams aligned with priority tags and delivery status badges.
Sections: 1. Core API, 2. Onboarding, 3. Mobile App, 4. Reliability, 5. Billing
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a clean, structured, data-oriented mind map in the style of XMind or MindMeister. Organized, muted, and information-dense with compact inline metadata badges ready for an executive strategy deck.

CANVAS: Flat minimal light gray (#F8F9FA) landscape background with zero paper texture and clean margins.

DRAW LEVEL: Polished corporate BI export precision with exact 2px geometric connectors, consistent corner radii, and pixel-aligned badges.

CENTER NODE: Centered rounded rectangle filled in muted dark slate (#2C3E50) with a thin 1px darker border, crisp white bold sans-serif text "Q3 Product Roadmap", and a small monochrome calendar grid line icon on the left.

MAIN BRANCHES: Five crisp 2px muted-color connectors splitting symmetrically from the center node (three extending to the right, two extending to the left) with smooth gentle bends:
- Branch 1 (top-right, steel blue #5B7B9A): Level 1 rounded box labeled "Core API" with small pill badge "3 items".
- Branch 2 (middle-right, sage green #6B8E6B): Level 1 rounded box labeled "Onboarding" with small pill badge "2 items".
- Branch 3 (bottom-right, dusty teal #5B8E8E): Level 1 rounded box labeled "Mobile App" with small pill badge "2 items".
- Branch 4 (top-left, muted coral #C27B6B): Level 1 rounded box labeled "Reliability" with small pill badge "2 items".
- Branch 5 (bottom-left, slate purple #7B6B8E): Level 1 rounded box labeled "Billing" with small pill badge "2 items".

SUB-BRANCHES (Level 2): Neatly stacked horizontal bordered pills connected by 1.5px lines in matching muted branch colors, with inline priority and status badges:
- Under "Core API": "Batch webhooks" ("HIGH", green check "ON TRACK"), "Rate limit headers" ("MED", green check "ON TRACK"), "SDK v2 release" ("HIGH", yellow dot "IN REVIEW").
- Under "Onboarding": "Guided checklist" ("HIGH", green check "ON TRACK"), "Sample templates" ("MED", gray pill "PLANNED").
- Under "Mobile App": "Offline draft sync" ("HIGH", yellow dot "IN REVIEW"), "Push alerts" ("MED", gray pill "PLANNED").
- Under "Reliability": "Failover drills" ("HIGH", green check "ON TRACK"), "Latency budgets" ("HIGH", yellow dot "IN REVIEW").
- Under "Billing": "Usage alerts" ("HIGH", green check "ON TRACK"), "Annual invoices" ("MED", gray pill "PLANNED").

CROSS-CONNECTIONS: Two thin dashed gray arrows linking cross-branch dependencies: "v2 endpoints" from Core API down to Mobile App, and "trial handoff" from Onboarding across to Billing.

LAYOUT RULES: Enforce strict visual hierarchy via typographic weight and size, equal vertical spacing between sibling sub-branches, zero overlapping lines, and generous whitespace.

COLORS: Muted desaturated business palette of steel blue (#5B7B9A), sage green (#6B8E6B), dusty teal (#5B8E8E), muted coral (#C27B6B), and slate purple (#7B6B8E), with dark charcoal (#333333) node titles and medium gray (#666666) secondary labels.

TYPOGRAPHY: Exact clean sans-serif hierarchy (Inter/Roboto style), left-aligned inside nodes, zero hand-drawn or decorative fonts anywhere.

OVERALL FEEL: High-resolution vector export from a business intelligence or strategy planning tool, ready to drop straight into a board presentation.
```

</details>

## 4. Generated output

![Q3 product roadmap structured mind map](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/mindmap/02-q3-roadmap-structured/output.jpg`
- **Configuration**: `visualkan-mindmap` (`structured` variant) · `png` · `Auto Mode (generate_image)` · `polished` draw feel · `moderate` density (`1536x1024`)
- **Sections**:
  1. Core API
  2. Onboarding
  3. Mobile App
  4. Reliability
  5. Billing
- **Key relationships**: `Core API` -> `Mobile App` (`v2 endpoints`); `Onboarding` -> `Billing` (`trial handoff`).
- **Specimen text to check**: Sub-deliverable names, priority badges (`HIGH`, `MED`), status pills (`ON TRACK`, `IN REVIEW`, `PLANNED`), and item counts were added as realistic roadmap specimen copy.
