[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · **Troubleshooting** · [FAQ](faq.md)

# Troubleshooting

Fixes for common installation, environment, and image generation errors.

## Installed skill does not appear in your agent harness

**Symptom:** You ran the installer, but `/visualkan-whiteboard` (or another style) is missing from your slash command list.

**Fix by agent harness:**
- **Codex CLI and ChatGPT Desktop**: Fully restart Codex after installation so it reloads `~/.codex/skills/`. Avoid installing the same skill into both `.codex/skills/` and `.agents/skills/`, because Codex lists duplicate entries.
- **Gemini CLI**: Run `/skills reload` inside your active session. If you installed at project scope and the skill stays hidden, make sure you marked the workspace folder as trusted in Gemini CLI.
- **Claude Code**: Global installs in `~/.claude/skills/` override project installs in `.claude/skills/`. Remove stale older copies from `~/.claude/skills/visualkan*` if an older version is shadowing a fresh project install.

## `python3` opens the Microsoft Store on Windows

**Symptom:** Running `python3 --version` opens the Microsoft Store app or prints `The file cannot be accessed by the system`.

**Fix:**
1. Download Python 3.10 or later from [python.org/downloads](https://www.python.org/downloads/).
2. Run the installer and check **Add python.exe to PATH**.
3. Open a new terminal window and run `python --version` (or `py -3 --version`) to verify.

## "No API image generation key found"

**Symptom:** API Mode exits with `No API image generation key found` even though you created a key.

**Cause:** The environment variable is not set in the shell session that started your agent harness.

**Fix:**
1. Verify whether your shell sees the variable:
   - Windows PowerShell: `echo $env:OPENAI_API_KEY` (or `GEMINI_API_KEY`, `OPENROUTER_API_KEY`)
   - macOS or Linux: `echo "$OPENAI_API_KEY"`
2. If empty, follow [Installation and configuration](installation.md#step-3-store-your-api-key-as-an-environment-variable).
3. Close and reopen your terminal and agent harness after saving a permanent variable.

## Provider returned PNG or single-frame GIF instead of SVG or animated GIF

**Symptom:** You requested `svg`, `gif`, or `animated-gif`, and Visualkan stopped with `Requested SVG output, but the provider returned "png" data instead` or rejected a 1-frame GIF for `animated-gif`.

**Cause:** The model returned a raster PNG payload or a static 1-frame GIF without animation frames, and Visualkan refuses to save a mislabeled or non-animated file.

**Fix:**
- For `svg` on OpenRouter, use the `vector` default `recraft/recraft-v4.1-vector`, or use the agent harness's LLM-authored SVG + `sanitize-svg` flow for structured styles (`diagram`, `structured` mindmap, `mockup` wireframes).
- For `gif` or `animated-gif` on OpenRouter, use the `gif` default `google/gemini-nano-banana-3` or `openai/gpt-image-2.6-sunburst` (do not set `VISUALKAN_VECTOR_GIF_MODEL` to `recraft/recraft-v4.1-vector` when running `gif` mode).
- If Auto Mode's native tool returns PNG/WebP, switch to API Mode or select `png`.

## OpenRouter model rejected in SVG or GIF mode

**Symptom:** Passing a custom or discovered OpenRouter model fails with `Dynamic discovery is disabled for this mode`.

**Fix:** Live OpenRouter discovery is disabled for `vector` (`svg`) and `gif` (`gif`, `animated-gif`) modes:
- `vector` (`svg`) permits `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, and `openai/gpt-image-2.6-sunburst`.
- `gif` (`gif`, `animated-gif`) permits `google/gemini-nano-banana-3` and `openai/gpt-image-2.6-sunburst`.

Pick a permitted model for the chosen mode or switch output format to `png` to use any OpenRouter image model.

## Prompt rejected by the quality gate (`validate-prompt`, `generate`, or `batch-generate`)

**Symptom:** `visualkan_runtime.py` rejects the prompt with `only X words`, `missing section: ...`, or unresolved template brackets.

**Cause:** The prompt is shorter than 300 words, missed a line-start required ALL-CAPS header from `references/style-template.md`, or left `[...]` template instructions unexpanded (literal quoted `"[Image]"` and `"[Photo]"` wireframe placeholders are allowed). `batch-generate` validates every frame prompt up front before spending any API credits.

**Fix:** Ask your agent harness to re-read `references/style-template.md` inside the installed skill folder, rebuild the failing prompt(s) with every required header at line start and all template brackets resolved, and verify with `validate-prompt` before generating.

## Invalid `--device`, `--size`, `--timestamp`, or batch parameter error

**Symptom:** `visualkan_runtime.py` rejects `--device`, `--size`, `--timestamp`, `--max-workers`, or a `batch-generate` JSON payload with a `UserError`.

**Cause:** `--device` is accepted only for `visualkan-mockup` (`mobile`, `desktop`, `tablet`) and rejected on all other styles, `--size` requires `WxH` integers between `256` and `4096`, `--timestamp` requires `YYYYMMDD_HHMMSS`, `--max-workers` requires an integer from `1` to `5`, and `batch-generate` accepts `1` to `10` frames with unique `frame` tags.

**Fix:** Omit `--device` on non-mockup styles, pick one of `mobile`, `tablet`, or `desktop` for mockups, keep both `--size` dimensions within `256` to `4096`, pass `--timestamp` in `YYYYMMDD_HHMMSS` format, keep `--max-workers` within `1` to `5`, and provide `1` to `10` unique frames in the `batch-generate` JSON payload.

## Gemini safety block or finishReason error

**Symptom:** Gemini generation stops with a `promptFeedback.blockReason` or `finishReason` error (such as `SAFETY`) instead of saving an empty file.

**Fix:** Rephrase sensitive terms or specimen copy in plain, neutral language and re-run the Confirmation Gate and `generate`.

## OpenRouter discovery fails or times out

**Symptom:** Running `discover-openrouter` exits with a timeout or network error.

**Fix:**
1. Verify your internet connection and check that `https://openrouter.ai/api/v1/models` is reachable from your network.
2. Check that `OPENROUTER_API_KEY` is valid if your proxy requires authentication.
3. If discovery remains unavailable, select one of the nine built-in curated OpenRouter models listed in the [User guide](user-guide.md#generation-modes-formats-and-models).

## Output directory prompt appears when no project is open

**Symptom:** Visualkan asks where to save images instead of saving automatically.

**Cause:** Your agent harness has no active project or workspace directory open, so Visualkan asks for your preference and permission before writing outside a workspace.

**Fix:** Open your project folder as the active workspace, or confirm `./visualkan-output/` or `~/visualkan-output/` when asked during the interview.

## Auto Mode quota limits or HTTP 401, 402, or 429 from a provider

**Symptom:** Auto Mode hits a subscription quota limit, or an API provider returns `401 Unauthorized`, `402 Payment Required`, or `429 Too Many Requests`.

**Fix:**
- **Auto Mode quota limit**: Confirm a manual switch to API Mode if Python 3.10+ and an API key are set. Visualkan keeps your approved Content Analysis and prompt(s) intact and retries only Step 6 after confirmation.
- **401**: Your API key is invalid, revoked, or copied with extra whitespace. Regenerate it and update your environment variable.
- **402 / billing error**: Your OpenAI, Gemini, or OpenRouter account needs billing credits or an active payment method, or confirm a manual switch to another configured provider (or Auto Mode).
- **429**: Wait a moment and retry, or confirm a manual switch to another configured provider (or Auto Mode). Visualkan never silently auto-switches routes and keeps your approved Content Analysis and prompt intact so you do not have to restart from Step 0. On partial `batch-generate` failures, completed frames remain saved on disk and only the failed frame(s) need retrying with the reported `--timestamp`.
