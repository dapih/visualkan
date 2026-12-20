[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Whiteboard example 1: How DNS resolution works

- **Skill**: `visualkan-whiteboard`
- **Style settings**: `png` · `1536x1024` (Landscape) · `normal` draw feel · `moderate` density (6 sections) · `single` frame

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
/visualkan-whiteboard Explain how DNS resolution works
```

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `png` (default)
- **Size and orientation**: `1536x1024` Landscape (style default)
- **Draw feel**: `normal` (default)
- **Information density**: `moderate` (5 to 7 sections, default)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Audience and focus**: Who is the main reader?
   - *Accepted recommendation*: Developers learning web fundamentals who want to trace one lookup from typing a domain name to receiving an IP address.
2. **Scope**: Should we trace the six sequential stages (`Browser & OS Cache` -> `Recursive Resolver` -> `Root Nameserver` -> `TLD Nameserver` -> `Authoritative Nameserver` -> `IP Returned`)?
   - *Accepted recommendation*: Yes, six sequential steps along a clear left-to-right path.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: A browser translates a human-readable domain name into a numeric IP address through a stepped lookup across caches and three DNS server tiers.
2. **Sections**:
   1. Browser and OS Cache
   2. Recursive Resolver
   3. Root Nameserver
   4. TLD Nameserver
   5. Authoritative Nameserver
   6. IP Returned to Browser
   Count: 6
3. **Relationships**:
   - Browser and OS Cache -> Recursive Resolver: `cache miss`
   - Recursive Resolver -> Root Nameserver: `asks for .com`
   - Root Nameserver -> Recursive Resolver: `points to TLD`
   - Recursive Resolver -> TLD Nameserver: `asks for example.com`
   - TLD Nameserver -> Recursive Resolver: `points to auth server`
   - Recursive Resolver -> Authoritative Nameserver: `requests exact IP`
   - Authoritative Nameserver -> Recursive Resolver: `returns IP record`
   - Recursive Resolver -> IP Returned to Browser: `caches and delivers`
4. **Visual metaphors**:
   - Browser and OS Cache: An open laptop screen with a small sticky-note pad beside it.
   - Recursive Resolver: A busy desk clerk holding a telephone and flipping through an address book.
   - Root Nameserver: A large stone signpost pointing toward multiple country-code and domain flags.
   - TLD Nameserver: A library filing cabinet labeled ".com" with open drawers.
   - Authoritative Nameserver: A locked brass vault door displaying a single verified index card.
   - IP Returned to Browser: A green checkmark stamp landing on a web page window.
5. **Layout strategy**: Two-row winding S-curve layout across the whiteboard. The eye enters at the top-center title, drops to top-left Stage 1, moves right through Stages 2 and 3, curves down to bottom-right Stage 4, moves left through Stage 5, and finishes at bottom-left Stage 6.
6. **Colors**: Warm white board background; ocean blue (Stage 1), deep purple (Stage 2), cherry red (Stage 3), tangerine orange (Stage 4), emerald green (Stage 5), and forest green (Stage 6), with charcoal marker ink for arrows and body labels.
7. **Exact text**:
   - Claims: `example.com` (specimen domain), `DNS` (traced). Zero invented latency numbers or percentages.
   - Specimen text: `"example.com"`, `"93.184.216.34"` (standard IANA example IP).

### Confirmation gate (Step 4)

```text
Style: visualkan-whiteboard   Format: png     Options: theme=light
Language: English     Quality: high
Size: 1536x1024               Draw feel: normal
Density: moderate             Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: How a browser translates a domain name into an IP address through caches and three DNS server tiers.
Sections: 1. Browser and OS Cache, 2. Recursive Resolver, 3. Root Nameserver, 4. TLD Nameserver, 5. Authoritative Nameserver, 6. IP Returned to Browser
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a hand-drawn whiteboard visual explanation. The image should look like an educator crafted an energetic, clear whiteboard illustration with purposeful layout and readable marker strokes.

CANVAS: A large landscape whiteboard with a clean white surface, a plain aluminum frame edge around the perimeter, and two faint erased marker traces in the upper corner.

TITLE: "How DNS Resolution Works" written in large, bold, steady marker hand-lettering with slight natural stroke variation across the top center. Use ocean blue for the title text with a thick curved tangerine orange underline and a small hand-drawn magnifying glass beside the heading.

LAYOUT: Two-row winding S-curve path across the whiteboard. The top row flows left to right across Stages 1, 2, and 3. A large curved arrow on the right drops down to Stage 4 at bottom-right, then the bottom row flows right to left across Stages 5 and 6 at bottom-left.

SECTIONS:
- "1. Browser & OS Cache" in bold ocean blue marker text at top-left inside a rounded ocean blue rectangle. Illustration of an open laptop screen next to a small yellow sticky-note pad. Smaller pen text reads: "Checks local memory first for example.com".
- "2. Recursive Resolver" in bold deep purple marker text at top-center inside a purple cloud border. Illustration of a friendly stick-figure desk clerk holding a handset and flipping a tabbed directory. Smaller pen text reads: "Your ISP or DNS helper does the legwork".
- "3. Root Nameserver" in bold cherry red marker text at top-right inside a red rounded box. Illustration of a wooden directional signpost holding three pointing slats labeled ".com", ".org", and ".net". Smaller pen text reads: "Knows where each top-level domain lives".
- "4. TLD Nameserver" in bold tangerine orange marker text at bottom-right inside an orange banner box. Illustration of a two-drawer filing cabinet with a bold ".com" tag on the top drawer. Smaller pen text reads: "Points to the domain's name server".
- "5. Authoritative Server" in bold emerald green marker text at bottom-center inside a green double-lined box. Illustration of an open steel safe holding a single glowing index card with an IP address. Smaller pen text reads: "Holds the final answer for example.com".
- "6. IP Returned to Browser" in bold dark teal marker text at bottom-left inside a teal rounded rectangle with a bold star accent. Illustration of a crisp browser window with a large green checkmark stamp and the label "93.184.216.34". Smaller pen text reads: "Page loads and resolver caches answer".

CONNECTIONS:
- A thick curved charcoal arrow from Section 1 to Section 2 labeled "cache miss".
- A solid cherry red arrow from Section 2 to Section 3 labeled "where is .com?".
- A dashed purple return arrow below it labeled "try TLD server".
- A large sweeping orange arrow curving down the right margin from Section 3 to Section 4 labeled "asks .com TLD".
- A solid emerald green arrow from Section 4 to Section 5 labeled "asks auth server".
- A thick teal arrow from Section 5 to Section 6 labeled "returns IP & caches".

DECORATIVE ELEMENTS:
- Small supporting whiteboard doodles near stages: two small stars beside Section 6, a lightbulb doodle near Section 2, and a tiny clock icon near the cache note.
- Small margin callout speech bubble near the center reading "Key: cached for next visit!".

COLORS: Use a vivid marker palette of ocean blue, deep purple, cherry red, tangerine orange, emerald green, and dark teal on the clean white board, with charcoal ink for labels and arrows. Give each section its own dominant marker color and keep neighboring sections visually distinct.

TYPOGRAPHY: Confident educator handwriting throughout. Thick Expo-style dry-erase marker strokes for the main title and section headings, paired with clean thinner pen-style handwriting for step explanations and arrow labels. All text horizontal and easy to read.

OVERALL FEEL: Energetic, educational, and well-organized, like walking into a classroom after a clear visual lecture. Every element earns its space and the eye naturally follows the S-curve from browser request to loaded page.
```

</details>

## 4. Generated output

![How DNS resolution works whiteboard](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/whiteboard/01-how-dns-works/output.jpg`
- **Configuration**: `visualkan-whiteboard` · `png` · `Auto Mode (generate_image)` · `normal` draw feel · `moderate` density (`1536x1024`)
- **Sections**:
  1. Browser and OS Cache
  2. Recursive Resolver
  3. Root Nameserver
  4. TLD Nameserver
  5. Authoritative Server
  6. IP Returned to Browser
- **Key relationships**: `cache miss` -> `where is .com?` -> `try TLD server` -> `asks .com TLD` -> `asks auth server` -> `returns IP & caches`
- **Specimen text to check**: `example.com` and `93.184.216.34` (standard documentation domain and IP).
