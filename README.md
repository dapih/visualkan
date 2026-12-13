<p align="center">
  <img src="./assets/readme/hero-dark.svg#gh-dark-mode-only" width="100%" alt="Visualkan — AI agent skills that turn notes, prompts, and Mermaid diagrams into planned visual explanations" />
  <img src="./assets/readme/hero-light.svg#gh-light-mode-only" width="100%" alt="Visualkan — AI agent skills that turn notes, prompts, and Mermaid diagrams into planned visual explanations" />
</p>

<div align="center">

**Visualkan** turns your ideas, notes, and Mermaid diagrams into clear visual explanations directly inside your AI agent — with a confirmation plan before any image renders.

[![CI](https://img.shields.io/github/actions/workflow/status/dapih/visualkan/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/dapih/visualkan/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/dapih/visualkan?style=flat-square)](https://github.com/dapih/visualkan/releases)
[![License: MIT](https://img.shields.io/github/license/dapih/visualkan?style=flat-square)](https://github.com/dapih/visualkan/blob/main/LICENSE)

[Quick Start](#quick-start) · [Examples](examples/README.md) · [How It Works](#how-it-works) · [Styles](#pick-the-style-you-need) · [Install](#install-visualkan) · [Models](#supported-models) · [Docs](#documentation)

</div>

---

## Real outputs across six standalone styles

Every example below links to its full prompt, interview choices, mid-work brief, and generated image:

<div align="center">

<table>
  <tr>
    <td align="center" width="33%">
      <a href="examples/whiteboard/01-how-dns-works/README.md">
        <img src="examples/whiteboard/01-how-dns-works/output.jpg" width="270" alt="Whiteboard example: How DNS works" />
      </a><br />
      <a href="examples/whiteboard/01-how-dns-works/README.md"><strong>Whiteboard</strong></a><br />
      <sub>Teaching boards &amp; sketches</sub>
    </td>
    <td align="center" width="33%">
      <a href="examples/presentation/01-remote-work-playbook/README.md">
        <img src="examples/presentation/01-remote-work-playbook/output.jpg" width="270" alt="Presentation example: Async-first remote work" />
      </a><br />
      <a href="examples/presentation/01-remote-work-playbook/README.md"><strong>Presentation</strong></a><br />
      <sub>Keynote slides &amp; takeaways</sub>
    </td>
    <td align="center" width="33%">
      <a href="examples/mindmap/01-learning-piano-colorful/README.md">
        <img src="examples/mindmap/01-learning-piano-colorful/output.jpg" width="270" alt="Mindmap example: Learning the piano" />
      </a><br />
      <a href="examples/mindmap/01-learning-piano-colorful/README.md"><strong>Mindmap</strong></a><br />
      <sub>Organic &amp; structured maps</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="examples/diagram/01-oauth2-login-flow/README.md">
        <img src="examples/diagram/01-oauth2-login-flow/output.jpg" height="230" alt="Diagram example: OAuth 2.0 login flow" />
      </a><br />
      <a href="examples/diagram/01-oauth2-login-flow/README.md"><strong>Diagram</strong></a><br />
      <sub>Flows, sequences &amp; Mermaid</sub>
    </td>
    <td align="center" width="33%">
      <a href="examples/infographic/01-sql-vs-nosql/README.md">
        <img src="examples/infographic/01-sql-vs-nosql/output.jpg" height="230" alt="Infographic example: SQL vs. NoSQL databases" />
      </a><br />
      <a href="examples/infographic/01-sql-vs-nosql/README.md"><strong>Infographic</strong></a><br />
      <sub>Comparisons &amp; timelines</sub>
    </td>
    <td align="center" width="33%">
      <a href="examples/mockup/01-mobile-habit-tracker/README.md">
        <img src="examples/mockup/01-mobile-habit-tracker/output.jpg" height="230" alt="Mockup example: Mobile habit tracker" />
      </a><br />
      <a href="examples/mockup/01-mobile-habit-tracker/README.md"><strong>Mockup</strong></a><br />
      <sub>Wireframes &amp; hi-fi UI</sub>
    </td>
  </tr>
</table>

<p><a href="examples/README.md"><strong>Browse all 12 examples and full walkthroughs →</strong></a></p>

</div>

## Why Visualkan

- **Plan before spending credits.** One-shot image prompts produce cluttered layouts and garbled labels. Visualkan runs a brief interview and prints a Step 4 confirmation plan with layout, density, route, and exact `API calls` count before any prompt or image runs.
- **Stay in your chat workflow.** Share text, notes, or a Mermaid diagram right in your conversation and save finished visuals (plus optional Markdown briefs) directly to `visualkan-output/`.
- **Install only what you need.** All six styles ship as standalone skills with zero cross-skill dependencies and zero `pip install` packages—working in Auto Mode (built-in agent image tools) or API Mode (Python 3.10+ stdlib).

## How it works

<p align="center">
  <img src="./assets/readme/workflow-dark.gif#gh-dark-mode-only" width="100%" alt="Four-stage Visualkan workflow: 01 Share Input, 02 Quick Interview, 03 Confirm Plan gate, and 04 Render and Check across six output styles" />
  <img src="./assets/readme/workflow-light.gif#gh-light-mode-only" width="100%" alt="Four-stage Visualkan workflow: 01 Share Input, 02 Quick Interview, 03 Confirm Plan gate, and 04 Render and Check across six output styles" />
</p>

<p align="center">
  <sub>Static SVG sources: <a href="assets/readme/workflow-dark.svg">workflow-dark.svg</a> · <a href="assets/readme/workflow-light.svg">workflow-light.svg</a></sub>
</p>

1. **Share Input.** Type a topic, paste notes or a Mermaid diagram, or ask your agent to read a file into chat first. Mermaid `LR`/`RL` flows default to `1536x1024` landscape; tall `TD`/`TB` flows default to `1024x1536` portrait.
2. **Quick Interview.** Pick style options (`device`, `variant`, `theme`, `fidelity`, `layout`), language, format (`png`, `svg`, `gif`, or `animated-gif`), draw feel (`sketch`, `normal`, `polished`), density, and `single` or `multi-frame` mode—or reply `"use defaults"` to jump straight to Content Analysis.
3. **Confirm Plan (Step 4 Gate).** Inspect the 7-field Content Analysis, extracted sections, `Options`, `Language`, `Output`, output directory, route, and `API calls` count. Nothing renders until you approve.
4. **Render & Check.** Single or concurrent `batch-generate` frames save to `visualkan-output/`. On vision-capable agents, Visualkan checks saved images for garbled labels so you can fix a single detail or retry only failed frames.

<details>
<summary>See prompt examples &amp; a real Step 4 confirmation plan</summary>

**Basic topic prompt:**
```text
/visualkan-whiteboard Explain how DNS works
```

**Pre-fill style options in plain language:**
```text
/visualkan-whiteboard Make a rough sketch portrait whiteboard in 3 frames explaining OAuth2 login
```

**Convert a Mermaid diagram or project file** (ask your AI agent to read it into chat first):
```text
Read docs/checkout-flow.mmd, then /visualkan-diagram convert it into a polished diagram
```

**Step 4 confirmation plan printed before rendering:**
```text
Style: visualkan-diagram        Options: theme=light
Format: png                     Language: English
Size: 1024x1024                 Draw feel: polished
Density: moderate               Frames: 1
Output: image only
API calls: 0 (Auto Mode)        Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Checkout request flow from cart validation through payment confirmation.
Sections: 1. Cart Validation, 2. Inventory Hold, 3. Payment Gateway, 4. Order Confirmation, 5. Receipt Event
```

Saved output example: `<your-root-project-directory>/visualkan-output/diagram_20261212_011530.png`

</details>

## Quick start

### 1. Install skills

Install all six skills at once, one style at a time, or globally:

```bash
npx skills add dapih/visualkan
npx skills add dapih/visualkan -s visualkan-whiteboard
npx skills add dapih/visualkan -g
```

### 2. Run your first visual in chat

```text
/visualkan-whiteboard Explain how DNS works
```

Accept the interview defaults (or reply `use defaults`), approve the Step 4 confirmation plan, and open your output in `visualkan-output/whiteboard_20261212_011530.png`. See the [five-minute Quick Start guide](docs/quick-start.md) for a full walkthrough.

### 3. Choose Auto Mode or API Mode

| Mode | Supported AI agents | Requirements |
|---|---|---|
| **Auto Mode** | Antigravity, Gemini CLI, Codex CLI, ChatGPT Desktop | None — uses built-in agent image tools (no API key or Python needed) |
| **API Mode** | Claude Code, Cursor, OpenCode, and agents without built-in image tools | Python 3.10+ (stdlib only, no `pip install`) + `OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY` |

> [!NOTE]
> Even in Auto Mode, you can switch any run to API Mode if Python 3.10+ and an API key are set. See [Installation and configuration](docs/installation.md#supported-ai-agents) for all 10 supported tools.

## Pick the style you need

| Skill | Best for | Default size | Style-specific options | Example prompt |
|---|---|---|---|---|
| `visualkan-whiteboard` | Hand-drawn teaching boards, brainstorming, approachable walkthroughs | `1536x1024` (landscape) | `progressive-build` multi-frame | `/visualkan-whiteboard Explain how DNS works` |
| `visualkan-infographic` | Text-heavy content, numbered guides, timelines, comparisons | `1024x1536` (portrait) | `layout`: `numbered-steps`, `comparison`, `timeline`, `summary-cards` | `/visualkan-infographic Compare SQL and NoSQL` |
| `visualkan-presentation` | Keynote slides with one main graphic and 3–4 takeaways | `1536x1024` (landscape) | Default `simple` density; `theme`: `dark`, `light`, `auto`; `slide-deck` multi-frame | `/visualkan-presentation Summarize our Q3 launch` |
| `visualkan-diagram` | Technical architecture, flowcharts, sequence & ER diagrams, Mermaid | `1024x1024` (`1536x1024` for `LR`/`RL` flows) | `theme`: `light`, `dark`; `progressive-build` multi-frame | `/visualkan-diagram Draw the OAuth2 login flow` |
| `visualkan-mindmap` | Radial knowledge maps (`colorful` organic or `structured` XMind-style) | `1536x1024` (landscape) | `variant`: `colorful` (default), `structured`; `progressive-build` multi-frame | `/visualkan-mindmap Map Python testing tools` |
| `visualkan-mockup` | UI wireframes and hi-fi mockups in `mobile`, `tablet`, or `desktop` frames | `1024x1536` (`mobile`/`tablet`), `1536x1024` (`desktop`) | `device`: `mobile`, `tablet`, `desktop`; `fidelity`: `wireframe`, `hi-fi`; `theme`: `light`, `dark`; `user-flow` multi-frame | `/visualkan-mockup Desktop admin dashboard` |

All six skills default to your conversation language (or any language you specify in plain text) and support multi-frame output (`progressive-build`, `slide-deck`, or `user-flow`). See the [Parameters reference](docs/parameters.md) for all shared and per-skill flags.

## Install Visualkan

<details>
<summary>Claude Code</summary>

```text
/plugin marketplace add dapih/visualkan
/plugin install visualkan@visualkan
```

</details>

<details>
<summary>Antigravity</summary>

Type `/plugin` in chat to add `https://github.com/dapih/visualkan`, or install from your terminal:

```bash
agy plugin install https://github.com/dapih/visualkan
```

</details>

<details>
<summary>Codex CLI and ChatGPT Desktop</summary>

Invoke the built-in `$skill-installer` skill in chat, then restart Codex:

```text
$skill-installer Install skills from https://github.com/dapih/visualkan
```

</details>

<details>
<summary>Gemini CLI</summary>

Install all skills or a single `--path`, then run `/skills reload` inside your session:

```bash
gemini skills install https://github.com/dapih/visualkan.git
gemini skills install https://github.com/dapih/visualkan.git --path skills/visualkan-whiteboard
```

</details>

<details>
<summary>Cursor, OpenCode, and manual folder copy</summary>

Ask your agent to run `npx skills add dapih/visualkan`, or clone this repository and copy any `skills/visualkan-<style>/` folder into your agent's skills directory. See [Installation and configuration](docs/installation.md) for exact per-tool paths.

</details>

<details>
<summary>Verify installation &amp; set up API Mode keys (Windows, macOS, Linux)</summary>

Type `/visualkan-` in chat to verify skills appear. For API Mode, check detected keys and defaults with:

```bash
# Linux, macOS, WSL
python3 "<skill-dir>/scripts/visualkan_runtime.py" status

# Windows
python "<skill-dir>/scripts/visualkan_runtime.py" status
```

Get an API key from [OpenAI](https://platform.openai.com/api-keys) (`OPENAI_API_KEY`), [Google Gemini](https://aistudio.google.com/apikey) (`GEMINI_API_KEY`), or [OpenRouter](https://openrouter.ai/keys) (`OPENROUTER_API_KEY`), confirm Python 3.10+ (`python3 --version` / `python --version`), and export it:

```powershell
# Windows PowerShell (current session)
$env:OPENAI_API_KEY = "sk-..."
```

```bash
# macOS (~/.zshrc)
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc && source ~/.zshrc

# Linux (~/.bashrc)
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.bashrc && source ~/.bashrc
```

For permanent Windows user variables (`Edit environment variables for your account`), see [Installation and configuration](docs/installation.md#image-generation-setup).

</details>

## Supported models

### Standard image generation (`png`)

| Provider | API key variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `microsoft/mai-image-2.7`, `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `microsoft/mai-image-2.7` |

For standard `png` images on OpenRouter, Visualkan can fetch the live OpenRouter image catalog with provider, release date, and pricing details.

<details>
<summary>Static vector (<code>svg</code>) &amp; GIF (<code>gif</code>, <code>animated-gif</code>) models</summary>

#### Static vector (`svg` in `vector` mode)

| Provider | API key variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

For structured styles (`diagram`, `structured` mindmaps, and `mockup` wireframes), your AI agent can also write deterministic SVG directly and validate it with the runtime's `sanitize-svg` guard.

#### GIF and animated GIF (`gif` and `animated-gif` in `gif` mode)

| Provider | API key variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `google/gemini-nano-banana-3` |

> [!NOTE]
> Few image models generate native SVG or GIF files. As of December 12, 2026, OpenRouter offers limited native support for both formats, so Visualkan separates `vector` and `gif` modes and disables live model discovery for both. In OpenRouter, `vector` mode (`svg`) defaults to `recraft/recraft-v4.1-vector`, while `gif` mode (`gif` and `animated-gif`) defaults to `google/gemini-nano-banana-3` and excludes `recraft/recraft-v4.1-vector`. Native Auto Mode tools output raster PNG or WebP images rather than SVG or animated GIF.

</details>

<details>
<summary>Optional default provider &amp; model environment overrides</summary>

Set these read-only environment variables manually to override defaults outside Auto Mode. Visualkan never writes config files or edits shell profiles. Always pair `*_MODEL` with its matching `*_PROVIDER` variable when multiple API keys are set.

| Environment variable | Mode | Purpose | Valid values |
|---|---|---|---|
| `VISUALKAN_STANDARD_PROVIDER` | `standard` (`png`) | Preferred API provider | `openai`, `gemini`, or `openrouter` |
| `VISUALKAN_STANDARD_MODEL` | `standard` (`png`) | Default model for that provider | Curated `png` model or OpenRouter `provider/model` slug (for example, `black-forest-labs/flux-3-1-image`) |
| `VISUALKAN_VECTOR_GIF_PROVIDER` | `vector` (`svg`), `gif` (`gif`, `animated-gif`) | Preferred API provider | `openai`, `gemini`, or `openrouter` |
| `VISUALKAN_VECTOR_GIF_MODEL` | `vector` (`svg`), `gif` (`gif`, `animated-gif`) | Default model for that provider | Curated `vector` or `gif` model (for example, `google/gemini-nano-banana-3`) |

See [Step 4 of Installation and configuration](docs/installation.md#step-4-configure-default-provider-and-model-overrides-optional) for OS setup steps.

</details>

## Scope and boundaries

- **Chat-only content boundary.** Visualkan reads only text you paste or files you explicitly ask your AI agent to read into chat—keeping skills from scanning your workspace or `.env` files. See [the FAQ](docs/faq.md#can-visualkan-read-my-project-files-codebase-or-urls).
- **Predictable API billing.** In API Mode, each generated image is one provider call, and `multi-frame` runs execute 3–5 concurrent calls via `batch-generate` after validating all prompts. OpenAI supports `--quality draft` (`medium`) for cheaper iteration before `--quality high`. Interrupted batches keep completed frames and your brief so you retry only failed frames.
- **Strict vector and GIF validation.** Requested `svg`, `gif`, and `animated-gif` outputs are inspected byte-for-byte (`count_gif_frames` and `sanitize_svg`), stopping rather than saving mislabeled or static files.
- **No persistent config writes.** Visualkan reads environment variables you manage and never writes config files or modifies shell profiles.

## Documentation

| Guide | What it covers |
|---|---|
| [Quick start](docs/quick-start.md) | Five-minute walkthrough from installation to your first saved whiteboard image |
| [Installation and configuration](docs/installation.md) | All 10 supported agents, terminal install, Python guide, API keys, and overrides |
| [Examples gallery](examples/README.md) | Twelve full skill runs with prompts, mid-work briefs, and output images |
| [User guide](docs/user-guide.md) | All six styles, interview flow, Mermaid and file workflows, models, and outputs |
| [Parameters reference](docs/parameters.md) | Complete list of shared and per-skill parameters with plain-language examples |
| [Architecture](docs/architecture.md) | Build pipeline (`src/` to `skills/`), standalone skill layout, and runtime flow |
| [Security](docs/security.md) | Threat model, external HTTPS endpoints, SSRF and SVG guards, and remediations |
| [Troubleshooting](docs/troubleshooting.md) | Fixes for hidden skills, Windows Python issues, key errors, and format mismatches |
| [FAQ](docs/faq.md) | Answers on Python, API keys, vector/GIF models, pricing, and data privacy |
| [Changelog](CHANGELOG.md) | Release notes and version history |

## Contributing, credits, and license

Open an issue in [GitHub Issues](https://github.com/dapih/visualkan/issues) for bugs or questions, and review [docs/security.md](docs/security.md) for security boundaries. For pull requests, edit sources under `src/` (never generated files inside `skills/`), rebuild, and verify before committing:

```bash
python scripts/build_skills.py
python scripts/build_skills.py --check
python -m pytest
```

See [docs/architecture.md](docs/architecture.md) and [docs/releasing.md](docs/releasing.md) for repository conventions.

Visualkan began as a fork of Eric Blue's `visual-explainer` skill and was rebuilt into six standalone style skills. Licensed under [MIT](LICENSE).
