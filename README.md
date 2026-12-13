<div align="center">

# Visualkan

Turn ideas, concepts, topics, notes, Mermaid diagrams, report or code summaries into clear visual explanations inside your agent harnesses. 

[![CI](https://img.shields.io/github/actions/workflow/status/dapih/visualkan/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/dapih/visualkan/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/dapih/visualkan?style=for-the-badge)](https://github.com/dapih/visualkan/releases)
[![License](https://img.shields.io/github/license/dapih/visualkan?style=for-the-badge)](https://github.com/dapih/visualkan/blob/main/LICENSE)

[Quick Start](docs/quick-start.md) · [Install](docs/installation.md) · [Examples](examples/README.md) · [Styles](#pick-the-style-you-need) · [Models](#supported-models) · [User Guide](docs/user-guide.md) · [Parameters](docs/parameters.md)<br />
[Architecture](docs/architecture.md) · [Security](docs/security.md) · [Troubleshooting](docs/troubleshooting.md) · [FAQ](docs/faq.md)

</div>

<div align="center">

<table>
  <tr>
    <td align="center" width="33%">
      <a href="examples/whiteboard/01-how-dns-works/README.md">
        <img src="examples/whiteboard/01-how-dns-works/output.jpg" width="260" alt="Whiteboard example: How DNS works" />
      </a><br />
      <a href="examples/whiteboard/01-how-dns-works/README.md"><strong>Whiteboard</strong></a>
    </td>
    <td align="center" width="33%">
      <a href="examples/presentation/01-remote-work-playbook/README.md">
        <img src="examples/presentation/01-remote-work-playbook/output.jpg" width="260" alt="Presentation example: Async-first remote work" />
      </a><br />
      <a href="examples/presentation/01-remote-work-playbook/README.md"><strong>Presentation</strong></a>
    </td>
    <td align="center" width="33%">
      <a href="examples/mindmap/01-learning-piano-colorful/README.md">
        <img src="examples/mindmap/01-learning-piano-colorful/output.jpg" width="260" alt="Mindmap example: Learning the piano" />
      </a><br />
      <a href="examples/mindmap/01-learning-piano-colorful/README.md"><strong>Mindmap</strong></a>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="examples/diagram/01-oauth2-login-flow/README.md">
        <img src="examples/diagram/01-oauth2-login-flow/output.jpg" height="220" alt="Diagram example: OAuth 2.0 login flow" />
      </a><br />
      <a href="examples/diagram/01-oauth2-login-flow/README.md"><strong>Diagram</strong></a>
    </td>
    <td align="center" width="33%">
      <a href="examples/infographic/01-sql-vs-nosql/README.md">
        <img src="examples/infographic/01-sql-vs-nosql/output.jpg" height="220" alt="Infographic example: SQL vs. NoSQL databases" />
      </a><br />
      <a href="examples/infographic/01-sql-vs-nosql/README.md"><strong>Infographic</strong></a>
    </td>
    <td align="center" width="33%">
      <a href="examples/mockup/01-mobile-habit-tracker/README.md">
        <img src="examples/mockup/01-mobile-habit-tracker/output.jpg" height="220" alt="Mockup example: Mobile habit tracker" />
      </a><br />
      <a href="examples/mockup/01-mobile-habit-tracker/README.md"><strong>Mockup</strong></a>
    </td>
  </tr>
</table>

<p><a href="examples/README.md">Browse all 12 examples and full walkthroughs</a></p>

</div>

## Why Visualkan

Dedicated web tools lock you into fixed templates and manual copy-pasting. Visualkan runs directly inside your agent harness as six independent skills. You pick the style you want, answer a short guided interview in plain language, review the plan before anything runs, and save finished visuals straight into your project folder.

Each skill works completely on its own with zero cross-skill dependencies. Install all six together or install only the style you need.

Visualkan runs natively on Codex CLI, ChatGPT Desktop, Antigravity, and Gemini CLI without any API key or additional setup. It also works with Claude Code, Claude Desktop, Cursor, OpenCode, Pi, Hermes, and many other agent harnesses (requires Python 3.10+ and an OpenAI/Gemini/OpenRouter API key for image generation).

## Quick start

### 1. Install Visualkan skills

Install all six skills at once:  
```bash
npx skills add dapih/visualkan
```

Or install one skill at a time:
```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
```
*See all available skills [here](#pick-the-style-you-need)*.

*Using Claude Code, Antigravity, Codex, or Gemini CLI? Or looking for other installation methods? See [Install Visualkan](#install-visualkan).*

### 2. Set an API key only if needed

Antigravity, Gemini CLI, and Codex / ChatGPT Desktop work out of the box in **Auto Mode** with no API key or Python setup. In Claude Code, Cursor, or OpenCode (**API Mode**), export `OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY` (requires Python 3.10+). See [Setting up API keys](#option-2-api-mode-openai-gemini-or-openrouter).

### 3. Run your first visual in chat

```text
/visualkan-whiteboard Explain how DNS works
```
Accept the interview defaults (or reply `use defaults`), approve the Step 4 confirmation plan, and inspect the saved file:
```text
visualkan-output/whiteboard_20261212_011530.png
```

See the [Quick start guide](docs/quick-start.md) for the full five-minute walkthrough.

## Pick the style you need

| Skill | Best for | Default size | Style-specific options & defaults | Example prompt |
|---|---|---|---|---|
| `visualkan-whiteboard` | Hand-drawn teaching boards, brainstorming, approachable walkthroughs | `1536x1024` (Landscape) | `progressive-build` multi-frame | `/visualkan-whiteboard Explain how DNS works` |
| `visualkan-infographic` | Text-heavy content, numbered guides, timelines, comparisons | `1024x1536` (Portrait) | `layout`: `numbered-steps`, `comparison`, `timeline`, `summary-cards` | `/visualkan-infographic Compare SQL and NoSQL` |
| `visualkan-presentation` | Keynote slides with one main graphic and 3 to 4 takeaways | `1536x1024` (Landscape) | Default `simple` density; `theme`: `dark`, `light`, `auto`; `slide-deck` multi-frame | `/visualkan-presentation Summarize our Q3 launch` |
| `visualkan-diagram` | Technical architecture, flowcharts, sequence/ER, Mermaid conversions | `1024x1024` (Square; `LR`/`RL` -> `1536x1024`) | `theme`: `light`, `dark`; `progressive-build` multi-frame | `/visualkan-diagram Draw the OAuth2 login flow` |
| `visualkan-mindmap` | Radial knowledge maps (`colorful` organic or `structured` XMind-style) | `1536x1024` (Landscape) | `variant`: `colorful` (default), `structured`; `progressive-build` multi-frame | `/visualkan-mindmap Map Python testing tools` |
| `visualkan-mockup` | UI wireframes and hi-fi mockups in `mobile`, `tablet`, or `desktop` frames | `1024x1536` (`mobile`/`tablet`) / `1536x1024` (`desktop`) | `device`: `mobile`/`tablet`/`desktop`; `fidelity`: `wireframe`/`hi-fi`; `theme`: `light`/`dark`; `user-flow` multi-frame | `/visualkan-mockup Desktop admin dashboard` |

All six skills also let you set the output text language in plain language (defaulting to your conversation language) and support style-aware `multi-frame` modes (`progressive-build`, `slide-deck`, or `user-flow`). See the [Parameters reference](docs/parameters.md) for the complete list of shared and style-specific options with prompt examples.

## How a run works

1. **Share what you want to visualize.** Type a topic, paste notes or a Mermaid diagram, or ask your agent harness to read a file into chat before calling a skill. Mermaid `LR`/`RL` flows auto-select landscape (`1536x1024`) and tall `TD`/`TB` flows auto-select portrait (`1024x1536`).
2. **Choose deterministic settings (Part 1).** Pick style-specific options (`device`, `variant`, `theme`, `fidelity`, `layout`), output language, output format (`png`, `svg`, `gif`, or `animated-gif`), orientation, draw feel (`sketch`, `normal`, or `polished`), density, `single` or `multi-frame` output, and whether to also save an opt-in companion Markdown brief (`<prefix>_<timestamp>.md`). Reply `"use defaults"` to jump straight to Content Analysis when your input already meets the section floor.
3. **Refine the idea together (Part 2).** Answer 1 to 3 targeted clarifying questions, each paired with a recommended option. When your topic is too dense for one legible image, the skill recommends a 3 to 5 frame `progressive-build`, `slide-deck`, or `user-flow` series.
4. **Confirm the plan before prompt construction (Step 4).** Review the 7-field Content Analysis, extracted sections, `Options` (`variant`, `device`, `theme`, `fidelity`, `layout`), `Language`, `Output` (`image only` or `image + markdown brief`), output directory, route, and `API calls` count before any 300+ word prompt is written or credits are spent.
5. **Generate and visually inspect (Steps 5 to 7b).** After approval, the skill builds the prompt, validates headers and brackets, runs single or concurrent `multi-frame` generation (`batch-generate` in API Mode, or parallel native tool calls in Auto Mode when supported), saves the image(s) (plus the opt-in `.md` brief if requested) to `visualkan-output/` (or your approved folder when no workspace is open), and on vision-capable agent harnesses checks the saved image for garbled labels (optionally via a read-only vision subagent so image tokens stay out of the main chat) so you can fix a single detail or frame without starting over. On partial `batch-generate` or quota failures, completed frames remain saved on disk and Visualkan keeps your brief intact so you can confirm a retry or manual route switch for only the failed frame(s).

## Usage examples

**Basic topic prompt:**
```text
/visualkan-whiteboard Explain how DNS works
```

**Pre-fill style options in plain language:**
```text
/visualkan-whiteboard Make a rough sketch portrait whiteboard in 3 frames explaining OAuth2 login
```

**Visualize a Mermaid diagram or project file** *(ask your agent harness to read the file into chat first)*:
```text
Read docs/checkout-flow.mmd, then /visualkan-diagram convert it into a polished diagram
```

Before any image is generated, Visualkan prints a confirmation plan and waits for your approval:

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

## Install Visualkan

See [supported agent harnesses](docs/installation.md#supported-agent-harnesses) for all 10 supported tools and their project/global skills directories.

### Option A: Install from inside your agent harness

Pick your agent harness below and run its steps directly.

<details>
<summary>Claude Code</summary>

1. Open a Claude Code session.
2. Run both commands in chat:
   ```text
   /plugin marketplace add dapih/visualkan
   /plugin install visualkan@visualkan
   ```

</details>

<details>
<summary>Antigravity</summary>

1. Open an Antigravity chat session.
2. Type `/plugin` to open the plugin manager and add `https://github.com/dapih/visualkan`.
3. Alternatively, install from your terminal:
   ```bash
   agy plugin install https://github.com/dapih/visualkan
   ```

</details>

<details>
<summary>Codex CLI and ChatGPT Desktop</summary>

1. Open Codex CLI or ChatGPT Desktop.
2. Invoke the built-in `$skill-installer` skill in chat with this message:
   ```text
   $skill-installer Install skills from https://github.com/dapih/visualkan
   ```
3. Restart Codex after installation finishes so the new skills appear.

</details>

<details>
<summary>Gemini CLI</summary>

1. Run Gemini CLI's skill installer in your terminal:
   ```bash
   gemini skills install https://github.com/dapih/visualkan.git
   ```
   To install only one style skill, add `--path`:
   ```bash
   gemini skills install https://github.com/dapih/visualkan.git --path skills/visualkan-whiteboard
   ```
2. Inside your active Gemini CLI session, run `/skills reload` to load the new skills.

</details>

<details>
<summary>Cursor, OpenCode, and other agent harnesses</summary>

1. Open chat inside your agent harness.
2. Ask it to run the installer for all six skills (or add `-s visualkan-whiteboard` for one skill):
   ```text
   Install the Visualkan skills from dapih/visualkan by running: npx skills add dapih/visualkan
   ```

</details>

### Option B: Install from your terminal

If you have Node.js installed, run `npx skills add` in your project folder:

```bash
npx skills add dapih/visualkan
```

Install one standalone skill or install globally across all projects:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
npx skills add dapih/visualkan -g
```

### Option C: Manual folder copy

Clone or download this repository and copy any `skills/visualkan-<style>/` folder into your agent harness's skills directory. See [Installation and configuration](docs/installation.md) for every agent harness's folder paths.

**Verify your installation:** Type `/visualkan-` in your chat with your agent harness to confirm the skill appears. In API Mode, you can also check available keys and default models from terminal with these commands:

<details>
<summary>Linux/MacOS/WSL:</summary>

```bash
python3 "<skill-dir>/scripts/visualkan_runtime.py" status
```
Replace `<skill-dir>` with the absolute path to the installed skill directory (e.g., `~/.agents/skills/visualkan-whiteboard` or `my-project/.agents/skills/visualkan-mindmap`).

</details>

<details>
<summary>Windows (using Command Prompt):</summary>

```bash
python "<skill-dir>/scripts/visualkan_runtime.py" status
```
Replace `<skill-dir>` with the absolute path to the installed skill directory (e.g., `C:\Users\<username>\.agents\skills\visualkan-whiteboard` or `C:\Users\<username>\my-project\.agents\skills\visualkan-mindmap`).

</details>

## Set up image generation

Visualkan works in two modes depending on your agent harness.

### Option 1: Auto Mode (no API key or Python needed)

If you use **Antigravity**, **Gemini CLI**, or **Codex / ChatGPT Desktop**, image generation is built into your agent harness. No API key, model list, or Python setup is required. You can still switch to API Mode per run (in your prompt, Part 1 interview, or Step 4 confirmation gate) if you set Python 3.10+ and the provider API key.

### Option 2: API Mode (OpenAI, Gemini, or OpenRouter)

If you use **Claude Code**, **OpenCode**, **Cursor**, or another agent harness without a built-in image tool, Visualkan runs a Python 3.10+ script bundled inside each skill at `skills/visualkan-<style>/scripts/visualkan_runtime.py` (built from `src/shared/runtime.py`) that uses only Python's standard library (zero `pip install` packages required).

> [!NOTE]
> Python is **not** needed to install Visualkan skills and **not** needed in Auto Mode. Agent harnesses do not install Python automatically when you install the harness. Most macOS and Linux systems already include Python 3, while Windows users running API Mode can install it from [python.org/downloads](https://www.python.org/downloads/).

1. **Confirm Python 3.10 or later** (API Mode only) by running `python3 --version` (`python --version` on Windows) in your terminal.
2. **Create one API key** from your chosen provider:
   - OpenAI (`OPENAI_API_KEY`): [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
   - Google Gemini (`GEMINI_API_KEY`): [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
   - OpenRouter (`OPENROUTER_API_KEY`): [openrouter.ai/keys](https://openrouter.ai/keys)
3. **Store your API key as an environment variable** before starting your agent harness:

   **Windows PowerShell (current window only):**
   ```powershell
   $env:OPENAI_API_KEY = "sk-..."
   ```

   <details>
   <summary>Windows (permanent across restarts)</summary>

   1. Press the **Windows** key and type `env`.
   2. Open **Edit environment variables for your account**.
   3. Under **User variables**, click **New**.
   4. Enter `OPENAI_API_KEY` (or `GEMINI_API_KEY` or `OPENROUTER_API_KEY`) as **Variable name**.
   5. Paste your key as **Variable value** and click **OK** on every dialog.
   6. Close and reopen your terminal and agent harness.

   </details>

   **macOS (`~/.zshrc`):**
   ```bash
   echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc
   source ~/.zshrc
   ```

   **Linux (`~/.bashrc`):**
   ```bash
   echo 'export OPENAI_API_KEY="sk-..."' >> ~/.bashrc
   source ~/.bashrc
   ```

See [Installation and configuration](docs/installation.md#image-generation-setup) for complete provider and OS setup details.

## Supported models

### Standard image generation (`png`)

| Provider | API key variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `microsoft/mai-image-2.7`, `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `microsoft/mai-image-2.7` |

When using OpenRouter for standard `png` images, Visualkan can fetch the live OpenRouter image catalog showing provider, release date, and pricing.

### Static Vector (`svg` — `vector` mode)

| Provider | API key variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

For structured styles (`diagram`, `structured` mindmaps, and `mockup` wireframes), your agent harness can also author deterministic SVG directly and pass it through the runtime's `sanitize-svg` guard.

### GIF and Animated GIF (`gif`, `animated-gif` — `gif` mode)

| Provider | API key variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `google/gemini-nano-banana-3` |

> [!NOTE]
> Image models that natively generate SVG vector graphics or GIF files are still rare. As of December 12, 2026, OpenRouter's native vector and GIF options are narrow, so Visualkan splits `vector` (`svg`, defaulting to `recraft/recraft-v4.1-vector`) from `gif` (`gif` and `animated-gif`, defaulting to `google/gemini-nano-banana-3`, with `recraft/recraft-v4.1-vector` excluded from `gif`) and disables live model discovery for both modes. Native Auto Mode tools generally output raster PNG or WebP images rather than SVG or animated GIF.

### Optional: Default provider and model overrides

Set these read-only environment variables manually if you want a custom default outside Auto Mode. Visualkan never writes config files or edits shell profiles. Always pair `*_MODEL` with its matching `*_PROVIDER` variable whenever multiple API keys are set so a model slug is not sent to the wrong provider.

| Environment variable | Mode | Purpose | Valid values |
|---|---|---|---|
| `VISUALKAN_STANDARD_PROVIDER` | `standard` (`png`) | Preferred API provider | `openai`, `gemini`, or `openrouter` |
| `VISUALKAN_STANDARD_MODEL` | `standard` (`png`) | Default model for that provider | Curated `png` model or OpenRouter `provider/model` slug (for example, `black-forest-labs/flux-3-1-image`) |
| `VISUALKAN_VECTOR_GIF_PROVIDER` | `vector` (`svg`), `gif` (`gif`, `animated-gif`) | Preferred API provider | `openai`, `gemini`, or `openrouter` |
| `VISUALKAN_VECTOR_GIF_MODEL` | `vector` (`svg`), `gif` (`gif`, `animated-gif`) | Default model for that provider | Curated `vector` or `gif` model (for example, `google/gemini-nano-banana-3`) |

See [Step 4 of Installation and configuration](docs/installation.md#step-4-configure-default-provider-and-model-overrides-optional) for step-by-step Windows, macOS, and Linux setup.

## Scope and limitations

- **Share files, code, or URLs in chat first:** Visualkan can visualize documents, Mermaid files, codebases, and web summaries, but only from content already shared in your conversation (for example, ask your agent harness to read a file or attach it first, then run a skill). This security boundary prevents a skill from silently scanning your workspace or reading secrets like `.env`. If you pass only a file path, the skill pauses and asks you to share it first. See [the FAQ](docs/faq.md#can-visualkan-read-my-project-files-codebase-or-urls) for examples.
- **Per-image API Mode billing:** API Mode charges per image call on your provider account (`multi-frame` runs make 3 to 5 separate calls concurrently via `batch-generate` after validating every prompt up front), always shown in the Step 4 Confirmation Gate before any prompt is constructed or API call runs. OpenAI supports `--quality draft` (`medium`) for cheaper iteration before `--quality high`. On partial batch failures, already-saved frames remain on disk so only failed frames need retrying, and Visualkan never silently auto-switches providers or billing accounts on quota or credit errors, instead keeping your approved brief intact for a manual route switch.
- **Strict vector and GIF format checks:** When you request `svg`, `gif`, or `animated-gif`, the runtime inspects returned bytes (including GIF image descriptor frame counts for `animated-gif`), sanitizes SVG XML via `sanitize_svg`, and stops instead of silently saving a mislabeled or static file. Live OpenRouter model discovery is disabled for `vector` and `gif` runs.
- **No persistent config writes:** Visualkan never writes home-directory config files or edits shell profiles; user defaults are read only from environment variables you manage yourself.

## Documentation

| Guide | What it covers |
|---|---|
| [Quick start](docs/quick-start.md) | Five-minute walkthrough from install to your first saved whiteboard image |
| [Installation and configuration](docs/installation.md) | Agent harness commands, terminal install, Python guide, API keys, and override variables |
| [Examples gallery](examples/README.md) | Twelve full skill runs with prompts, mid-work briefs, and output images |
| [User guide](docs/user-guide.md) | All six styles, interview flow, Mermaid and file workflows, models, and output files |
| [Parameters reference](docs/parameters.md) | Complete list of shared and per-skill parameters with plain-language and shorthand examples |
| [Architecture](docs/architecture.md) | Build pipeline (`src/` to `skills/`), standalone skill layout, and runtime flow |
| [Security](docs/security.md) | Threat model, external HTTPS endpoints, SSRF/SVG guards, and audit remediations |
| [Troubleshooting](docs/troubleshooting.md) | Fixes for hidden skills, Windows Python issues, key errors, and format mismatches |
| [FAQ](docs/faq.md) | Answers about Python, API keys, vector/GIF models, pricing, and data privacy |
| [Changelog](CHANGELOG.md) | Release notes and version history |

## Contributing and support

- **Questions and bugs:** Open an issue in [GitHub Issues](https://github.com/dapih/visualkan/issues) or check [Troubleshooting](docs/troubleshooting.md) and [FAQ](docs/faq.md).
- **Security and data boundaries:** Review [docs/security.md](docs/security.md) for endpoints, SVG sanitization, and credential handling.
- **Pull requests:** Edit source templates and runtime code under `src/` (never hand-edit generated files inside `skills/`), then rebuild and run the test suite:

```bash
python scripts/build_skills.py
python scripts/build_skills.py --check
python -m pytest
```

See [docs/architecture.md](docs/architecture.md) and [docs/releasing.md](docs/releasing.md) for repository and release conventions.

## Credits and license

Visualkan began as a fork of Eric Blue's `visual-explainer` skill and has since been rebuilt into standalone style skills. Licensed under MIT; see [LICENSE](LICENSE).
