[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · **Parameters** · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md) · **EN** | [ID](id/parameters.md)

# Parameters reference

Every Visualkan skill shares a core set of parameters and adds style-specific options where the layout needs them.

## How to set parameters

You do not need to memorize any flags. Start with a plain topic, and the skill guides you through each unset option in Part 1 of the interview. To skip questions, include choices in plain language or `option=value` shorthand inside your initial prompt. Legacy CLI flags (`--style`, `--draw-level`, `--complexity`) were retired in `v0.1.0`.

Plain language:

```text
/visualkan-mockup Hi-fi dark desktop admin dashboard in 3 frames
```

Shorthand:

```text
/visualkan-mockup device=desktop, fidelity=hi-fi, theme=dark, frames=3 Admin dashboard
```

## Shared parameters (all six skills)

| Parameter | Values and default | What it controls | Prompt examples |
|---|---|---|---|
| Output format | `png` (default), `svg` | Saved file type and generation mode (`standard` or `vector`). Existing SVGs can be re-themed locally with `retheme-svg` using `editorial-slate`, `warm-studio`, `nordic-blueprint`, `high-contrast-mono`, or `--primary-color #HEX` | `as svg` or `format=svg` |
| Size and orientation | Style or device default, `landscape` (`1536x1024`), `portrait` (`1024x1536`), `square` (`1024x1024`), or custom `WxH` (`256` to `4096`) | Image aspect ratio and pixel dimensions | `portrait` or `size=1024x1536` |
| Draw feel | `sketch`, `normal` (default), `polished` | Line character, finish level, and texture | `rough sketch` or `draw_feel=polished` |
| Information density | `simple` (3 to 4 sections), `moderate` (5 to 7 sections; default except presentation), `detailed` (8 to 12 sections) | Number of content sections and detail depth | `detailed` or `density=simple` |
| Frame mode | `single` (default), `multi-frame` (3 to 5 frames; mode depends on style) | Single image or a 3 to 5 frame series generated concurrently under one timestamp (`batch-generate` in API Mode, or parallel native calls in Auto Mode when supported) | `in 4 frames` or `frames=multi-frame` |
| Output language | Any language (defaults to your input language) | Text language for labels inside the image, set during the interview rather than a CLI flag | `with English labels` or `language=Japanese` |
| Output | `image only` (default), `image + markdown brief` | Saves a sibling `<prefix>_<timestamp>.md` brief with YAML frontmatter metadata (created date, style, AI agent, route, models) plus outputs, prompt, referenced file names only, parameters table, visual spec, and final prompts | `save markdown brief` or `output=image+brief` |
| Generation route and quality | Auto Mode (default on supported AI agents; switchable per run) or API Mode (`openai`, `gemini`, or `openrouter` plus model ID); quality `draft`, `standard`, or `high` (default) | Which image backend runs and generation quality (OpenAI `draft`=`low`, `standard`=`medium`, `high`=`high`; mapped on supported OpenRouter models, with `standard` mapped to `high` on `flux-3-1-image`; ignored with a note on models without quality tiers) | `use API Mode with OpenAI gpt-image-2.6-sunburst` or `provider=openai, quality=draft` |
| Reference images (`--ref`, `--anchor-first`) | Optional repeatable `--ref <path>` (PNG/JPEG/WEBP, `<=10 MB`, `3 MB` total on `riverflow-v2.6-pro`), plus `--anchor-first` on `png` `batch-generate` | Anchors visual consistency across frames via OpenAI `POST /v1/images/edits` multipart, Gemini `inlineData`, or OpenRouter `input_references`. Fails fast on models with `supports_ref: false` or above `max_refs` | `match brand-ref.png` or `anchor-first 3-slide deck` |

## Style-specific parameters and examples

### `visualkan-whiteboard`

- **Defaults.** `1536x1024` (landscape), `moderate` density, `progressive-build` multi-frame mode.

| Parameter | Values | Default | What it controls |
|---|---|---|---|
| `theme` | `light`, `dark` | `light` | White dry-erase board (`light`) or deep slate chalkboard (`dark`) |

Plain language:

```text
/visualkan-whiteboard Explain how DNS works as a sketch portrait whiteboard in 3 frames
```

Shorthand:

```text
/visualkan-whiteboard orientation=portrait, draw_feel=sketch, frames=3 Explain how DNS works
```

### `visualkan-infographic`

