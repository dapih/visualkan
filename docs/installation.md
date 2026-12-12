# Installation and configuration

Install Visualkan into your AI coding assistant and configure image generation. You can install all six style skills together or install one standalone skill.

## Supported AI assistants

| Assistant | Terminal install slug (`-a`) | Project skills folder | Global skills folder |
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

## Method 1: Install from inside your AI assistant

Use your assistant's built-in command or ask the assistant directly in chat.

### Claude Code

Run these slash commands inside Claude Code:

```text
/plugin marketplace add dapih/visualkan
/plugin install visualkan@visualkan
```

### Antigravity

Open the plugin manager from chat by typing `/plugin`, then add `https://github.com/dapih/visualkan`. From a terminal, you can also run:

```bash
agy plugin install https://github.com/dapih/visualkan
```

### Codex CLI and ChatGPT Desktop

Invoke the built-in `$skill-installer` skill in chat and ask it to install from `https://github.com/dapih/visualkan` (or target one folder such as `skills/visualkan-whiteboard`). Restart Codex after installation finishes so the new skills appear.

### Gemini CLI

Install from your terminal with Gemini CLI's built-in skills command:

```bash
gemini skills install https://github.com/dapih/visualkan.git
```

To install only one style skill, pass `--path`:

```bash
gemini skills install https://github.com/dapih/visualkan.git --path skills/visualkan-whiteboard
```

Inside an active Gemini CLI session, run `/skills list` to check loaded skills and `/skills reload` to refresh after installing.

### Cursor, OpenCode, and other assistants with terminal access

Paste this instruction into chat and let your assistant run the installer for you:

```text
Install the Visualkan skills from dapih/visualkan by running: npx skills add dapih/visualkan
```

To install only one skill instead of all six, name it with `-s`:

```text
Install visualkan-whiteboard by running: npx skills add dapih/visualkan -s visualkan-whiteboard
```

## Method 2: Install from your terminal

If you have Node.js installed, run `npx skills add` in your project folder. Project scope is the default.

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

Target a specific assistant or pin a release tag:

```bash
npx skills add dapih/visualkan -a claude-code
npx skills add dapih/visualkan#v0.1.1
```

Update an existing installation later:

```bash
npx skills update
```

## Method 3: Manual folder copy

Every folder inside `skills/` is completely self-contained.

1. Download or clone `https://github.com/dapih/visualkan`.
2. Copy any `skills/visualkan-<style>/` folder into your assistant's project or global skills directory from the table above.
3. Keep the `SKILL.md`, `references/`, and `scripts/` subdirectories together inside that copied folder.

## Image generation setup

Visualkan supports two modes for creating images.

### Auto Mode (no API key needed)

**Antigravity**, **Gemini CLI**, and **Codex / ChatGPT Desktop** include built-in image generation. Visualkan uses **Auto Mode** on those platforms by default.

- No API key is needed.
- No Python installation is needed.
- No model list setup is needed.

You can still switch to **API Mode** during the skill interview if you want a specific provider or OpenRouter model.

### API Mode (OpenAI, Gemini, or OpenRouter)

**Claude Code**, **OpenCode**, **Cursor**, and other assistants without a built-in image tool use **API Mode** automatically.

#### Step 1: Check Python 3.10 or later

API Mode runs a bundled Python script that uses only the Python standard library. No `pip install` step is needed.

Check your version in a terminal:

```bash
python3 --version
```

If `python3` prints a version older than `3.10`, or fails to run, install Python from [python.org/downloads](https://www.python.org/downloads/). On Windows, if `python3` opens the Microsoft Store instead of printing a version, install Python from `python.org` and check **Add python.exe to PATH** during setup.

#### Step 2: Get an API key

An API key is a private password that identifies your account to an image service. Keep it secret and never commit it to a repository. Pick one provider below:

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

Set your key in an environment variable so your assistant never asks you to paste it into chat. Replace `OPENAI_API_KEY` and `"sk-..."` with your chosen provider variable (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) and real key.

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
2. Open **Edit environment variables for your account**.
3. Under **User variables**, click **New**.
4. Enter `OPENAI_API_KEY` as the **Variable name**.
5. Paste your key as the **Variable value**.
6. Click **OK** on every open dialog.
7. Close and reopen your terminal and AI assistant so they load the new variable.

##### macOS (current terminal window only)

```bash
export OPENAI_API_KEY="sk-..."
```

##### macOS (permanent across restarts)

Modern macOS uses zsh by default (`~/.zshrc`). If you use bash, edit `~/.bash_profile` instead.

```bash
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc
source ~/.zshrc
```

##### Linux (current terminal window only)

```bash
export OPENAI_API_KEY="sk-..."
```

##### Linux (permanent across restarts)

Edit `~/.bashrc` (or `~/.zshrc` if you use zsh):

```bash
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.bashrc
source ~/.bashrc
```

Reopen your terminal and AI assistant after saving permanent changes.

#### Step 4: Provider precedence and read-only default overrides

When you run in API Mode without naming a provider, Visualkan picks a provider in this order:

1. Your optional mode-specific environment variable (`VISUALKAN_STANDARD_PROVIDER` for `png`, or `VISUALKAN_VECTOR_GIF_PROVIDER` for `svg`, `gif`, and `animated-gif`), if its matching API key is set.
2. The first API key found in the order `OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`.

You can also pre-select a default model manually with read-only environment variables (`VISUALKAN_STANDARD_MODEL` or `VISUALKAN_VECTOR_GIF_MODEL`). Visualkan never writes config files or edits shell profiles on your behalf.

For example, to make OpenRouter with `black-forest-labs/flux-3-1-image` your default for standard `png` images, set both variables using the same steps you used for your API key:

- **Windows PowerShell (current window):**
  ```powershell
  $env:VISUALKAN_STANDARD_PROVIDER = "openrouter"
  $env:VISUALKAN_STANDARD_MODEL = "black-forest-labs/flux-3-1-image"
  ```
- **Windows (permanent):** Add both `VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` under **User variables** in **Edit environment variables for your account**, then reopen your terminal and assistant.
- **macOS (`~/.zshrc`) / Linux (`~/.bashrc`):**
  ```bash
  export VISUALKAN_STANDARD_PROVIDER="openrouter"
  export VISUALKAN_STANDARD_MODEL="black-forest-labs/flux-3-1-image"
  ```

For `svg`, `gif`, or `animated-gif` defaults, use `VISUALKAN_VECTOR_GIF_PROVIDER` and `VISUALKAN_VECTOR_GIF_MODEL` in the same way.
