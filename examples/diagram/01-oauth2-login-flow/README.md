[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Diagram example 1: OAuth 2.0 Authorization Code flow

- **Skill**: `visualkan-diagram`
- **Style settings**: `png` · `1024x1024` (Square) · `polished` draw feel · `moderate` density (5 sections) · `single` frame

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
/visualkan-diagram Draw a polished sequence diagram of the OAuth 2.0 Authorization Code flow between User Browser, App Backend, and Authorization Server
```

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `png` (default)
- **Size and orientation**: `1024x1024` Square (style default)
- **Draw feel**: `polished` (pre-filled from "polished")
- **Information density**: `moderate` (5 steps)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Sequence scope**: Should we show the five core exchanges ending at protected resource access without PKCE/refresh token branches so labels stay crisp in one square diagram?
   - *Accepted recommendation*: Yes, show the three actors (`User Browser`, `App Backend`, `Authorization Server`) across the five numbered exchanges.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: OAuth 2.0 keeps user credentials and access tokens off the browser by passing a short-lived authorization code that the app backend exchanges directly with the authorization server.
2. **Sections**:
   1. Login Redirect
   2. User Consent and Code Return
   3. Backend Code Exchange
   4. Access Token Issued
   5. Authenticated API Session
   Count: 5
3. **Relationships**:
   - User Browser -> App Backend: `1. Clicks Sign In`
   - App Backend -> Authorization Server (via Browser redirect): `2. Redirects to login`
   - Authorization Server -> User Browser -> App Backend: `3. Returns auth code`
   - App Backend -> Authorization Server: `4. POST /token (code + secret)`
   - Authorization Server -> App Backend: `5. Returns access_token`
4. **Visual metaphors**:
   - Three clean top-aligned actor boxes (`User Browser`, `App Backend`, `Authorization Server`) with dashed vertical lifelines and crisp horizontal sequence arrows.
   - Padlock badge on the secure back-channel `POST /token` exchange.
5. **Layout strategy**: Square UML sequence diagram with three vertical swimlanes spaced evenly from left to right and five numbered horizontal steps flowing strictly top to bottom.
6. **Colors**: Pure white background (`#FFFFFF`) with faint alignment grid, slate navy headers (`#1E293B`), cobalt blue front-channel arrows (`#2563EB`), emerald green back-channel secure exchange (`#059669`), and light gray shaded zone (`#F1F5F9`) highlighting the server-to-server zone.
7. **Exact text**:
   - Claims: `OAuth 2.0`, `POST /token`, `access_token` (traced standard protocol terms). Zero invented token TTLs.
   - Specimen text: `redirect_uri`, `code=xyz` (concise protocol parameter hints).

### Confirmation gate (Step 4)

```text
Style: visualkan-diagram   Format: png     Options: theme=light
Language: English     Quality: high
Size: 1024x1024            Draw feel: polished
Density: moderate          Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: OAuth 2.0 exchanges an authorization code on the secure backend rather than exposing tokens to the browser.
Sections: 1. Login Redirect, 2. User Consent and Code Return, 3. Backend Code Exchange, 4. Access Token Issued, 5. Authenticated API Session
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a clear, accurate technical sequence diagram explaining the OAuth 2.0 Authorization Code flow. Every actor box, arrow, and label must be crisp, unambiguous, and publication-ready.

CANVAS: Flat pure white (#FFFFFF) square background with a very subtle low-opacity alignment grid and balanced margins.

DRAW LEVEL: Polished engineering precision with exact grid-aligned geometry, uniform corner radii, and clean typographic spacing.

TITLE: "OAuth 2.0 Authorization Code Flow" at top-center in deep slate navy (#1E293B) sans-serif bold text.

DIAGRAM TYPE: Sequence diagram with three vertical actor lifelines flowing top to bottom.

NODES/ELEMENTS:
- Actor 1 (top-left): Rounded rectangle in cobalt blue (#2563EB) fill with white bold label "User Browser" and small browser window icon, connected downward to a dashed gray vertical lifeline.
- Actor 2 (top-center): Rounded rectangle in deep slate navy (#1E293B) fill with white bold label "App Backend" and small server icon, connected downward to a dashed gray vertical lifeline.
- Actor 3 (top-right): Rounded rectangle in emerald green (#059669) fill with white bold label "Auth Server" and small key-shield icon, connected downward to a dashed gray vertical lifeline.

CONNECTIONS:
- Step 1 (top): Solid cobalt blue one-way arrow from User Browser to App Backend labeled "1. GET /login".
- Step 2: Solid cobalt blue one-way arrow from User Browser to Auth Server labeled "2. Redirect with client_id & redirect_uri".
- Step 3: Dashed cobalt blue return arrow from Auth Server to User Browser labeled "3. User signs in, returns code".
- Step 4: Solid cobalt blue arrow from User Browser to App Backend labeled "4. Callback ?code=...".
- Step 5 (inside shaded back-channel box): Thick solid emerald green arrow from App Backend to Auth Server labeled "5. POST /token (code + client_secret)".
- Step 6 (inside shaded back-channel box): Solid emerald green return arrow from Auth Server to App Backend labeled "6. Returns access_token".

LEGEND/KEY: Compact bottom legend box explaining blue solid/dashed arrows as "Front-Channel (Browser)" and emerald green arrows as "Back-Channel (Server-to-Server)".

ANNOTATIONS:
- Small green padlock badge next to Step 5 reading "Secret stays off browser".

GROUPING:
- Shaded light slate container (#F1F5F9) with thin dashed emerald border enclosing Steps 5 and 6 across App Backend and Auth Server, labeled "Secure Back-Channel".

TYPOGRAPHY: Precise technical sans-serif hierarchy with crisp bold actor titles, clean medium numbered message labels, and consistent baseline alignment.

OVERALL FEEL: Figure from published API documentation or an architecture RFC. Exact, typeset, and easy to follow.
```

</details>

## 4. Generated output

![OAuth 2.0 Authorization Code sequence diagram](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/diagram/01-oauth2-login-flow/output.jpg`
- **Configuration**: `visualkan-diagram` · `png` · `Auto Mode (generate_image)` · `polished` draw feel · `moderate` density (`1024x1024`)
- **Sections**:
  1. Login Redirect
  2. User Consent and Code Return
  3. Backend Code Exchange
  4. Access Token Issued
  5. Authenticated API Session
- **Key relationships**: Front-channel browser redirects (`1` to `4`) followed by the grouped back-channel server exchange (`5` and `6`).
- **Specimen text to check**: `?code=...`, `client_id`, `redirect_uri` (standard OAuth parameter placeholders).
