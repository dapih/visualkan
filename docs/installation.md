[Home](../README.md) · [Quick Start](quick-start.md) · **Installation** · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md)

# Installation and configuration

Install Visualkan into your agent harness (such as Claude Code, Antigravity, Codex, ChatGPT Desktop, Gemini CLI, Cursor, OpenCode, or Pi) and set up image generation. You can install all six style skills together or install a single standalone skill.

## Supported agent harnesses

| Agent harness | Terminal install slug (`-a`) | Project skills folder | Global skills folder |
|---|---|---|---|
| Claude Code | `claude-code` | `.claude/skills/` | `~/.claude/skills/` |
| Antigravity | `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` |
| Gemini CLI | `gemini-cli` | `.agents/skills/` | `~/.gemini/skills/` |
| Codex CLI and ChatGPT Desktop | `codex` | `.codex/skills/` | `~/.codex/skills/` |
| Cursor | `cursor` | `.cursor/skills/` | `~/.cursor/skills/` |
| OpenCode | `opencode` | `.agents/skills/` | `~/.config/opencode/skills/` |
| OpenClaw | `openclaw` | `skills/` | `~/.openclaw/skills/` |
| Hermes Agent | `hermes-agent` | `.agents/skills/` | `~/.hermes/skills/` |
| Windsurf | `windsurf` | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` |
| GitHub Copilot (VS Code) | `github-copilot` | `.github/skills/` | `~/.copilot/skills/` |

## Method 1: Install from inside your agent harness

Follow the numbered steps for your agent harness below.

### Claude Code

1. Open a Claude Code session.
2. Run both slash commands in chat:
   ```text
   /plugin marketplace add dapih/visualkan
   /plugin install visualkan@visualkan
   ```
3. Verify the skills appear by typing `/visualkan-` in chat.

### Antigravity

1. Open an Antigravity chat session.
2. Type `/plugin` in chat to open the plugin manager and add `https://github.com/dapih/visualkan`.
3. Alternatively, install from your terminal:
   ```bash
   agy plugin install https://github.com/dapih/visualkan
   ```

### Codex CLI and ChatGPT Desktop

1. Open Codex CLI or ChatGPT Desktop.
2. Run the built-in `$skill-installer` skill in chat:
   ```text
   $skill-installer Install skills from https://github.com/dapih/visualkan
   ```
   To install only one skill, name its folder inside the repo:
   ```text
   $skill-installer Install skills/visualkan-whiteboard from https://github.com/dapih/visualkan
   ```
3. Restart Codex so it reloads your skills folder.

### Gemini CLI

1. Run Gemini CLI's built-in installer in your terminal:
   ```bash
   gemini skills install https://github.com/dapih/visualkan.git
   ```
   To install only one style skill, add `--path`:
   ```bash
   gemini skills install https://github.com/dapih/visualkan.git --path skills/visualkan-whiteboard
   ```
2. Inside your active Gemini CLI session, reload skills and confirm they are listed:
   ```text
   /skills reload
   /skills list
   ```

### Cursor, OpenCode, and other agent harnesses with terminal access

1. Open chat in your agent harness.
2. Ask it to run the installer for all six skills:
   ```text
   Install the Visualkan skills from dapih/visualkan by running: npx skills add dapih/visualkan
   ```
3. To install only one skill, name it with `-s`:
   ```text
   Install visualkan-whiteboard by running: npx skills add dapih/visualkan -s visualkan-whiteboard
   ```

## Method 2: Install from your terminal

If you have Node.js installed, run `npx skills add` inside your project folder. Project scope is the default.

Install all six skills:

```bash
npx skills add dapih/visualkan
```

Install one standalone skill:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
```

Install globally for all projects:

```bash
npx skills add dapih/visualkan -g
```

Target a specific agent harness or pin a release tag:

```bash
npx skills add dapih/visualkan -a claude-code
npx skills add dapih/visualkan#v0.1.3
```

Update an existing installation later:

```bash
npx skills update
```

## Method 3: Manual folder copy

Every folder inside `skills/` is completely self-contained.

1. Download or clone `https://github.com/dapih/visualkan`.
2. Copy any `skills/visualkan-<style>/` folder into your agent harness's project or global skills directory from the table above.
3. Keep `SKILL.md`, `references/`, and `scripts/` together inside that copied folder.

## Image generation setup

Visualkan supports two modes for creating images.

### Auto Mode (no API key or Python needed)

**Antigravity**, **Gemini CLI**, and **Codex / ChatGPT Desktop** include built-in image generation. Visualkan uses **Auto Mode** in those agent harnesses by default.

- No API key is needed.
- No Python installation is needed.
- No model setup is needed.

You can still switch to **API Mode** per run (in your prompt, Part 1 interview, or Step 4 confirmation gate) when Python 3.10+ and the target provider API key are set.

### API Mode (OpenAI, Gemini, or OpenRouter)