- **Defaults.** `1024x1536` (portrait), `moderate` density, `progressive-build` multi-frame mode.

| Parameter | Values | Default | What it controls |
|---|---|---|---|
| `layout` | `numbered-steps`, `comparison`, `timeline`, `summary-cards`, `bento-grid`, `comparison-matrix`, `hierarchical-layers`, `funnel`, `circular-flow`, `dense-modules` | `numbered-steps` | Spatial archetype loaded lazily from `references/layouts/<layout>.md` (`1536x1024` preferred for `timeline`, `comparison`, `comparison-matrix`) |
| `visual_style` | `editorial-clean`, `craft-handmade`, `morandi-journal`, `blueprint-tech`, `bold-graphic`, `aged-academia`, `ikea-manual`, `retro-grid`, `custom` | `editorial-clean` | Visual craft and palette loaded lazily from `references/styles/<visual_style>.md` (skipped when `custom`) |
| `theme` | `light`, `dark` | `light` | Light or dark surface contrast matching the chosen `visual_style` |

Plain language:

```text
/visualkan-infographic Compare SQL and NoSQL side by side in polished detail
```

Shorthand:

```text
/visualkan-infographic layout=comparison, draw_feel=polished, density=moderate Compare SQL and NoSQL
```

### `visualkan-presentation`

- **Defaults.** `1536x1024` (landscape), `simple` density (3 to 4 takeaways), `slide-deck` multi-frame mode.

| Parameter | Values | Default | What it controls |
|---|---|---|---|
| `theme` | `auto`, `dark`, `light` | `auto` | Slide background tone and foreground contrast |

Plain language:

```text
/visualkan-presentation Summarize our Q3 launch on a dark keynote slide with 3 takeaways
```

Shorthand:

```text
/visualkan-presentation theme=dark, density=simple, frames=slide-deck Q3 launch summary
```

### `visualkan-diagram`

- **Defaults.** `1024x1024` square, `moderate` density, and `progressive-build` multi-frame mode. Mermaid `LR`, `RL`, or 4+ sequence actors select `1536x1024` automatically, and tall `TD` or `TB` flows select `1024x1536`.

| Parameter | Values | Default | What it controls |
|---|---|---|---|
| `theme` | `light`, `dark` | `light` | Diagram background and contrast palette |

Plain language:

```text
/visualkan-diagram Draw a dark-mode polished OAuth2 login flow as an SVG
```

Shorthand:

```text
/visualkan-diagram theme=dark, draw_feel=polished, format=svg OAuth2 login flow
```

### `visualkan-mindmap`

- **Defaults.** `1536x1024` (landscape), `moderate` density, `progressive-build` multi-frame mode.

| Parameter | Values | Default | What it controls |
|---|---|---|---|
| `variant` | `colorful`, `structured` | `colorful` | Organic radial branches (`colorful`) or XMind-style orthogonal layout (`structured`) |
| `theme` | `light`, `dark` | `light` | Light or dark background contrast for branch nodes |

Plain language:

```text
/visualkan-mindmap Create a structured XMind-style map of Python testing tools with detailed density
```

Shorthand:

```text
/visualkan-mindmap variant=structured, density=detailed Python testing tools
```

### `visualkan-mockup`

- **Defaults.** `moderate` density, `user-flow` multi-frame mode. Size follows `device`: `mobile` (`1024x1536`), `tablet` (`1024x1536`), `tablet-landscape` (`1536x1024`), `desktop` (`1536x1024`).

| Parameter | Values | Default | What it controls |
|---|---|---|---|
| `device` | `mobile`, `tablet`, `tablet-landscape`, `desktop` | `mobile` | Device frame chrome and default canvas dimensions |
| `platform` | `auto`, `ios`, `android`, `web`, `desktop` | `auto` | OS/browser chrome cues inside the selected device frame |
| `fidelity` | `wireframe`, `hi-fi` | `wireframe` | Low-fidelity grayscale wireframe or full-color high-fidelity UI |
| `theme` | `light`, `dark` | `light` | Interface background and color palette inside the device frame |

Plain language:

```text
/visualkan-mockup Hi-fi dark-mode desktop admin dashboard with 4 metric cards and an orders table
```

Shorthand:

```text
/visualkan-mockup device=desktop, fidelity=hi-fi, theme=dark Admin dashboard with 4 metric cards and orders table
```
