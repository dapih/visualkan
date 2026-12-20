[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Infographic example 1: SQL vs NoSQL databases

- **Skill**: `visualkan-infographic`
- **Style settings**: `png` · `1024x1536` (Portrait) · `polished` draw feel · `moderate` density (5 sections) · `single` frame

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
/visualkan-infographic Compare SQL and NoSQL databases across data model, schema, scaling, consistency, and best use cases in a polished portrait infographic
```

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `png` (default)
- **Size and orientation**: `1024x1536` Portrait (style default, pre-filled)
- **Draw feel**: `polished` (pre-filled)
- **Information density**: `moderate` (5 sections matching the 5 requested axes)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Tone and visual contrast**: Should we pair SQL (slate blue) against NoSQL (olive teal) in clean two-column comparison cards per section?
   - *Accepted recommendation*: Yes, numbered comparison rows from top to bottom make scanning differences effortless.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: SQL databases prioritize structured schemas and strong transactions, whereas NoSQL databases prioritize flexible documents and horizontal scaling.
2. **Sections**:
   1. Data Model (Tables vs Documents/Key-Value)
   2. Schema Rules (Fixed vs Flexible)
   3. Scaling Strategy (Vertical vs Horizontal)
   4. Consistency and Transactions (ACID vs Eventual)
   5. Best Fit Use Cases (Finance/ERP vs Feeds/IoT)
   Count: 5
3. **Relationships**:
   - Top-to-bottom numbered progression comparing SQL on the left against NoSQL on the right inside each of the 5 rows.
4. **Visual metaphors**:
   - Section 1: Grid spreadsheet block vs stacked folder cards.
   - Section 2: Metal blueprint ruler vs elastic rubber-band folder.
   - Section 3: Tall skyscraper tower vs three linked horizontal servers.
   - Section 4: Brass balance scale vs fast synchronized clock gears.
   - Section 5: Bank ledger vault vs live social activity stream.
5. **Layout strategy**: Portrait editorial grid with a full-width header banner, five stacked numbered horizontal comparison cards (SQL left column, NoSQL right column), and a concise summary footer.
6. **Colors**: Warm cream background (`#F5F0E8`), deep charcoal text (`#2D3136`), slate blue (`#3A6EA5`) for SQL, warm terracotta/olive teal (`#2F855A`) for NoSQL, and muted gold (`#D69E2E`) number badges.
7. **Exact text**:
   - Claims: `ACID`, `SQL`, `NoSQL` (traced standard concepts). Zero invented benchmark numbers.
   - Specimen text: `"Rows & Joins"`, `"JSON Documents"` (standard concise comparison labels).

### Confirmation gate (Step 4)

```text
Style: visualkan-infographic   Format: png     Options: layout=comparison, theme=light
Language: English     Quality: high
Size: 1024x1536                Draw feel: polished
Density: moderate              Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: SQL databases favor rigid schemas and strong consistency, while NoSQL databases favor flexible models and horizontal scale.
Sections: 1. Data Model, 2. Schema Rules, 3. Scaling Strategy, 4. Consistency and Transactions, 5. Best Fit Use Cases
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a publication-grade graphic infographic with crisp geometry and clear editorial hierarchy.

CANVAS: Portrait layout with a warm cream (#F5F0E8) background featuring subtle fine paper texture and clean outer margins.

HEADER: "SQL vs NoSQL Databases" in large, bold geometric sans-serif typography at the top center in deep charcoal (#2D3136), with subtitle "Choosing the right database model for your workload" in lighter weight below. Place a clean two-tone header bar beneath the subtitle: "SQL (Relational)" in slate blue (#3A6EA5) on the left and "NoSQL (Non-Relational)" in emerald teal (#2F855A) on the right.

COLOR PALETTE: Cohesive editorial palette of cream (#F5F0E8), slate blue (#3A6EA5), emerald teal (#2F855A), muted amber gold (#D69E2E), light sand (#EAE3D5) card fills, and deep charcoal (#2D3136) text.

LAYOUT: Vertical five-row editorial comparison layout flowing top to bottom. Each numbered row sits inside a rounded white card with a subtle drop shadow, split evenly into a left SQL panel and a right NoSQL panel divided by a thin vertical line.

NUMBERED SECTIONS:
- "1. Data Model": Exact gold geometric hexagon badge with "1" centered at top of card. Left SQL icon shows a crisp structured table grid with label "Fixed rows and columns, table joins". Right NoSQL icon shows fanned JSON folder cards with label "Flexible documents, key-value, or graphs".
- "2. Schema Rules": Gold hexagon badge "2". Left SQL icon of a steel drafting ruler with label "Predefined schema enforced on write". Right NoSQL icon of expandable nested brackets with label "Dynamic fields evolve per record".
- "3. Scaling Strategy": Gold hexagon badge "3". Left SQL icon of one tall vertical server tower with upward arrow labeled "Scales up on stronger hardware". Right NoSQL icon of three linked horizontal server nodes labeled "Scales out across distributed shards".
- "4. Consistency": Gold hexagon badge "4". Left SQL icon of a balanced brass scale labeled "Strict ACID multi-row transactions". Right NoSQL icon of fast sync arrows labeled "Tunable consistency for low latency".
- "5. Best Use Cases": Gold hexagon badge "5". Left SQL icon of a bank ledger vault labeled "Billing, orders, reporting, ERP". Right NoSQL icon of a live activity feed labeled "Sessions, catalogs, real-time IoT".

ICONS AND ILLUSTRATIONS:
- Style: Refined duotone flat icons using slate blue for SQL and emerald teal for NoSQL, crisp geometric lines, never hand-drawn.
- Consistent medium icon size aligned on the outer edge of each column.

FLOW AND CONNECTIONS:
- A thin vertical dotted golden line connects badge 1 down through badges 2, 3, 4, and 5 along the left spine so the eye scans cleanly downward.

DATA CALLOUTS:
- Compact rounded summary pill at bottom-left reading "Pick SQL for strict relations" and bottom-right reading "Pick NoSQL for rapid scale".

FOOTER: Clean thin charcoal rule at the bottom with note "Compare data structure, query patterns, and consistency needs before selecting."

TYPOGRAPHY: Crisp geometric sans-serif headers with tight tracking and readable regular-weight sans-serif body copy. Every label horizontal, aligned, and high contrast.

OVERALL FEEL: Like a high-craft poster from an engineering handbook or modern technical publication. Balanced whitespace, unmistakable hierarchy, zero clutter.
```

</details>

## 4. Generated output

![SQL vs NoSQL infographic](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/infographic/01-sql-vs-nosql/output.jpg`
- **Configuration**: `visualkan-infographic` · `png` · `Auto Mode (generate_image)` · `polished` draw feel · `moderate` density (`1024x1536`)
- **Sections**:
  1. Data Model
  2. Schema Rules
  3. Scaling Strategy
  4. Consistency
  5. Best Use Cases
- **Key relationships**: Vertical numbered progression comparing relational SQL features (left) against non-relational NoSQL features (right) per row.
