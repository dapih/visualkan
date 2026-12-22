[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · **Troubleshooting** · [FAQ](faq.md) · **EN** | [ID](id/troubleshooting.md)

# Troubleshooting

Use these fixes for common installation, environment, and image generation errors.

## Installed skill does not appear in your AI agent

**Symptom.** You ran the installer, but `/visualkan-whiteboard` or another style is missing from your slash command list.

**Fix by AI agent:**
- **Codex CLI and ChatGPT Desktop.** Restart Codex completely after installation so it reloads `~/.codex/skills/`. Avoid installing the same skill into both `.codex/skills/` and `.agents/skills/`, because Codex lists duplicate entries.
- **Gemini CLI.** Run `/skills reload` inside your active session. If you installed at project scope and the skill stays hidden, make sure you marked the workspace folder as trusted in Gemini CLI.
- **Claude Code.** Global installs in `~/.claude/skills/` override project installs in `.claude/skills/`. Remove stale copies from `~/.claude/skills/visualkan*` if an older version is overriding a fresh project install.

## `python3` opens the Microsoft Store on Windows

**Symptom.** Running `python3 --version` opens the Microsoft Store app or prints `The file cannot be accessed by the system`.

**Fix:**
1. Download Python 3.11 or later from [python.org/downloads](https://www.python.org/downloads/).
2. Run the installer and check **Add python.exe to PATH**.
3. Open a new terminal window and run `python --version` (or `py -3 --version`) to verify.

## "No API image generation key found"

**Symptom.** API Mode exits with `No API image generation key found` even though you created a key.

**Cause.** The environment variable is not set in the shell session that started your AI agent.

**Fix:**
1. Verify whether your shell sees the variable:
   - Windows PowerShell: `echo $env:OPENAI_API_KEY` (or `GEMINI_API_KEY`, `OPENROUTER_API_KEY`)
   - macOS or Linux: `echo "$OPENAI_API_KEY"`
2. If empty, follow [Installation and configuration](installation.md#step-3-store-your-api-key-as-an-environment-variable).
3. Close and reopen your terminal and AI agent after saving a permanent variable.

## Requested Auto Mode in Claude Code, Cursor, OpenCode, or Pi

**Symptom.** You asked for Auto Mode, and Visualkan paused instead of generating an image.

**Cause.** Those AI agents do not ship a built-in image generation tool. Auto Mode is available only in Antigravity, Codex CLI, and ChatGPT Desktop, and Visualkan refuses to fall back to paid API calls silently.

**Fix.** Confirm running the job in API Mode with a configured key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`), or choose LLM-authored SVG via `sanitize-svg` on `diagram`, `structured` mindmap, or `mockup` runs.

## Unrecognized model ID, typo, or missing OpenRouter prefix

**Symptom.** `visualkan_runtime.py` rejects a requested model with `"must use provider/model format"`, `"not in the curated ... list"`, or a `"Did you mean: ...?"` hint.

**Cause.** OpenRouter model IDs require a `provider/model` prefix (for example `google/gemini-nano-banana-3`, not `gemini-nano-banana-3`), or the model name contains a typo or does not exist.

**Fix.** Confirm the suggested `provider/model` slug, run `status --mode <standard|vector>` to view curated IDs, or run `discover-openrouter --mode standard` for unlisted OpenRouter `png` models.

## Provider returned wrong format instead of SVG or PNG

**Symptom.** You requested `svg` or `png`, and Visualkan stopped with `Requested SVG output, but the provider returned "png" data instead` or rejected SVG/HTML markup returned for a `png` request.

**Cause.** The model returned bytes that did not match the requested format, and Visualkan refuses to save a mislabeled file or write unsanitized SVG/HTML into a `.png` file.

**Fix:**
- For `svg` on OpenRouter, use the `vector` default `recraft/recraft-v4.1-vector`. For `diagram`, `structured` mindmap, and `mockup` wireframes, you can also let your AI agent write SVG and pass it through `sanitize-svg`.
- If Auto Mode's built-in tool returns PNG or WebP, switch to API Mode or select `png`.

## OpenRouter model rejected in SVG (`vector`) mode

**Symptom.** Passing a custom or discovered OpenRouter model fails with `Dynamic discovery is disabled for this mode`.

**Fix.** Live OpenRouter discovery is disabled for `vector` (`svg`) mode, which permits:
- `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, and `openai/gpt-image-2.6-sunburst`.

Pick a permitted model for `vector` mode or switch output format to `png` to use any OpenRouter image model.

## Prompt rejected by the quality gate (`validate-prompt`, `generate`, or `batch-generate`)

**Symptom.** `visualkan_runtime.py` rejects the prompt with `only X words`, `missing section: ...`, or unresolved template brackets.

**Cause.** The prompt is shorter than 300 words, missed a line-start required ALL-CAPS header from `references/style-template.md`, or left `[...]` template instructions unexpanded. Literal quoted `"[Image]"` and `"[Photo]"` wireframe placeholders are allowed, and `batch-generate` validates every frame prompt before spending any API credits.

**Fix.** Ask your AI agent to re-read `references/style-template.md` inside the installed skill folder, rebuild the failing prompts with every required header at line start and all template brackets resolved, and verify with `validate-prompt` before generating.

## `--ref` or `--anchor-first` rejected

**Symptom.** `visualkan_runtime.py` exits with `does not support --ref`, `accepts at most N reference image(s)`, `exceeds Riverflow body cap`, or `--anchor-first requires --output-format png`.

**Fix.** Check `Max Refs` in `references/api-models.md` (`recraft/recraft-v4.1-flash-v2` has `max_refs: 0`), keep reference images as non-symlinked PNG/JPEG/WEBP files (`<=10 MB`, `3 MB` total on `sourceful/riverflow-v2.6-pro`), and use `--output-format png` with `--anchor-first`. Visualkan never silently drops `--ref` or switches models.

## Invalid `--device`, `--size`, `--timestamp`, or batch parameter error

**Symptom.** `visualkan_runtime.py` rejects `--device`, `--size`, `--timestamp`, `--max-workers`, or a `batch-generate` JSON payload with a `UserError`.

**Cause.** `--device` is accepted only for `visualkan-mockup` (`mobile`, `tablet`, `tablet-landscape`, `desktop`) and rejected on all other styles. `--size` requires `WxH` integers between `256` and `4096`, `--timestamp` requires `YYYYMMDD_HHMMSS`, `--max-workers` requires an integer from `1` to `5`, and `batch-generate` accepts `1` to `10` frames with unique `frame` tags.

**Fix.** Omit `--device` on non-mockup styles, pick `mobile`, `tablet`, `tablet-landscape`, or `desktop` for mockups, and keep both `--size` dimensions within `256` to `4096`. Pass `--timestamp` in `YYYYMMDD_HHMMSS` format, keep `--max-workers` within `1` to `5`, and provide `1` to `10` unique frames in the `batch-generate` JSON payload.

## Gemini safety block or finishReason error

**Symptom.** Gemini generation stops with a `promptFeedback.blockReason` or `finishReason` error, such as `SAFETY`, instead of saving an empty file.

**Fix.** Rephrase sensitive terms or specimen copy in plain, neutral language and re-run the Confirmation Gate and `generate`.

## OpenRouter discovery fails or times out

**Symptom.** Running `discover-openrouter` exits with a timeout or network error.

**Fix:**
1. Verify your internet connection and check that `https://openrouter.ai/api/v1/models` is reachable from your network.
2. Check that `OPENROUTER_API_KEY` is valid if your proxy requires authentication.
3. If discovery remains unavailable, select one of the nine built-in curated OpenRouter models listed in the [User guide](user-guide.md#generation-modes-formats-and-models).

## Output directory prompt appears when no project is open

**Symptom.** Visualkan asks where to save images instead of saving automatically.

**Cause.** Your AI agent has no active project or workspace directory open, so Visualkan asks for your preference and permission before writing outside a workspace.

**Fix.** Open your project folder as the active workspace, or confirm `./visualkan-output/` or `~/visualkan-output/` when asked during the interview.

## Auto Mode quota limits or HTTP 401, 402, or 429 from a provider

**Symptom.** Auto Mode hits a subscription quota limit, or an API provider returns `401 Unauthorized`, `402 Payment Required`, or `429 Too Many Requests`.

**Fix:**
- **Auto Mode quota limit.** Confirm a manual switch to API Mode if Python 3.11 or later and an API key are set. Visualkan keeps your approved Content Analysis and prompts intact and retries only Step 6 after confirmation.
- **401.** Your API key is invalid, revoked, or copied with extra whitespace. Regenerate it and update your environment variable.
- **402 and billing errors.** Your OpenAI, Gemini, or OpenRouter account needs billing credits or an active payment method, or confirm a manual switch to another configured provider or Auto Mode.
- **429.** Wait a moment and retry, or confirm a manual switch to another configured provider or Auto Mode. Visualkan never silently auto-switches routes and keeps your approved Content Analysis and prompt intact so you do not have to restart from Step 0. On partial `batch-generate` failures, completed frames remain on disk and only the failed frames need retrying with the reported `--timestamp`.
