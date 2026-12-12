<div align="center">

# Visualkan

Turn ideas, concepts, topics, notes, Mermaid diagrams, report or code summaries into clear visual explanations inside your AI agents. 

[![CI](https://img.shields.io/github/actions/workflow/status/dapih/visualkan/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/dapih/visualkan/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/dapih/visualkan?style=for-the-badge)](https://github.com/dapih/visualkan/releases)
[![License](https://img.shields.io/github/license/dapih/visualkan?style=for-the-badge)](https://github.com/dapih/visualkan/blob/main/LICENSE)

[Quick Start](docs/quick-start.md) · [Install](docs/installation.md) · [Examples](examples/README.md) · [Styles](#pick-the-style-you-need) · [Models](#supported-models) · [User Guide](docs/user-guide.md)<br />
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

Dedicated web tools lock you into fixed templates and manual copy-pasting. Visualkan runs directly inside your AI assistant as six independent skills. You pick the style you want, answer a short guided interview in plain language, review the plan before anything runs, and save finished visuals straight into your project folder.

Each skill works completely on its own with zero cross-skill dependencies. Install all six together or install only the style you need.

Visualkan runs natively on Codex CLI, ChatGPT Desktop, Antigravity, and Gemini CLI without any API key or additional setup. It also works with Claude Code, Claude Desktop, Cursor, OpenCode, Pi, Hermes, and many other AI agents (requires Python 3.10+ and an OpenAI/Gemini/OpenRouter API key for image generation).

## Quick start

1. **Install one skill** (or all six with `npx skills add dapih/visualkan`):
  *Install all six skills at once:*
  ```bash
  npx skills add dapih/visualkan
  ```

  *Or install one skill at a time:*
   ```bash
   npx skills add dapih/visualkan -s visualkan-whiteboard
   ```
   See all Visualkan skills *[here](#pick-the-style-you-need)*.

  *Using Claude Code, Antigravity, Codex, or Gemini CLI? See [Install Visualkan](#install-visualkan).*

2. **Set an API key only if needed:** Antigravity, Gemini CLI, and Codex / ChatGPT Desktop work out of the box in **Auto Mode** with no API key or Python setup. In Claude Code, Cursor, or OpenCode (**API Mode**), export `OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY` (requires Python 3.10+). See [Setting up API keys](#option-2-api-mode-openai-gemini-or-openrouter).

3. **Run your first visual in chat:**
   ```text
   /visualkan-whiteboard Explain how DNS works
   ```
   Accept the interview defaults, approve the Step 5 confirmation plan, and inspect the saved file:
   ```text
   visualkan-output/whiteboard_20261212_011530.png
   ```

See the [Quick start guide](docs/quick-start.md) for the full five-minute walkthrough.

## Pick the style you need

| Skill | Best for | Default size | Example prompt |
|---|---|---|---|
| `visualkan-whiteboard` | Hand-drawn teaching boards, brainstorming, approachable walkthroughs | `1536x1024` (Landscape) | `/visualkan-whiteboard Explain how DNS works` |
| `visualkan-infographic` | Text-heavy content, numbered guides, side-by-side comparisons | `1024x1536` (Portrait) | `/visualkan-infographic Compare SQL and NoSQL` |
| `visualkan-presentation` | Keynote slides with one main graphic and 2 to 5 takeaways | `1536x1024` (Landscape) | `/visualkan-presentation Summarize our Q3 launch` |
| `visualkan-diagram` | Technical architecture, flowcharts, and Mermaid conversions | `1024x1024` (Square) | `/visualkan-diagram Draw the OAuth2 login flow` |
| `visualkan-mindmap` | Radial knowledge maps (`colorful` organic or `structured` XMind-style) | `1536x1024` (Landscape) | `/visualkan-mindmap Map Python testing tools` |
| `visualkan-mockup` | UI wireframes inside `mobile`, `tablet`, or `desktop` frames | `1024x1536` (`mobile`/`tablet`) / `1536x1024` (`desktop`) | `/visualkan-mockup Desktop admin dashboard` |

## How a run works

1. **Share what you want to visualize.** Type a topic, paste notes or a Mermaid diagram, or ask your assistant to read a file into chat before calling a skill.
2. **Choose deterministic settings (Part 1).** Pick output format (`png`, `svg`, `gif`, or `animated-gif`), orientation, draw feel (`sketch`, `normal`, or `polished`), density, and single or multi-frame output. You can also accept all defaults in one reply.
3. **Refine the idea together (Part 2).** Answer 1 to 3 targeted clarifying questions, each paired with a recommended option. When your topic is too dense for one legible image, the skill recommends a 3 to 5 frame progressive series.
4. **Approve the plan and generate.** Review the extracted sections, visual metaphors, output directory, and route before anything runs. Your finished image saves inside `visualkan-output/` when a workspace is open (or asks for your preferred output directory and permission first when no workspace is open).

## Usage examples

**Basic topic prompt:**
```text
/visualkan-whiteboard Explain how DNS works
```

**Pre-fill style options in plain English:**
```text
/visualkan-whiteboard Make a rough sketch portrait whiteboard in 3 frames explaining OAuth2 login
```

**Visualize a Mermaid diagram or project file** *(ask your assistant to read the file into chat first)*:
```text
Read docs/checkout-flow.mmd, then /visualkan-diagram convert it into a polished diagram
```

Before any image is generated, Visualkan prints a confirmation plan and waits for your approval:

```text
Style: visualkan-diagram   Format: png
Size: 1024x1024            Draw feel: polished
Density: moderate          Frames: 1
Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Checkout request flow from cart validation through payment confirmation.
Sections: 1. Cart Validation, 2. Inventory Hold, 3. Payment Gateway, 4. Order Confirmation, 5. Receipt Event
```

Saved output example: `<your-root-project-directory>/visualkan-output/diagram_20261212_011530.png`

## Install Visualkan

See [supported AI agents](docs/installation.md#supported-ai-assistants) for all 10 supported tools and their project/global skills directories.

### Option A: Install from inside your AI agent

Pick your agent below and run its steps directly.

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
<summary>Cursor, OpenCode, and other AI agents</summary>

1. Open chat inside your AI agent.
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

Clone or download this repository and copy any `skills/visualkan-<style>/` folder into your agent's skills directory. See [Installation and configuration](docs/installation.md) for every agent's folder paths.

**Verify your installation:** Type `/visualkan-` in your chat with your AI agent to confirm the skill appears. In API Mode, you can also check available keys and default models from terminal with these commands:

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

Visualkan works in two modes depending on your assistant.

### Option 1: Auto Mode (no API key or Python needed)

If you use **Antigravity**, **Gemini CLI**, or **Codex / ChatGPT Desktop**, image generation is built into your assistant. No API key, model list, or Python setup is required. You can still switch to API Mode during the interview if you want a specific provider or OpenRouter model.

### Option 2: API Mode (OpenAI, Gemini, or OpenRouter)

If you use **Claude Code**, **OpenCode**, **Cursor**, or another assistant without a built-in image tool, Visualkan runs a Python 3.10+ script bundled inside each skill at `skills/visualkan-<style>/scripts/visualkan_runtime.py` (built from `src/shared/runtime.py`) that uses only Python's standard library (zero `pip install` packages required).

> [!NOTE]
> Python is **not** needed to install Visualkan skills and **not** needed in Auto Mode. AI assistants do not install Python automatically when you install the assistant. Most macOS and Linux systems already include Python 3, while Windows users running API Mode can install it from [python.org/downloads](https://www.python.org/downloads/).

1. **Confirm Python 3.10 or later** (API Mode only) by running `python3 --version` (`python --version` on Windows) in your terminal.
2. **Create one API key** from your chosen provider:
   - OpenAI (`OPENAI_API_KEY`): [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
   - Google Gemini (`GEMINI_API_KEY`): [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
   - OpenRouter (`OPENROUTER_API_KEY`): [openrouter.ai/keys](https://openrouter.ai/keys)
3. **Store your API key as an environment variable** before starting your assistant:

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
   6. Close and reopen your terminal and AI assistant.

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

### Static Vector (SVG), GIF, and Animated GIF (`svg`, `gif`, `animated-gif`)

| Provider | API key variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

> [!NOTE]
> Image models that natively generate SVG vector graphics or GIF files are still rare. As of December 12, 2026, OpenRouter's native SVG and GIF options are limited to **GPT Image 2.6 Sunburst**, **GPT Image 2.6 Flare**, **Nano Banana 3**, **Recraft V4.1 Vector**, **Recraft V4.1 Vector Pro**, **Recraft V4 Vector**, and **Recraft V4.1 Styles Vector**. Because options are narrow, Visualkan uses the curated 3-model OpenRouter list above and turns off live model discovery for SVG and GIF runs.

### Optional: Default provider and model overrides

Set these read-only environment variables manually if you want a custom default outside Auto Mode. Visualkan never writes config files or edits shell profiles. Always pair `*_MODEL` with its matching `*_PROVIDER` variable whenever multiple API keys are set so a model slug is not sent to the wrong provider.

| Environment variable | Mode | Purpose | Example value |
|---|---|---|---|
| `VISUALKAN_STANDARD_PROVIDER` | `png` | Preferred API provider | `openrouter` |
| `VISUALKAN_STANDARD_MODEL` | `png` | Default model for that provider | `black-forest-labs/flux-3-1-image` |
| `VISUALKAN_VECTOR_GIF_PROVIDER` | `svg`, `gif`, `animated-gif` | Preferred API provider | `openrouter` |
| `VISUALKAN_VECTOR_GIF_MODEL` | `svg`, `gif`, `animated-gif` | Default model for that provider | `recraft/recraft-v4.1-vector` |

See [Step 4 of Installation and configuration](docs/installation.md#step-4-configure-default-provider-and-model-overrides-optional) for step-by-step Windows, macOS, and Linux setup.

## Scope and limitations

- **Conversation-scoped inputs only:** Skills work strictly from content already shared in chat; ask your assistant to read files or summarize code modules before running a skill.
- **Per-image API Mode billing:** API Mode charges per image call on your provider account (`multi-frame` runs make 3 to 5 separate calls), always shown in the Step 5 confirmation block before anything runs.
- **Strict vector and GIF format checks:** When you request `svg`, `gif`, or `animated-gif`, the runtime inspects returned bytes and stops instead of silently saving a mislabeled PNG. Live OpenRouter model discovery is disabled for vector and GIF runs.
- **No persistent config writes:** Visualkan never creates `~/.visualkan/` config files or edits shell profiles; user defaults are read only from environment variables you manage yourself.

## Documentation

| Guide | What it covers |
|---|---|
| [Quick start](docs/quick-start.md) | Five-minute walkthrough from install to your first saved whiteboard image |
| [Installation and configuration](docs/installation.md) | Assistant commands, terminal install, Python guide, API keys, and override variables |
| [Examples gallery](examples/README.md) | Twelve full skill runs with prompts, mid-work briefs, and output images |
| [User guide](docs/user-guide.md) | All six styles, interview flow, Mermaid and file workflows, models, and output files |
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