**Claude Code**, **OpenCode**, **Cursor**, and other agent harnesses without a built-in image tool use **API Mode** automatically.

#### Do you need Python?

- You do **not** need Python to install Visualkan skills.
- You do **not** need Python in Auto Mode for image generation. Opt-in companion Markdown briefs use `visualkan_runtime.py write-brief` when Python 3.10+ is installed and fall back to native `Write` in Auto Mode when Python is absent.
- You **do** need Python 3.10 or later in **API Mode**, because the bundled helper script (`scripts/visualkan_runtime.py`) runs with Python's standard library (zero `pip install` packages required).

> [!NOTE]
> Agent harnesses (such as Antigravity, Codex, and Claude Code) do **not** automatically install Python on your computer when you install the harness. Most macOS and Linux computers already include Python 3, while Windows users running API Mode may need to install it once.

#### Step 1: Check Python 3.10 or later

1. Open your terminal and run:
   ```bash
   python3 --version
   ```
   On Windows PowerShell, you can also run `python --version` (or `py -3 --version`).
2. If the printed version is `3.10` or higher, continue to Step 2.
3. If the command fails, prints an older version, or opens the Microsoft Store on Windows:
   1. Download the installer from [python.org/downloads](https://www.python.org/downloads/).
   2. On Windows, check **Add python.exe to PATH** on the first installer screen.
   3. Complete the install, open a new terminal window, and run `python --version` again to confirm.

#### Step 2: Get an API key

An API key is a private password that identifies your account to an image provider. Keep it secret and never paste it into a prompt or commit it to git. Pick one provider below:

- **OpenAI (`OPENAI_API_KEY`)**:
  1. Open [platform.openai.com/api-keys](https://platform.openai.com/api-keys) and sign in.
  2. Click **Create new secret key**.
  3. Copy the key (starts with `sk-`).
- **Google Gemini (`GEMINI_API_KEY`)**:
  1. Open [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and sign in with your Google account.
  2. Click **Create API key**.
  3. Copy the key (starts with `AIza`).
- **OpenRouter (`OPENROUTER_API_KEY`)**:
  1. Open [openrouter.ai/keys](https://openrouter.ai/keys) and sign in.
  2. Click **Create Key**.
  3. Copy the key (starts with `sk-or-v1-`).

#### Step 3: Store your API key as an environment variable

Set your key in an environment variable so your agent harness reads it locally without you pasting secrets into chat. Replace `OPENAI_API_KEY` and `"sk-..."` with your chosen variable (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) and real key.

##### Windows (PowerShell, current terminal window only)

```powershell
$env:OPENAI_API_KEY = "sk-..."
```

##### Windows (Command Prompt, current window only)

```cmd
set OPENAI_API_KEY=sk-...
```

##### Windows (permanent across restarts)

1. Press the **Windows** key and type `env`.
2. Click **Edit environment variables for your account**.
3. Under **User variables**, click **New**.
4. Type `OPENAI_API_KEY` (or `GEMINI_API_KEY` or `OPENROUTER_API_KEY`) in **Variable name**.
5. Paste your key in **Variable value**.
6. Click **OK** on the **New User Variable** dialog.
7. Click **OK** on the **Environment Variables** window.
8. Close and reopen your terminal and agent harness so they load the new variable.

##### macOS (current terminal window only)

```bash
export OPENAI_API_KEY="sk-..."
```

##### macOS (permanent across restarts)

Modern macOS uses zsh by default (`~/.zshrc`). If you use bash, edit `~/.bash_profile` instead.

1. Append the export command to `~/.zshrc`:
   ```bash
   echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc
   ```
2. Reload your shell profile:
   ```bash
   source ~/.zshrc
   ```
3. Reopen your agent harness if it is already running.

##### Linux (current terminal window only)

```bash
export OPENAI_API_KEY="sk-..."
```

##### Linux (permanent across restarts)

Edit `~/.bashrc` (or `~/.zshrc` if you use zsh):

1. Append the export command to `~/.bashrc`:
   ```bash
   echo 'export OPENAI_API_KEY="sk-..."' >> ~/.bashrc
   ```
2. Reload your shell profile:
   ```bash
   source ~/.bashrc
   ```
3. Reopen your agent harness if it is already running.

#### Step 4: Configure default provider and model overrides (optional)

When you run in API Mode without naming a provider or model, Visualkan checks these optional read-only environment variables first, then falls back to the first API key found in the order `OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`.

Visualkan never writes config files or edits shell profiles. You manage all four variables manually:

| Environment variable | Applies to formats | Purpose | Valid values |
|---|---|---|---|
| `VISUALKAN_STANDARD_PROVIDER` | `png` | Default API provider | `openai`, `gemini`, `openrouter` |
| `VISUALKAN_STANDARD_MODEL` | `png` | Default model for that provider | Any curated `png` model, or any OpenRouter `provider/model` slug |
| `VISUALKAN_VECTOR_GIF_PROVIDER` | `svg`, `gif`, `animated-gif` | Default API provider | `openai`, `gemini`, `openrouter` |
| `VISUALKAN_VECTOR_GIF_MODEL` | `svg`, `gif`, `animated-gif` | Default model for that provider | Curated model valid for the chosen mode (`recraft/recraft-v4.1-vector` is `svg`-only and rejected in `gif` mode; `google/gemini-nano-banana-3` and `openai/gpt-image-2.6-sunburst` work across both `vector` and `gif` on OpenRouter) |

> [!TIP]
> Always set the matching provider variable together with a model variable. For example, if `OPENAI_API_KEY` is set alongside `OPENROUTER_API_KEY`, setting `VISUALKAN_STANDARD_MODEL` to an OpenRouter slug without setting `VISUALKAN_STANDARD_PROVIDER="openrouter"` causes OpenAI to reject the OpenRouter model name.

##### Example A: Standard image (`png`) defaults (OpenRouter + FLUX 3.1 Image)

**Windows PowerShell (current window only):**

```powershell
$env:VISUALKAN_STANDARD_PROVIDER = "openrouter"
$env:VISUALKAN_STANDARD_MODEL = "black-forest-labs/flux-3-1-image"
```

**Windows (permanent across restarts):**

1. Press the **Windows** key and type `env`.
2. Click **Edit environment variables for your account**.
3. Under **User variables**, click **New**.
4. Set **Variable name** to `VISUALKAN_STANDARD_PROVIDER` and **Variable value** to `openrouter`, then click **OK**.
5. Click **New** again under **User variables**.
6. Set **Variable name** to `VISUALKAN_STANDARD_MODEL` and **Variable value** to `black-forest-labs/flux-3-1-image`, then click **OK**.
7. Click **OK** to close the **Environment Variables** window.
8. Close and reopen your terminal and agent harness.

**macOS (`~/.zshrc`):**

1. Save both lines to `~/.zshrc` and reload:
   ```bash
   echo 'export VISUALKAN_STANDARD_PROVIDER="openrouter"' >> ~/.zshrc
   echo 'export VISUALKAN_STANDARD_MODEL="black-forest-labs/flux-3-1-image"' >> ~/.zshrc
   source ~/.zshrc
   ```
2. Reopen your agent harness if it is already running.

**Linux (`~/.bashrc`):**

1. Save both lines to `~/.bashrc` and reload:
   ```bash
   echo 'export VISUALKAN_STANDARD_PROVIDER="openrouter"' >> ~/.bashrc
   echo 'export VISUALKAN_STANDARD_MODEL="black-forest-labs/flux-3-1-image"' >> ~/.bashrc
   source ~/.bashrc
   ```
2. Reopen your agent harness if it is already running.

##### Example B: Vector and GIF (`svg`, `gif`, `animated-gif`) defaults (OpenRouter + Nano Banana 3)

Leaving `VISUALKAN_VECTOR_GIF_MODEL` unset lets Visualkan pick `recraft/recraft-v4.1-vector` automatically for `svg` and `google/gemini-nano-banana-3` for `gif` and `animated-gif` on OpenRouter. Set both variables below only if you want one model across both modes (do not set `recraft/recraft-v4.1-vector` if you run `gif` or `animated-gif`):

**Windows PowerShell (current window only):**

```powershell
$env:VISUALKAN_VECTOR_GIF_PROVIDER = "openrouter"
$env:VISUALKAN_VECTOR_GIF_MODEL = "google/gemini-nano-banana-3"
```

**Windows (permanent across restarts):**

1. Press the **Windows** key and type `env`.
2. Click **Edit environment variables for your account**.
3. Under **User variables**, click **New**.
4. Set **Variable name** to `VISUALKAN_VECTOR_GIF_PROVIDER` and **Variable value** to `openrouter`, then click **OK**.
5. Click **New** again under **User variables**.
6. Set **Variable name** to `VISUALKAN_VECTOR_GIF_MODEL` and **Variable value** to `google/gemini-nano-banana-3`, then click **OK**.
7. Click **OK** to close the **Environment Variables** window.
8. Close and reopen your terminal and agent harness.

**macOS (`~/.zshrc`):**

```bash
echo 'export VISUALKAN_VECTOR_GIF_PROVIDER="openrouter"' >> ~/.zshrc
echo 'export VISUALKAN_VECTOR_GIF_MODEL="google/gemini-nano-banana-3"' >> ~/.zshrc
source ~/.zshrc
```

**Linux (`~/.bashrc`):**

```bash
echo 'export VISUALKAN_VECTOR_GIF_PROVIDER="openrouter"' >> ~/.bashrc
echo 'export VISUALKAN_VECTOR_GIF_MODEL="google/gemini-nano-banana-3"' >> ~/.bashrc
source ~/.bashrc
```
