<div align="center">

# Visualkan

Turn your ideas, concepts, topics, notes, and report or code summaries into clear visual explanations using AI agent skills.

[![CI](https://img.shields.io/github/actions/workflow/status/dapih/visualkan/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/dapih/visualkan/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/dapih/visualkan?style=for-the-badge)](https://github.com/dapih/visualkan/releases)
[![License](https://img.shields.io/github/license/dapih/visualkan?style=for-the-badge)](https://github.com/dapih/visualkan/blob/main/LICENSE)

[Quick Start](docs/quick-start.md) · [Install](docs/installation.md) · [Examples](examples/README.md) · [Styles](#pick-the-style-you-need) · [Models](#supported-models) · [User Guide](docs/user-guide.md) · [Parameters](docs/parameters.md)<br />
[Architecture](docs/architecture.md) · [Security](docs/security.md) · [Troubleshooting](docs/troubleshooting.md) · [FAQ](docs/faq.md) · [Contributing](CONTRIBUTING.md)<br />
**English** · [Bahasa Indonesia](README.id.md)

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

<p><a href="examples/README.md">Browse all 14 examples and full walkthroughs</a></p>

</div>

## Why Visualkan

- **Stay in your workflow.** You do not need to open a separate web tool, fit your content into fixed templates, or copy notes between apps. Visualkan reads what you share in chat and saves finished files directly to your project folder.
- **Review the plan before generation.** One-shot image prompts often produce cluttered layouts and unreadable labels. Visualkan runs a short interview and shows a confirmation plan with layout, density, and API call count before any image renders.
- **Install only what you need.** Visualkan ships as six independent skills with no cross-skill dependencies. You can install one style or all six, and generate images with built-in AI agent tools or your own API key without a separate subscription.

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

See [Pick the style you need](#pick-the-style-you-need) for all six skills.

For AI agent specific or manual installation, see [Install Visualkan](#install-visualkan).

### 2. Set an API key only if needed

Antigravity, Codex CLI, and ChatGPT Desktop run in Auto Mode with no API key or Python setup. Claude Code, Cursor, and OpenCode run in API Mode, which requires Python 3.10 or later and an `OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY` environment variable. See [Option 2: API Mode](#option-2-api-mode-openai-gemini-or-openrouter) for setup steps.

### 3. Run your first visual in chat

```text
/visualkan-whiteboard Explain how DNS works
```

Accept the interview defaults or reply `use defaults`, approve the confirmation plan, and inspect the generated file:

```text
visualkan-output/whiteboard_20261212_011530.png
```

See the [Quick start guide](docs/quick-start.md) for the full five-minute walkthrough.

### 4. Auto Mode vs. API Mode

| Mode | Supported AI agents | Requirements |
| --- | --- | --- |
| Auto Mode | Antigravity (all CLI, Desktop, and IDE apps), Codex CLI, ChatGPT Desktop app | Ready to use. No extra setup, API key, or Python required |
| API Mode | Claude Code, Cursor, OpenCode, and AI agents without built-in AI image models | Python 3.10 or newer, plus `OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY` |

> [!NOTE]
> When in Auto Mode, you can switch any run to API Mode if you have Python 3.10+ installed and set an API key. See [Installation and configuration](docs/installation.md#supported-ai-agents) for all supported AI agents and detailed instructions.
> You may need to use API mode in Antigravity, Codex CLI, or ChatGPT Desktop app if you don't have a Google AI or OpenAI paid subscription, since neither of them offers free access to their image generation models.

See [Set up model generation](#set-up-image-generation) for more details, and [Use API mode and specific image models](docs/user-guide.md#use-api-mode-and-specific-image-models) for use cases.

## Pick the style you need

| Skill | Best for | Default size | Style-specific options and defaults | Example prompt |
| --- | --- | --- | --- | --- |
| `visualkan-whiteboard` | Hand-drawn teaching boards, brainstorming, approachable walkthroughs | `1536x1024` (landscape) | `theme`: `light`, `dark`; `progressive-build` multi-frame | `/visualkan-whiteboard Explain how DNS works` |
| `visualkan-infographic` | Text-heavy content, numbered guides, timelines, comparisons | `1024x1536` (portrait; `1536x1024` for `timeline`/`comparison`/`comparison-matrix`) | `layout` (10 curated archetypes), `visual_style` (8 lazy sheets + `custom`), `theme`: `light`, `dark` | `/visualkan-infographic Compare SQL and NoSQL` |
| `visualkan-presentation` | Keynote slides with one main graphic and 3 to 4 takeaways | `1536x1024` (landscape) | Default `simple` density; `theme`: `dark`, `light`, `auto`; `slide-deck` multi-frame | `/visualkan-presentation Summarize our Q3 launch` |
| `visualkan-diagram` | Technical architecture, flowcharts, sequence and ER diagrams, Mermaid conversions | `1024x1024` (square; `1536x1024` for `LR` or `RL` flows) | `theme`: `light`, `dark`; `progressive-build` multi-frame | `/visualkan-diagram Draw the OAuth2 login flow` |
| `visualkan-mindmap` | Radial knowledge maps (`colorful` organic or `structured` XMind-style) | `1536x1024` (landscape) | `variant`: `colorful` (default), `structured`; `theme`: `light`, `dark`; `progressive-build` multi-frame | `/visualkan-mindmap Map Python testing tools` |
| `visualkan-mockup` | UI wireframes and hi-fi mockups in `mobile`, `tablet`, `tablet-landscape`, or `desktop` frames | `1024x1536` (`mobile`, `tablet`), `1536x1024` (`tablet-landscape`, `desktop`) | `device`, `platform`: `auto`/`ios`/`android`/`web`/`desktop`, `fidelity`: `wireframe`/`hi-fi`, `theme`: `light`/`dark`; `user-flow` multi-frame | `/visualkan-mockup Desktop admin dashboard` |

All six skills let you set the output language in plain text, defaulting to your conversation language. Each skill also supports its matching `multi-frame` mode: `progressive-build`, `slide-deck`, or `user-flow`. See the [Parameters reference](docs/parameters.md) for all shared and style-specific options.

<p align="center">
  <img src="assets/readme/pick-the-styles-you-need.jpg" width="100%" alt="Mindmap of all six Visualkan skills showing best use cases, default sizes, style-specific options, and example prompts" />
</p>

## How a run works

1. **Share what you want to visualize.** Type a topic, paste notes, code, data, or a Mermaid diagram, or ask your AI agent to read a file into chat before calling a skill. Mermaid `LR` and `RL` flows select `1536x1024` landscape by default, and tall `TD` and `TB` flows select `1024x1536` portrait.
2. **Step-by-step wizard (Part 1): Confirm unset settings.** Visualkan asks only unanswered questions in 1 to 2 calm turns (up to 3 tabbed questions per turn, or one focused question at a time in plain text) with defaults marked first. Reply `"use defaults"` at any point to skip ahead to Content Analysis when your input already has enough structure.
3. **Quick refinement (Part 2): Narrow the focus.** When needed, answer 1 to 3 targeted questions with recommended defaults so the whole interview wraps up in 1 to 3 turns. If your topic is too dense for one legible image, the skill suggests a 3 to 5 frame `progressive-build`, `slide-deck`, or `user-flow` series.
4. **Confirm the plan.** Review the Content Analysis, extracted sections, `Options`, `Language`, `Output`, output directory, route, and `API calls` count. No prompt is written and no image is generated until you approve.
5. **Generate and inspect.** After approval, the skill writes the prompt and generates the output. Finished images and optional `.md` briefs (with YAML frontmatter metadata alongside the run details) save to `visualkan-output/`, or to your preferred directory when no workspace is open. On vision-capable AI agents, Visualkan checks the saved image for garbled labels so you can fix a single detail or frame without starting over; localized post-generation fixes adjust only the requested detail without redrawing untouched parts of the image. If a batch or quota error interrupts a multi-frame run, completed frames stay on disk and Visualkan keeps your brief so you can retry or switch routes for only the failed frames.

<p align="center">
  <img src="assets/readme/how-it-works.jpg" width="100%" alt="Whiteboard overview of how Visualkan turns ideas into visuals from adding a skill and choosing Auto or API Mode through style Q&A, plan confirmation, saving files, and quality checks" />
</p>

## Usage examples

**Basic topic prompt:**

```text
/visualkan-whiteboard Explain how DNS works
```

**Pre-fill style options in plain language:**

```text
/visualkan-whiteboard Make a rough sketch portrait whiteboard in 3 frames explaining OAuth2 login
```

**Visualize a Mermaid diagram or project file.** Ask your AI agent to read the file into chat first:

```text
Read docs/checkout-flow.mmd, then /visualkan-diagram convert it into a polished diagram
```

Before generating any image, Visualkan prints a confirmation plan and waits for your approval:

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

See [supported AI agents](docs/installation.md#supported-ai-agents) for all supported tools and their specific installation instructions.

<p align="center">
  <img src="assets/readme/installation.jpg" width="100%" alt="Visual roadmap for installing Visualkan skills across in-chat plugins, chat skill installers, terminal npx CLI, and manual folder copy, followed by verification" />
</p>

### Option A: Install from inside your AI agent

Pick your AI agent below and run its steps.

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
<summary>Gemini CLI</summary>

As of June 18, 2026, Google ended individual and consumer access (free, Google AI Pro, and Google AI Ultra) for Gemini CLI in favor of Antigravity CLI (`agy`). Enterprise/Standard licenses and paid API-key or Vertex AI users retain access. See [docs/installation.md](docs/installation.md#gemini-cli) for Gemini CLI setup, or use the Antigravity instructions above.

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
<summary>Cursor, OpenCode, and other AI agents</summary>

1. Open chat inside your AI agent.
2. Ask it to run the installer for all six skills, or add `-s visualkan-whiteboard` for one skill:

   ```text
   Install the Visualkan skills from dapih/visualkan by running: npx skills add dapih/visualkan
   ```

</details>

### Option B: Install from your terminal (PowerShell, Windows Terminal, Command Prompt, Linux terminal, etc.)

If you have Node.js installed, open a terminal and run `npx skills add` from your workspace or project root directory:

```bash
cd <path-to-your-project-root-directory>
npx skills add dapih/visualkan
```

Install one standalone skill:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
```

Install all skills globally on your system:

```bash
npx skills add dapih/visualkan -g
```

If you prefer to install skills globally, you can run `npx` command from any directory.

### Option C: Manual folder copy

Clone or download this repository and copy any `skills/visualkan-<style>/` folder into your AI agent's skills directory. For tools that read the shared `.agents/skills/` convention (such as Antigravity, Gemini CLI, OpenCode, and Hermes Agent, plus project-scoped paths), you can copy into `<your-project-root>/.agents/skills/` or use each agent's own global skills folder listed in [Installation and configuration](docs/installation.md#supported-ai-agents) (for example `~/.claude/skills/`, `~/.codex/skills/`, `~/.cursor/skills/`, `~/.gemini/config/skills/`, or `~/.pi/agent/skills/`).

### Verify your installation

Type `/visualkan-` in chat to confirm the skills are recognized and appear. In certain cases, you may need to restart your AI agent after installation. In API Mode, you can also check available API keys, providers, and default models from your terminal.

<details>
<summary>Linux, macOS, and WSL</summary>

```bash
python3 "<skill-dir>/scripts/visualkan_runtime.py" status
```

Replace `<skill-dir>` with the absolute path to installed skill directory, such as `~/.agents/skills/visualkan-whiteboard` or `my-project/.agents/skills/visualkan-infographic`.

</details>

<details>
<summary>Windows</summary>

```powershell
python "<skill-dir>\scripts\visualkan_runtime.py" status
```

Replace `<skill-dir>` with the absolute path to installed skill directory, such as `C:\Users\your-user-profile\.agents\skills\visualkan-whiteboard` or `C:\Works\my-project\.agents\skills\visualkan-infographic`.

**Note:** *Windows uses backslash ("\") as the default directory separator, but if you are using Windows 11, you can type both backslash and forward slash ("/") in Windows PowerShell, Command Prompt, and Windows Terminal.*

</details>

## Set up image generation

Visualkan works in two modes depending on your AI agent.

<p align="center">
  <img src="assets/readme/set-up-image-generation.jpg" width="100%" alt="Decision flowchart comparing Option 1 Auto Mode with built-in agent image generation and Option 2 API Mode setup with Python 3.10+, provider API key, environment variables, and optional overrides" />
</p>

### Option 1: Auto Mode (no API key or Python needed)

Antigravity CLI, Antigravity Desktop, Antigravity IDE, Codex CLI, and ChatGPT Desktop include built-in image generation using Google's Nano Banana or OpenAI's GPT-Image models. You don't need an API key, model list, Python installation, or any extra setup. You can still switch to API Mode for any run in your prompt if you install Python 3.10 or newer and set a provider API key.
Please note that you may need API mode in Antigravity, Codex CLI, or ChatGPT Desktop app if you don't have a paid subscription, considering you will only get very limited image generation on a Google AI or ChatGPT free plan.

### Option 2: API Mode (OpenAI, Gemini, or OpenRouter)

Claude Code, OpenCode, Cursor, and other AI agents that don't have a built-in image tool use API Mode. Each skill bundles `scripts/visualkan_runtime.py`, built from `src/shared/runtime.py`, which runs on Python 3.10 or later using only the Python standard library without requiring external package installations.

> [!NOTE]
> Python is not needed to install Visualkan skills or to run Auto Mode. AI agents do not install Python automatically, but most macOS and Linux distributions already include Python 3.xx. Windows users who want to use API mode can install it from [python.org/downloads](https://www.python.org/downloads/).

1. **Confirm Python 3.10 or newer.** For API Mode only, run `python3 --version` on macOS or Linux, or `python --version` on Windows.
2. **Create one API key.** Get a key from your chosen provider:
   - OpenAI (`OPENAI_API_KEY`): [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
   - Google Gemini (`GEMINI_API_KEY`): [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
   - OpenRouter (`OPENROUTER_API_KEY`): [openrouter.ai/keys](https://openrouter.ai/keys)
3. **Store your API key as an environment variable.** Set it before starting your AI agent:

   <details>
   <summary>Windows</summary>

   **Method 1 (temporary/current window only):**

   You must run this command in Windows PowerShell for each open window or every time you start new session in AI agents:

   ```powershell
   $env:OPENAI_API_KEY = "sk-..."
   ```

   **Method 2 (permanent across restarts):**

    1. Press the **Windows** key or click on the search box on the taskbar and type `env`.
    2. Open **Edit environment variables for your account**.
    3. Under **User variables**, click **New**.
    4. Enter `OPENAI_API_KEY` (billed via your OpenAI API platform account), `GEMINI_API_KEY` (Google AI Studio API billing or free tier where available), or `OPENROUTER_API_KEY` (OpenRouter pay-as-you-go API account) as **Variable name**. Note that API billing is separate from consumer ChatGPT or Google AI subscriptions.
    5. Paste your key as **Variable value** and click **OK** on every dialog.
    6. Close and reopen your terminal and AI agent.

   </details>

   <details>
   <summary>macOS (`~/.zshrc`):</summary>

   ```bash
   echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc
   source ~/.zshrc
   ```

   </details>

   <details>
   <summary>Linux (`~/.bashrc`):</summary>

   ```bash
   echo 'export OPENAI_API_KEY="sk-..."' >> ~/.bashrc
   source ~/.bashrc
   ```

   </details>

See [Installation and configuration](docs/installation.md#image-generation-setup) for full provider and operating system setup steps.

## Supported models

### Standard image generation (`png`)

| Provider | API key variable | Models | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst`, `microsoft/mai-image-2.7` | `bytedance-seed/seedream-5-5` |

When you use OpenRouter for standard `png` images, Visualkan can fetch the live OpenRouter image catalog with provider, release date, and pricing details.

### Static vector (`svg` in `vector` mode)

| Provider | API key variable | Models | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

For structured styles (`diagram`, `structured` mindmaps, and `mockup` wireframes), your AI agent can also write deterministic SVG directly and validate it with the runtime's `sanitize-svg` guard.

> [!NOTE]
> Visualkan supports `png` (`standard` mode) and `svg` (`vector` mode). Animated GIF and static GIF output were removed in `v0.1.7`. OpenRouter live model discovery is disabled for `vector` mode, which defaults to `recraft/recraft-v4.1-vector`. Native Auto Mode tools typically output raster PNG or WebP images rather than SVG.

### Optional default provider and model overrides

Set these read-only environment variables manually if you want a custom default outside Auto Mode. Visualkan never writes config files or edits shell profiles. Always pair `*_MODEL` with its matching `*_PROVIDER` variable whenever multiple API keys are set so Visualkan does not send a model slug to the wrong provider.

| Environment variable | Mode | Purpose | Valid values |
| --- | --- | --- | --- |
| `VISUALKAN_STANDARD_PROVIDER` | `standard` (`png`) | Preferred API provider | `openai`, `gemini`, or `openrouter` |
| `VISUALKAN_STANDARD_MODEL` | `standard` (`png`) | Default model for that provider | Curated `png` model or OpenRouter `provider/model` slug (for example, `black-forest-labs/flux-3-1-image`) |
| `VISUALKAN_VECTOR_PROVIDER` | `vector` (`svg`) | Preferred API provider | `openai`, `gemini`, or `openrouter` |
| `VISUALKAN_VECTOR_MODEL` | `vector` (`svg`) | Default model for that provider | Curated `vector` model (for example, `recraft/recraft-v4.1-vector`) |

Legacy `VISUALKAN_VECTOR_GIF_*` environment variables and `--mode vector-gif` were removed in `v0.1.8`.

See [Step 4 of Installation and configuration](docs/installation.md#step-4-configure-default-provider-and-model-overrides-optional) for step-by-step instructions and examples on setting default providers and models for your AI agent on Windows, macOS, and Linux.

## Scope and limitations

- **Share files, code, or URLs in chat first.** Visualkan reads only content already shared in your conversation, such as text you paste or files you ask your AI agent to read first. This boundary keeps skills from scanning your workspace or reading files like `.env`. If you pass only a file path, the skill pauses and asks you to share the content. See [the FAQ](docs/faq.md#can-visualkan-read-my-project-files-codebase-or-urls) for examples.
- **Per-image billing in API Mode.** Your provider bills each generated image call, and `multi-frame` runs send 3 to 5 concurrent calls through `batch-generate` after validating every prompt. The Step 4 confirmation plan always displays the call count before prompt construction or generation begins. `--quality` supports `draft`, `standard`, and `high` (default): OpenAI maps `draft` to `low`, `standard` to `medium`, and `high` to `high`; OpenRouter forwards `quality` and `size`; Gemini ignores `--quality` with a stderr note. If a batch fails partway through, finished frames remain on disk so you only retry failed frames. On quota or credit errors, Visualkan keeps your brief intact and waits for you to switch providers manually rather than switching billing accounts automatically.
- **Strict vector and PNG format checks.** When you request `png` or `svg`, the runtime inspects actual magic bytes and markup headers (stripping leading XML comments up to 8 KB), rejects SVG/HTML bytes for `png`, rejects mismatched extensions, and sanitizes SVG XML with strict allowlist checks in `sanitize_svg`. Live OpenRouter model discovery stays disabled for `vector` runs.
- **No persistent config writes.** Visualkan never writes config files in your home directory or edits shell profiles. It reads custom defaults only from environment variables that you manage.

## Documentation

| Guide | What it covers |
| --- | --- |
| [Quick start](docs/quick-start.md) | Five-minute walkthrough covering installation through your first saved whiteboard image |
| [Installation and configuration](docs/installation.md) | AI agent commands, terminal install, Python guide, API keys, and override variables |
| [Examples gallery](examples/README.md) | Fourteen full skill runs (including native SVG re-theming and a 3-slide deck) with provenance and prompts |
| [User guide](docs/user-guide.md) | All six styles, interview flow, Mermaid and file workflows, models, and output files |
| [Parameters reference](docs/parameters.md) | Complete list of shared and per-skill parameters with plain-language and shorthand examples |
| [Architecture](docs/architecture.md) | Build pipeline (`src/` to `skills/`), standalone skill layout, and runtime flow |
| [Security](docs/security.md) | Threat model, external HTTPS endpoints, SSRF and SVG guards, and audit remediations |
| [Troubleshooting](docs/troubleshooting.md) | Fixes for hidden skills, Windows Python issues, key errors, and format mismatches |
| [FAQ](docs/faq.md) | Answers about Python, API keys, vector models, pricing, and data privacy |
| [Contributing](CONTRIBUTING.md) | Contributor workflow, invariants, local checks, and EN+ID docs parity rules |
| [Changelog](CHANGELOG.md) | Release notes and version history |

## Contributing and support

- **Questions and bugs.** Open an issue in [GitHub Issues](https://github.com/dapih/visualkan/issues) or check [Troubleshooting](docs/troubleshooting.md) and [FAQ](docs/faq.md).
- **Security and data boundaries.** Review [docs/security.md](docs/security.md) for external endpoints, SVG sanitization, and credential handling.
- **Pull requests.** Edit source templates and runtime code under `src/`, never generated files inside `skills/`. Rebuild and run the test suite before opening a PR:

```bash
python scripts/build_skills.py
python scripts/build_skills.py --check
python -m pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [docs/architecture.md](docs/architecture.md), and [docs/releasing.md](docs/releasing.md) for repository and release conventions.

## Credits and license

Visualkan began as a fork of Eric Blue's `visual-explainer` skill and was rebuilt into six standalone style skills. It is licensed under MIT; see [LICENSE](LICENSE).
