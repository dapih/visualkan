# Visualkan

Turn any topic, notes, Mermaid diagram, or code summary into a clear visual explanation directly inside your AI coding assistant.

Web tools like NotebookLM lock you into fixed templates and manual copy-pasting. Visualkan brings visual explanation straight into your workflow as six standalone skills. You pick a style, answer a short two-part interview in plain English, review the exact plan before spending a cent, and get publication-ready images saved right inside your project.

## Pick the style you need

Every style is an independent skill with zero dependencies on the others. Install all six or pick only the one you want.

| Skill | Best for | Default size |
|---|---|---|
| `visualkan-whiteboard` | Hand-drawn teaching boards, brainstorming, approachable walkthroughs | `1536x1024` (Landscape) |
| `visualkan-infographic` | Text-heavy content, numbered guides, side-by-side comparisons | `1024x1536` (Portrait) |
| `visualkan-presentation` | Keynote slides with one main graphic and 2 to 5 takeaways | `1536x1024` (Landscape) |
| `visualkan-diagram` | Technical architecture, flowcharts, and Mermaid conversions | `1024x1024` (Square) |
| `visualkan-mindmap` | Radial knowledge maps (`colorful` organic or `structured` XMind-style) | `1536x1024` (Landscape) |
| `visualkan-mockup` | UI wireframes inside `mobile`, `tablet`, or `desktop` frames | `1024x1536` / `1536x1024` |

## How it works

Visualkan replaces complex command flags with a guided conversation.

1. **Share what you want to visualize.** Describe a topic, paste notes or a Mermaid diagram, or ask your assistant to read a file first before invoking a skill. For example, type `/visualkan-whiteboard Explain how DNS resolution works`.
2. **Pick your deterministic settings (Part 1).** Choose output format (`png`, `svg`, `gif`, or `animated-gif`), orientation, draw feel (`sketch`, `normal`, or `polished`), density, and single or multi-frame output. You can also accept all defaults in one reply.
3. **Sharpen the idea together (Part 2).** Answer 1 to 3 targeted clarifying questions, each with a recommended option. When a topic is too dense for one legible image, the skill recommends a 3 to 5 frame progressive series.
4. **Approve the plan, then generate.** Review the extracted sections, visual metaphors, and route before anything runs. Your finished image saves to `visualkan-output/` in your project folder.

## Install Visualkan

### Option A: Install from inside your AI assistant

Use the command for your assistant below:

- **Claude Code**: Run these two slash commands in chat:
  ```text
  /plugin marketplace add dapih/visualkan
  /plugin install visualkan@visualkan
  ```
- **Antigravity**: Open `/plugin` in chat and add `https://github.com/dapih/visualkan`, or run `agy plugin install https://github.com/dapih/visualkan` in a terminal.
- **Codex CLI and ChatGPT Desktop**: Invoke `$skill-installer` in chat with `https://github.com/dapih/visualkan`, then restart Codex.
- **Gemini CLI**: Run `gemini skills install https://github.com/dapih/visualkan.git` (add `--path skills/visualkan-whiteboard` for one skill), then run `/skills reload` inside your session.
- **Cursor, OpenCode, and other assistants with chat terminal access**: Ask your assistant in chat:
  ```text
  Install the Visualkan skills from dapih/visualkan by running: npx skills add dapih/visualkan
  ```

### Option B: Install from your terminal

Install all six skills into your current project:

```bash
npx skills add dapih/visualkan
```

