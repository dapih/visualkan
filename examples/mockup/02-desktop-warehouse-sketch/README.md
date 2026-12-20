[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Mockup example 2: Desktop warehouse admin dashboard (sketch)

- **Skill**: `visualkan-mockup`
- **Style settings**: `png` · `1536x1024` (Landscape) · `desktop` device · `sketch` draw feel · `moderate` density (5 sections) · `single` frame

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
/visualkan-mockup Sketch a desktop warehouse admin dashboard wireframe with a left sidebar, top search bar with user avatar, four KPI summary cards, and a recent orders table with status pills
```

## 2. Interview summary

### Part 1: Deterministic options

- **Device**: `desktop` (`1536x1024` Landscape, pre-filled from "desktop")
- **Output format**: `png` (default)
- **Draw feel**: `sketch` (pre-filled from "Sketch")
- **Information density**: `moderate` (5 UI areas)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Wireframe specimen data**: Should we populate the four stat cards and four sample order rows with clear wireframe specimen labels (`Open Orders`, `Low Stock`, `Shipped Today`, `Returns`, plus sample IDs `#1042` through `#1045`) and call them out in the summary?
   - *Accepted recommendation*: Yes, realistic specimen metrics and rows make a dashboard wireframe scannable during early UX brainstorming.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: A desktop warehouse admin dashboard gives operations staff quick sidebar navigation, top search, four high-level KPI cards, and a scannable order status table.
2. **Sections**:
   1. Left Navigation Sidebar
   2. Top Search Bar and Avatar
   3. Four KPI Stat Cards
   4. Recent Orders Data Table
   5. UX Margin Callout Annotations
   Count: 5
3. **Relationships**:
   - Persistent left sidebar drives the main right-hand content pane (top bar above KPI row, KPI row above Recent Orders table).
4. **Visual metaphors**: Early-stage UX sketchbook wireframe inside a hand-drawn browser window, using marker strokes, diagonal hatching on active buttons/selected nav, crossed `"[Image]"` avatar box, and thin external callout arrows.
5. **Layout strategy**: Landscape desktop browser frame centered on subtle dot-grid paper, leaving clean outer margins for 3 external UX callout notes.
6. **Colors**: Pure white (`#FFFFFF`) dot-grid paper, black and dark gray marker lines, light gray hatching, and light blue marker accents strictly on interactive links and active status highlights.
7. **Exact text**:
   - Claims: Zero real warehouse metrics.
   - Specimen text: URL (`https://warehouse.example.com`), sidebar links (`Orders`, `Inventory`, `Shipments`, `Settings`), KPI cards (`Open Orders: 42`, `Low Stock: 8`, `Shipped Today: 19`, `Returns: 3`), and 4 order rows (`#1042` to `#1045` with `Packed`, `In Transit`, `Pending` status pills).

### Confirmation gate (Step 4)

```text
Style: visualkan-mockup   Device: desktop   Format: png     Options: device=desktop, fidelity=wireframe, theme=light
Language: English     Quality: high
Size: 1536x1024           Draw feel: sketch
Density: moderate         Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Hand-drawn desktop warehouse admin dashboard wireframe with sidebar, KPI cards, and orders table.
Sections: 1. Left Sidebar, 2. Top Search & Avatar, 3. Four KPI Cards, 4. Recent Orders Table, 5. UX Annotations
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a hand-drawn wireframe mockup of a desktop warehouse operations admin dashboard.

BACKGROUND: Pure white (#FFFFFF) paper with a subtle dot-grid notebook texture.

DEVICE FRAME: A desktop browser window frame centered on the canvas (leaving clean margins on left and right for external annotations) with a top browser bar showing hand-drawn circles for window controls and a rough URL bar reading "https://warehouse.example.com". Drawn with dark gray marker lines and slightly uneven hand-sketched borders.

All UI components sit INSIDE the browser window.

SCREEN CONTENTS (multi-column desktop layout):
- Left Navigation Sidebar: Narrow left column separated by a sketched vertical line, showing top title "OpsHub" and four nav items stacked vertically: "Orders" (highlighted with light blue marker fill), "Inventory", "Shipments", and "Settings".
- Top Bar (above main workspace): Hand-drawn rounded search input box on left with magnifying glass doodle and placeholder "Search orders or SKU...", plus a small square crossed placeholder avatar box labeled "[Image]" on the top-right.
- Four KPI Stat Cards (horizontal 4-column row): Four hand-drawn rounded rectangles side by side:
  - Card 1: "Open Orders" with large sketched number "42"
  - Card 2: "Low Stock" with large sketched number "8"
  - Card 3: "Shipped Today" with large sketched number "19"
  - Card 4: "Returns" with large sketched number "3"
- Recent Orders Data Table (full width below KPI cards): Hand-ruled header row ("Order ID", "Customer", "Items", "Status", "Action") and four neat specimen rows ("#1042", "#1043", "#1044", "#1045") showing sketched status pills ("Packed", "In Transit", "Pending") and light blue underlined "View" action links, plus a primary hatched button labeled "+ New Order" at top-right of the table.

SPACING AND LAYOUT:
- Multi-column desktop layout with left sidebar and full-width right workspace, generous 24px spacing rhythm between top bar, KPI row, and table.

ANNOTATIONS (outside the device frame):
- Thin gray (#AAAAAA) hand-drawn callout arrows from outside the browser pointing to key elements:
  - Left margin arrow pointing to sidebar: "Persistent module nav"
  - Top-right margin arrow pointing to search bar: "Global SKU & ID search"
  - Bottom-right margin arrow pointing to table pills: "Filterable status pills"

COLORS: Primarily grayscale marker lines (black, dark gray, light gray hatching) with light blue marker accents used ONLY for the active sidebar item and interactive links.

TYPOGRAPHY: Fine-tip marker handwriting throughout, slightly thicker marker strokes for headings and thinner marker writing for table rows and labels, all horizontal and readable.

OVERALL FEEL: Like a page from a UX designer's sprint sketchbook. Quick, conceptual, focused on layout hierarchy, and unmistakably an early wireframe.
```

</details>

## 4. Generated output

![Desktop warehouse admin dashboard wireframe sketch](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/mockup/02-desktop-warehouse-sketch/output.jpg`
- **Configuration**: `visualkan-mockup` (`desktop` device) · `png` · `Auto Mode (generate_image)` · `sketch` draw feel · `moderate` density (`1536x1024`)
- **Sections**:
  1. Left Navigation Sidebar
  2. Top Search Bar and Avatar
  3. Four KPI Stat Cards
  4. Recent Orders Data Table
  5. UX Margin Annotations
- **Specimen text to check**: URL (`warehouse.example.com`), KPI figures (`42`, `8`, `19`, `3`), and 4 order rows (`#1042` to `#1045`) are sample wireframe copy.
