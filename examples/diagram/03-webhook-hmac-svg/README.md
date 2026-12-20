[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Diagram example 3: Webhook HMAC verification (native accessible SVG + zero-API re-theme)

- **Skill**: `visualkan-diagram`
- **Style settings**: `svg` · `1024x1024` (landscape viewBox `960x440`) · `polished` draw feel · `simple` density (4 actors) · `single` frame · `nordic-blueprint` theme (`light` + zero-API `dark` re-theme)

## Provenance

| Field | Value |
| --- | --- |
| `visualkan_version` | `0.2.0` |
| `date` | `2026-12-20` |
| `agent_harness` | `Antigravity` |
| `llm_model` | `unknown` |
| `image_model` | `none (LLM-authored SVG + sanitize-svg + retheme-svg)` |
| `route` | `LLM-authored SVG` |
| `est_cost` | `$0.00` |

## 1. Initial prompt

```text
/visualkan-diagram Render a clean webhook HMAC signature verification diagram (Sender -> Webhook Endpoint -> HMAC Verifier -> Job Queue, plus 401 reject loop) as native accessible svg using nordic-blueprint, then show a dark re-themed version without extra API calls.
```

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `svg` (LLM-authored XML validated by `sanitize-svg`)
- **Style options**: `theme=light` (`nordic-blueprint` preset), re-themed to `dark` via `retheme-svg`
- **Draw feel**: `polished`
- **Information density**: `simple` (4 actors)
- **Frame mode**: `single`
- **Output**: `image only`

### Part 2: Adaptive brainstorming

- Confirmed zero API cost using deterministic SVG markup plus `sanitize-svg` and zero-API `retheme-svg`.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: Verify the HMAC signature over raw request bytes in constant time before enqueueing any webhook event.
2. **Sections**:
   1. Sender
   2. Webhook Endpoint
   3. HMAC Verifier
   4. Job Queue
   Count: 4
3. **Relationships**:
   - Sender -> Webhook Endpoint: `1. HTTPS`
   - Webhook Endpoint -> HMAC Verifier: `2. Verify`
   - HMAC Verifier -> Job Queue: `3. Valid`
   - HMAC Verifier -> Webhook Endpoint (dashed): `401 Invalid`
4. **Visual metaphors**: Crisp rounded actor boxes with orthogonal arrows, directional markers, and a bottom security checklist bar.
5. **Layout strategy**: Horizontal left-to-right flow with dashed reject return loop below and concise security rules footer.
6. **Colors**: `nordic-blueprint` light (`bg #F1F5F9`, `surface #FFFFFF`, `text #0B1E3B`, `accent #0369A1`, `accent2 #1D4ED8`, `border #BFD0E0`), swapped locally via `retheme-svg --preset nordic-blueprint --mode dark`.
7. **Exact text**:
   - Claims: `POST /webhooks`, `hmac.compare_digest`, `401 Invalid` (traced protocol terms).
   - Specimen text: None.
   - Connective text: `1. HTTPS`, `2. Verify`, `3. Valid`.

### Confirmation gate (Step 4)

```text
Style: visualkan-diagram     Options: theme=light (nordic-blueprint)
Format: svg                  Language: English       Quality: high
Size: 1024x1024              Draw feel: polished
Density: simple              Frames: 1
Output: image only
API calls: 0 (LLM-authored SVG)   Output dir: examples/diagram/03-webhook-hmac-svg/
Route: LLM-authored SVG -> sanitize-svg (+ zero-API retheme-svg)
Core concept: Verify incoming webhook HMAC signatures in constant time before enqueueing work.
Sections: 1. Sender, 2. Webhook Endpoint, 3. HMAC Verifier, 4. Job Queue
```

<details>
<summary>Full image prompt specification</summary>

```text
Create a clear, accurate technical diagram explaining webhook HMAC signature verification across four services. Every box, arrow, and label must remain crisp, horizontal, and unambiguous as standalone flat SVG XML with zero paper grain, zero smudges, zero gradients, and zero drop shadows.

CANVAS: Clean light Nordic Blueprint flat solid background (#F1F5F9) framing a white inner surface panel (#FFFFFF) with rounded corners and thin slate-blue border (#BFD0E0). Accessible SVG root uses role="img", a descriptive <title>, vk- prefixed internal IDs, and inline --vk-* CSS custom properties for zero-API re-theming.

TITLE: "Webhook HMAC Signature Verification" positioned at top-left in bold deep navy (#0B1E3B) sans-serif, with subtitle "Constant-time signature check before queuing any incoming webhook event" directly below in muted slate (#3B5272).

DIAGRAM TYPE: Horizontal architecture flow with four sequential actors and one dashed rejection return path routed cleanly beneath the main row.

NODES/ELEMENTS:
- Node 1 (left): Rounded rectangle filled #F1F5F9 with 2px accent border #0369A1 labeled "Sender" and monospace sublabel "Signs raw body".
- Node 2 (center-left): Rounded rectangle filled #F1F5F9 with 2px accent border #0369A1 labeled "Webhook Endpoint" and monospace sublabel "POST /webhooks".
- Node 3 (center-right): Rounded rectangle filled #F1F5F9 with 2px secondary accent border #1D4ED8 labeled "HMAC Verifier" and monospace sublabel "hmac.compare_digest".
- Node 4 (right): Rounded rectangle filled #F1F5F9 with 2px accent border #0369A1 labeled "Job Queue" and monospace sublabel "Async worker".
- Footer bar (bottom): Shaded band listing the three core security rules in crisp horizontal text and noting the accessible SVG contract.

CONNECTIONS:
- From Sender to Webhook Endpoint: solid horizontal arrow in #0369A1 labeled "1. HTTPS" above the segment.
- From Webhook Endpoint to HMAC Verifier: solid horizontal arrow in #1D4ED8 labeled "2. Verify" above the segment.
- From HMAC Verifier to Job Queue: solid horizontal arrow in #0369A1 labeled "3. Valid" above the segment.
- From HMAC Verifier back to Webhook Endpoint: dashed orthogonal return path routed below the actors in #3B5272 with a pill badge reading "401 Invalid".
- All connectors obey the six connector-routing rules: clean ports, zero crossings, zero lines behind labels, consistent arrowheads, open whitespace labels, and consistent line meaning.

TYPOGRAPHY: Clean sans-serif headers paired with crisp monospace technical sublabels aligned horizontally at consistent baselines.

OVERALL FEEL: Engineering-grade print-ready SVG diagram ready for security documentation, RFCs, and zero-API light/dark re-theming via retheme-svg.
```

</details>

## 4. Generated output

Light theme (`nordic-blueprint` light, sanitized via `sanitize-svg`):

![Webhook HMAC Signature Verification SVG (light)](output.svg)

Dark theme (re-themed from `output.svg` at zero API cost via `retheme-svg --preset nordic-blueprint --mode dark`):

![Webhook HMAC Signature Verification SVG (dark)](output-dark.svg)

## 5. Delivery summary

- **Saved files**: `examples/diagram/03-webhook-hmac-svg/output.svg` and `output-dark.svg`
- **Configuration**: `visualkan-diagram` · `svg` · `LLM-authored SVG` · `polished` · `simple` · `nordic-blueprint` (`light` + `dark`)
- **Zero-API command used**:
  ```bash
  python skills/visualkan-diagram/scripts/visualkan_runtime.py retheme-svg --input-file examples/diagram/03-webhook-hmac-svg/output.svg --preset nordic-blueprint --mode dark
  ```
- **Sections**: 1. Sender, 2. Webhook Endpoint, 3. HMAC Verifier, 4. Job Queue
- **Key relationships**: Forward HMAC verification path (`1` to `3`) plus dashed `401 Invalid` reject loop.