Install one standalone skill or install globally:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
npx skills add dapih/visualkan -g
```

### Option C: Manual folder copy

Clone or download this repository and copy any `skills/visualkan-<style>/` folder into your assistant's skills directory. See [Installation and configuration](docs/installation.md) for every assistant's folder paths.

## Set up image generation

Visualkan works in two modes depending on your assistant.

### Option 1: Auto Mode (no API key needed)

If you use **Antigravity**, **Gemini CLI**, or **Codex / ChatGPT Desktop**, image generation is built into your assistant. No API key, model list, or Python setup is needed. You can still switch to API Mode during the interview if you want a specific provider or OpenRouter model.

### Option 2: API Mode (OpenAI, Gemini, or OpenRouter)

If you use **Claude Code**, **OpenCode**, **Cursor**, or another assistant without a built-in image tool, Visualkan runs a bundled Python 3.10+ script (`scripts/visualkan_runtime.py`) that needs zero `pip install` packages.

1. **Confirm Python 3.10 or later** by running `python3 --version` (install from [python.org/downloads](https://www.python.org/downloads/) if missing).
2. **Create one API key** from [platform.openai.com/api-keys](https://platform.openai.com/api-keys) (`OPENAI_API_KEY`), [aistudio.google.com/apikey](https://aistudio.google.com/apikey) (`GEMINI_API_KEY`), or [openrouter.ai/keys](https://openrouter.ai/keys) (`OPENROUTER_API_KEY`).
3. **Store your key in an environment variable** before starting your assistant:

   **Windows PowerShell (current terminal window only):**
   ```powershell
   $env:OPENAI_API_KEY = "sk-..."
   ```

   **Windows (permanent across restarts):**
   Press the **Windows** key, open **Edit environment variables for your account**, click **New** under **User variables**, add `OPENAI_API_KEY` (or `GEMINI_API_KEY` or `OPENROUTER_API_KEY`) with your key, click **OK**, and reopen your terminal and assistant.

   **macOS (current window or permanent in `~/.zshrc`):**
   ```bash
   export OPENAI_API_KEY="sk-..."
   ```
   To save permanently on macOS:
   ```bash
   echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc
   source ~/.zshrc
   ```

   **Linux (current window or permanent in `~/.bashrc`):**
   ```bash
   export OPENAI_API_KEY="sk-..."
   ```
   To save permanently on Linux:
   ```bash
   echo 'export OPENAI_API_KEY="sk-..."' >> ~/.bashrc
   source ~/.bashrc
   ```

See [Installation and configuration](docs/installation.md#image-generation-setup) for full setup details.

## Supported models at a glance

### Standard image generation (`png`)

- **OpenAI (`OPENAI_API_KEY`)**: `gpt-image-2.6-sunburst` (default), `gpt-image-2.6-flare`
- **Gemini (`GEMINI_API_KEY`)**: `gemini-nano-banana-3` (default), `gemini-nano-banana-2.1`
- **OpenRouter (`OPENROUTER_API_KEY`)**: `microsoft/mai-image-2.7` (default), `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst`

When using OpenRouter for `png` images, Visualkan can fetch the live OpenRouter image catalog with provider, release date, and pricing, then print the exact `VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` commands so you can set your default manually.

Set optional read-only default provider or model overrides manually via environment variables (`VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_GIF_PROVIDER`, and `VISUALKAN_VECTOR_GIF_MODEL`). Visualkan never writes config files or edits shell profiles.

### Static Vector (SVG), GIF, and Animated GIF (`svg`, `gif`, `animated-gif`)

- **OpenAI (`OPENAI_API_KEY`)**: `gpt-image-2.6-sunburst` (default), `gpt-image-2.6-flare`
- **Gemini (`GEMINI_API_KEY`)**: `gemini-nano-banana-3` (default), `gemini-nano-banana-2.1`
- **OpenRouter (`OPENROUTER_API_KEY`, curated list only)**: `recraft/recraft-v4.1-vector` (default), `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst`

## Documentation

| Guide | What it covers |
|---|---|
| [Quick start](docs/quick-start.md) | Five-minute walkthrough from install to your first saved whiteboard image |
| [Installation and configuration](docs/installation.md) | Assistant commands, terminal install, Python check, and API key setup |
| [User guide](docs/user-guide.md) | All six styles, interview flow, Mermaid and code inputs, models, and output files |
| [Troubleshooting](docs/troubleshooting.md) | Solutions for hidden skills, Windows Python issues, key errors, and format mismatches |
| [FAQ](docs/faq.md) | Common questions about API keys, pricing, data privacy, and updates |
| [Changelog](CHANGELOG.md) | Release notes and version history |

## Credits and license

Visualkan began as a fork of Eric Blue's `visual-explainer` skill and has since been rebuilt into standalone style skills. Licensed under MIT; see [LICENSE](LICENSE).
