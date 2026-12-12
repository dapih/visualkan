[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · **Troubleshooting** · [FAQ](faq.md)

# Troubleshooting

Fixes for common installation, environment, and image generation errors.

## Installed skill does not appear in your assistant

**Symptom:** You ran the installer, but `/visualkan-whiteboard` (or another style) is missing from your slash command list.

**Fix by assistant:**
- **Codex CLI and ChatGPT Desktop**: Fully restart Codex after installation so it reloads `~/.codex/skills/`. Avoid installing the same skill into both `.codex/skills/` and `.agents/skills/`, because Codex lists duplicate entries.
- **Gemini CLI**: Run `/skills reload` inside your active session. If you installed at project scope and the skill stays hidden, make sure you marked the workspace folder as trusted in Gemini CLI.
- **Claude Code**: Global installs in `~/.claude/skills/` override project installs in `.claude/skills/`. Remove stale older copies from `~/.claude/skills/visualkan*` if an older version is shadowing a fresh project install.

## `python3` opens the Microsoft Store on Windows

**Symptom:** Running `python3 --version` opens the Microsoft Store app or prints `The file cannot be accessed by the system`.

**Fix:**
1. Download Python 3.10 or later from [python.org/downloads](https://www.python.org/downloads/).
2. Run the installer and check **Add python.exe to PATH**.
3. Open a new terminal window and run `python --version` to verify.

## "No API image generation key found"

**Symptom:** API Mode exits with `No API image generation key found` even though you created a key.

**Cause:** The environment variable is not set in the shell session that started your AI assistant.

**Fix:**
1. Verify whether your shell sees the variable:
   - Windows PowerShell: `echo $env:OPENAI_API_KEY` (or `GEMINI_API_KEY`, `OPENROUTER_API_KEY`)
   - macOS or Linux: `echo "$OPENAI_API_KEY"`
2. If empty, follow [Installation and configuration](installation.md#step-3-store-your-api-key-as-an-environment-variable).
3. Close and reopen your terminal and AI assistant after saving a permanent variable.

## Provider returned PNG instead of SVG or GIF

**Symptom:** You requested `svg`, `gif`, or `animated-gif`, and Visualkan stopped with `Requested SVG output, but the provider returned "png" data instead`.

**Cause:** The chosen model returned a raster PNG payload rather than vector XML or GIF bytes, and Visualkan refuses to write a mislabeled extension.

**Fix:**
- For `svg` on OpenRouter, use the default `recraft/recraft-v4.1-vector`.
- Or switch to **Auto Mode** on Antigravity, Gemini CLI, or Codex / ChatGPT Desktop, or choose a raster `png` format if the selected provider does not return vector/GIF bytes for that request.

## OpenRouter model rejected in SVG or GIF mode

**Symptom:** Passing a custom or discovered OpenRouter model fails with `Dynamic discovery is disabled for this mode`.

**Fix:** Only three OpenRouter models are permitted for `svg`, `gif`, and `animated-gif`: `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, and `openai/gpt-image-2.6-sunburst`. Pick one of those three or switch output format to `png` to use any OpenRouter image model.

## Prompt rejected by the quality gate

**Symptom:** `visualkan_runtime.py` rejects the run with `only X words` or `missing section: ...`.

**Cause:** The assistant built a prompt shorter than 300 words or skipped required ALL-CAPS headers from `references/style-template.md`.

**Fix:** Ask your assistant to re-read `references/style-template.md` inside the installed skill folder and rebuild the prompt with every required section header intact.

## OpenRouter discovery fails or times out

**Symptom:** Running `discover-openrouter` exits with a timeout or network error.

**Fix:**
1. Verify your internet connection and check that `https://openrouter.ai/api/v1/models` is reachable from your network.
2. Check that `OPENROUTER_API_KEY` is valid if your proxy requires authentication.
3. If discovery remains unavailable, select one of the nine built-in curated OpenRouter models listed in the [User guide](user-guide.md#standard-image-generation-models-png).

## Output directory prompt appears when no project is open

**Symptom:** Visualkan asks where to save images instead of saving automatically.

**Cause:** Your AI assistant has no active project or workspace directory open, so Visualkan asks for your preference and permission before writing outside a workspace.

**Fix:** Open your project folder as the active workspace, or confirm `./visualkan-output/` or `~/visualkan-output/` when asked during the interview.

## HTTP 401, 402, or 429 from a provider

**Symptom:** The provider API returns `401 Unauthorized`, `402 Payment Required`, or `429 Too Many Requests`.

**Fix:**
- **401**: Your API key is invalid, revoked, or copied with extra whitespace. Regenerate it and update your environment variable.
- **402 / billing error**: Your OpenAI, Gemini, or OpenRouter account needs billing credits or an active payment method.
- **429**: Wait a moment and retry, or switch to another configured provider.
