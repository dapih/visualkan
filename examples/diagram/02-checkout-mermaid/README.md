[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Diagram example 2: Mermaid checkout flow conversion

- **Skill**: `visualkan-diagram`
- **Style settings**: `png` · `1024x1024` (Square) · `normal` draw feel · `moderate` density (5 sections) · `single` frame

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

````text
/visualkan-diagram Convert this Mermaid diagram into a clean technical diagram:

```mermaid
flowchart TD
  A[Cart Ready] --> B[Validate Stock]
  B -->|In Stock| C{Payment}
  B -->|Out of Stock| D[Notify User]
  subgraph Payment
    C -->|Card| E[Charge Gateway]
    C -->|Wallet| F[Token Charge]
  end
  E --> G[Confirm Order]
  F --> G
```
````

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `png` (default)
- **Size and orientation**: `1024x1024` Square (style default)
- **Draw feel**: `normal` (default)
- **Information density**: `moderate` (5 logical groups across the 7 Mermaid nodes)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Mermaid fidelity**: Every node (`Cart Ready`, `Validate Stock`, `Payment`, `Notify User`, `Charge Gateway`, `Token Charge`, `Confirm Order`), edge label (`In Stock`, `Out of Stock`, `Card`, `Wallet`), and the `Payment` subgraph are preserved word for word. Should we keep top-to-bottom flowchart direction (`TD`)?
   - *Accepted recommendation*: Yes, keep top-to-bottom flow and render the `Payment` subgraph as a clear shaded container.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: An e-commerce checkout checks inventory before routing valid orders through a Payment subgraph (Card or Wallet) to order confirmation.
2. **Sections**:
   1. Cart Initiation (`Cart Ready`)
   2. Inventory Validation (`Validate Stock`)
   3. Stock Failure Branch (`Notify User`)
   4. Payment Subgraph (`Payment` decision, `Charge Gateway`, `Token Charge`)
   5. Order Confirmation (`Confirm Order`)
   Count: 5
3. **Relationships**:
   - Cart Ready -> Validate Stock
   - Validate Stock -> Payment: `In Stock`
   - Validate Stock -> Notify User: `Out of Stock`
   - Payment -> Charge Gateway: `Card`
   - Payment -> Token Charge: `Wallet`
   - Charge Gateway -> Confirm Order
   - Token Charge -> Confirm Order
4. **Visual metaphors**: Clean technical flowchart nodes (rounded rectangles, decision diamond, and shaded subgraph box) preserving exact Mermaid shapes.
5. **Layout strategy**: Top-to-bottom hierarchical flowchart (`TD`). `Cart Ready` enters at top-center, branches at `Validate Stock` toward `Notify User` on the right and the grouped `Payment` subgraph below, then converges onto `Confirm Order` at the bottom.
6. **Colors**: Flat white background (`#FFFFFF`), slate blue (`Cart Ready`, `Validate Stock`), warm coral/red (`Notify User`), soft amber (`Payment` diamond and subgraph), and emerald green (`Confirm Order`).
7. **Exact text**:
   - Claims: Every Mermaid node and edge label is traced verbatim (`Cart Ready`, `Validate Stock`, `Payment`, `Notify User`, `Charge Gateway`, `Token Charge`, `Confirm Order`, `In Stock`, `Out of Stock`, `Card`, `Wallet`). Zero invented text.

### Confirmation gate (Step 4)

```text
Style: visualkan-diagram   Format: png     Options: theme=light
Language: English     Quality: high
Size: 1024x1024            Draw feel: normal
Density: moderate          Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: E-commerce checkout validates inventory, processes card or wallet payment inside a grouped subgraph, and confirms the order.
Sections: 1. Cart Ready, 2. Validate Stock, 3. Notify User, 4. Payment Subgraph, 5. Confirm Order
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a clear, accurate technical flowchart diagram converted from a Mermaid graph. Every node label, edge label, and subgraph boundary must match the source exactly.

CANVAS: Clean flat white (#FFFFFF) square background with crisp margins.

DRAW LEVEL: Normal clean vector style with uniform 2px strokes, balanced spacing, and crisp readability.

TITLE: "E-Commerce Checkout Flow" at top-center in deep charcoal (#1E293B) sans-serif bold text.

DIAGRAM TYPE: Flowchart flowing top-to-bottom (`TD`).

NODES/ELEMENTS:
- Node A (top-center): Rounded rectangle in slate blue (#3B82F6) light fill with blue border, label "Cart Ready".
- Node B (upper-center below A): Rounded rectangle in slate blue (#3B82F6) light fill with blue border, label "Validate Stock".
- Node D (upper-right beside B): Rounded rectangle in soft coral red (#FEE2E2) fill with red border (#DC2626), label "Notify User".
- Node C (center inside Payment container): Diamond shape in warm amber (#FEF3C7) fill with amber border (#D97706), label "Payment".
- Node E (lower-left inside Payment container): Rounded rectangle in amber-tinted white fill with amber border, label "Charge Gateway".
- Node F (lower-right inside Payment container): Rounded rectangle in amber-tinted white fill with amber border, label "Token Charge".
- Node G (bottom-center below Payment container): Rounded rectangle in emerald green (#D1FAE5) fill with green border (#059669), label "Confirm Order".

CONNECTIONS:
- Solid dark gray orthogonal arrow from "Cart Ready" down to "Validate Stock".
- Solid green-tinted arrow from "Validate Stock" down to "Payment" labeled "In Stock".
- Solid red arrow from "Validate Stock" right to "Notify User" labeled "Out of Stock".
- Solid amber arrow from "Payment" down-left to "Charge Gateway" labeled "Card".
- Solid amber arrow from "Payment" down-right to "Token Charge" labeled "Wallet".
- Solid emerald arrow from "Charge Gateway" down-right to "Confirm Order".
- Solid emerald arrow from "Token Charge" down-left to "Confirm Order".

GROUPING:
- Dashed amber container box (#FFFBEB tint) surrounding "Payment", "Charge Gateway", and "Token Charge", titled "Payment" at its top-left corner.

LEGEND/KEY: Compact clean note at bottom-left reading "Converted from Mermaid flowchart TD".

TYPOGRAPHY: Clean technical sans-serif in two consistent sizes: medium-bold for node titles and smaller regular weight for exact edge labels.

OVERALL FEEL: Engineering wiki architecture figure. Accurate, balanced, zero overlapping arrows, and instantly traceable from start to confirmation.
```

</details>

## 4. Generated output

![Mermaid checkout flow technical diagram](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/diagram/02-checkout-mermaid/output.jpg`
- **Configuration**: `visualkan-diagram` · `png` · `Auto Mode (generate_image)` · `normal` draw feel · `moderate` density (`1024x1024`)
- **Sections**:
  1. Cart Ready
  2. Validate Stock
  3. Notify User
  4. Payment Subgraph (`Payment`, `Charge Gateway`, `Token Charge`)
  5. Confirm Order
- **Key relationships**: `In Stock` -> `Payment` (`Card` / `Wallet`) -> `Confirm Order`; `Out of Stock` -> `Notify User`.
