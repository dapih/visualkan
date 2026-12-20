# API Mode Setup, Route Playbooks, and Runtime Guide

Curated providers, models, and active defaults live directly inside `scripts/visualkan_runtime.py`. Run `status --mode <standard|vector>` to inspect available keys, active overrides, and permitted models (`standard` for `png`, `vector` for `svg`).

OpenRouter dynamic model discovery is enabled for `standard` (`png`) runs only and is disabled for `vector` (`svg`) outputs.

## OS-aware Python commands and status check

- **macOS / Linux / WSL**: `python3 "<this skill's own directory>/scripts/visualkan_runtime.py" status --mode <standard|vector>`
- **Windows PowerShell**: `python "<this skill's own directory>/scripts/visualkan_runtime.py" status --mode <standard|vector>` (or `py -3 ...`; avoid broken Microsoft Store `python3` stubs)

## Model catalog, estimated costs, and strengths

> **ESTIMATE (as of 2026-12-20)**: Dollar ranges below are rough per-image 1K planning estimates. Always verify current provider pricing before running large batches.

| Provider | Model ID | Label | Modes | Max Refs | Est. Cost / 1K | Strengths | Trade-offs |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| OpenAI | `gpt-image-2.6-sunburst` | GPT Image 2.6 Sunburst | standard, vector | 16 | ~$0.04-0.12 (per token) | sharp text and structured layouts | slower at high quality |
| OpenAI | `gpt-image-2.6-flare` | GPT Image 2.6 Flare | standard, vector | 16 | ~$0.02-0.06 (per token) | fast drafts and quick iteration | less dense label precision |
| Gemini | `gemini-nano-banana-3` | Gemini Nano Banana 3 | standard, vector | 14 | ~$0.04-0.10 (per image) | strong reasoning and diagram fidelity | no quality tier flag |
| Gemini | `gemini-nano-banana-2.1` | Gemini Nano Banana 2.1 | standard | 14 | ~$0.02-0.05 (per image) | fast raster generation | png only, older text rendering |
| OpenRouter | `bytedance-seed/seedream-5-5` | Seedream 5.5 | standard | 10 | ~$0.02-0.04 (per image) | balanced editorial polish and cost | raster png only, no quality flag |
| OpenRouter | `black-forest-labs/flux-3-1-image` | FLUX 3.1 Image | standard | 10 | ~$0.01-0.05 (per image) | clean lighting and visual depth | low/high quality only, weaker tiny text |
| OpenRouter | `recraft/recraft-v4.1-flash-v2` | Recraft V4.1 Flash V2 | standard | 0 | ~$0.007 (per image) | fast flat graphic design | raster only, no quality flag |
| OpenRouter | `recraft/recraft-v4.1-vector` | Recraft V4.1 Vector | standard, vector | 1 | ~$0.08 (per image) | native clean SVG vector paths | avoid photorealistic textures |
| OpenRouter | `sourceful/riverflow-v2.6-pro` | Riverflow V2.6 Pro | standard | 10 | ~$0.13-0.17 (per image) | high-detail typography and composition | higher latency and cost, no quality flag |
| OpenRouter | `qwen/qwen-image-2.1-pro` | Qwen Image 2.1 Pro | standard | 10 | ~$0.04-0.05 (per image) | strong multilingual label rendering | raster png only, no quality flag |
| OpenRouter | `google/gemini-nano-banana-3` | Nano Banana 3 | standard, vector | 14 | ~$0.05-0.12 (per token) | strong reasoning via OpenRouter | longer timeout, no quality flag |
| OpenRouter | `openai/gpt-image-2.6-sunburst` | GPT Image 2.6 Sunburst | standard, vector | 16 | ~$0.05-0.14 (per token) | sharp text via OpenRouter | intermediary markup over direct API |
| OpenRouter | `microsoft/mai-image-2.7` | MAI-Image-2.7 | standard | 5 | ~$0.03-0.04 (per token) | clean enterprise diagram aesthetic | raster png only, no quality flag |

## Route and model resolution playbooks

Apply these rules before Step 4 Confirmation Gate whenever route or model edge cases arise. Never silently fall back across routes, providers, or models.

1. **Auto Mode to API Mode without keys or Python**: When a user on a harness with a built-in image tool explicitly requests API Mode, a provider, or a model, run `visualkan_runtime.py status --mode <mode>`. If Python 3.10+ is missing or no API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`) is set, never silently fall back to Auto Mode. Report the missing requirement, print the setup commands below (noting that permanent env vars require restarting the agent), and offer an explicit choice: pause to configure a key, or switch this run back to Auto Mode (noting any format/model limit). If a named provider's key is missing while another key is set, state which key is missing, list available routes, and wait.
2. **API-only harness with explicit Auto Mode request**: When a user requests Auto Mode on a harness without a built-in image tool (`generate_image`, `image_generation`, or an `image-generator` subagent), never silently run API Mode or fake an image with a script. Inform the user that Auto Mode requires a harness with a built-in image tool. Run `status --mode <mode>` and offer: confirm API Mode with an available provider (or show key setup), or opt into LLM-authored SVG via `sanitize-svg` on structured styles.
3. **Specific or older model requested in Auto Mode**: Built-in Auto Mode tools run the harness's latest built-in model and cannot pin specific or older models (such as `gemini-nano-banana-2.1`). Treat any explicit model request as an API Mode request and never silently substitute Auto Mode. Run `status --mode <mode>` and resolve in order:
   - If the model's direct provider key is set and valid for the active mode, propose that exact API route at Step 4.
   - Otherwise, if `OPENROUTER_API_KEY` is set, check OpenRouter's curated list in `status` (and run `discover-openrouter --mode standard` for unlisted `png` models). If found, disclose that the direct key is missing, disclose the OpenRouter intermediary and exact slug, and wait for explicit approval.
   - Otherwise, stop and explain why Auto Mode cannot pin that model and why API Mode could not resolve it, then offer: configure the needed key, pick a model on a configured provider, or opt into Auto Mode's built-in latest model.
4. **OpenRouter prefix normalization, typos, and non-existent models**: Validate every requested model against `status --mode <mode>` (and `discover-openrouter --mode standard` for unlisted OpenRouter `png` models) before Step 4:
   - **Unprefixed OpenRouter ID or label**: When OpenRouter is active and an unprefixed ID/label unambiguously matches one curated or discovered slug (for example, `gemini-nano-banana-3` -> `google/gemini-nano-banana-3`), normalize to the exact `provider/model` slug, state the normalization, and confirm at Step 4.
   - **Typos**: Never guess and spend credits. Report that the model was not found, show closest valid IDs from `status`, `discover-openrouter`, or runtime suggestions, and wait for confirmation.
   - **Non-existent or unsupported models**: Reject anything outside the curated list on `openai`, `gemini`, and OpenRouter `vector`. On OpenRouter `standard` (`png`), check `discover-openrouter --mode standard`; if absent from both lists, report unavailability, list closest valid options, and wait. If discovery is unreachable, warn the user before trying any unverified `provider/model` slug.

## OpenRouter live discovery (`standard` `png` only)

When the user selects OpenRouter for `png` output and asks for more models:

```bash
python3 "<this skill's own directory>/scripts/visualkan_runtime.py" discover-openrouter --mode standard
```
(On Windows PowerShell, use `python` or `py -3`.) Display `Model ID`, `Provider`, `Release Date`, and `Pricing`, let the user choose a slug, and print manual env-var commands below if they want to save it.

## Read-only environment variable setup

User defaults are read-only env vars managed manually outside the skill (`VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` for `png`; `VISUALKAN_VECTOR_PROVIDER` and `VISUALKAN_VECTOR_MODEL` for `svg`). Valid provider values are `openai`, `gemini`, `openrouter`:

### Windows PowerShell

```powershell
$env:VISUALKAN_STANDARD_PROVIDER = "<openai|gemini|openrouter>"
$env:VISUALKAN_STANDARD_MODEL = "<model-id>"
$env:VISUALKAN_VECTOR_PROVIDER = "<openai|gemini|openrouter>"
$env:VISUALKAN_VECTOR_MODEL = "<model-id>"
```

### macOS (`~/.zshrc`) / Linux (`~/.bashrc`)

```bash
export VISUALKAN_STANDARD_PROVIDER="<openai|gemini|openrouter>"
export VISUALKAN_STANDARD_MODEL="<model-id>"
export VISUALKAN_VECTOR_PROVIDER="<openai|gemini|openrouter>"
export VISUALKAN_VECTOR_MODEL="<model-id>"
```

## Runtime CLI subcommands and JSON schemas

- `--quality draft|standard|high`: Maps to `low`/`medium`/`high` on OpenAI and supported OpenRouter models (on `flux-3-1-image`, `standard` maps to `high`); ignored with a stderr note on models without quality tiers.
- `--frame XofY` / `--timestamp YYYYMMDD_HHMMSS` / `--prompt-file -` / `--delete-prompt-file [true|false]` / `--delete-input-file [true|false]`.
- `validate-prompt --prompt-file - [--variant NAME]`: Checks `>=300` words, required non-empty headers, and unresolved brackets.
- `--ref <path>` (repeatable up to model `Max Refs`): Passes validated local PNG/JPEG/WEBP reference images (`<=10 MB`, no traversal or symlinks) via OpenAI `POST /v1/images/edits` multipart, Gemini `inlineData`, or OpenRouter `input_references` (3 MB total cap on `riverflow-v2.6-pro`). Fails fast on unsupported models (`max_refs=0`).
- `batch-generate --input-file - --output "<dir>" --timestamp "<YYYYMMDD_HHMMSS>" [--max-workers N] [--ref <path> ...] [--anchor-first]`: Pre-validates all frames (max `10`) before calling APIs concurrently. `--anchor-first` (`png` only) generates Frame 1 first, then passes it as `--ref` to Frames `2..N`. Input schema: `{"frames": [{"frame": "1of3", "prompt": "..."}]}`.
- `sanitize-svg` subcommand: `--input-file - --output "<dir>" --prefix "<prefix>" [--timestamp "<YYYYMMDD_HHMMSS>"]`: Sanitizes standalone SVG XML with exclusive-create guards.
- `retheme-svg` subcommand: `--input-file <path|-> (--preset <editorial-slate|warm-studio|nordic-blueprint|high-contrast-mono> | --primary-color <#HEX> | --palette <json> | --profile-file <path>) [--mode light|dark] [--title TEXT] [--id-prefix PFX] [--output "<dir>"] [--prefix "<prefix>"] [--timestamp "<YYYYMMDD_HHMMSS>"]`: Zero-API SVG re-theming using safe inline `--vk-*` CSS vars, WCAG >=7:1 contrast derivation, accessible `role="img"`/`<title>`/ID prefixing, and mandatory `sanitize_svg()`.
- `write-brief --input-file - --output "<dir>" --prefix "<prefix>" --timestamp "<YYYYMMDD_HHMMSS>"`: Writes schema `"1"` Markdown brief with double-quoted YAML frontmatter, optional `options:` block, basename-only file list, secret redaction, and exclusive-create guards. Input JSON accepts `style`, `created_at`, `agent_harness`, `llm_model`, `route`, `provider`, `image_model`, `format`, `size`, `quality`, `draw_feel`, `density`, `frames`, `language`, `options`, `outputs`, `context` (`user_prompt`, `notes`, `files`), `parameters`, `spec`, `final_prompts`.
- `read-brief --input-file <path|-> [--style NAME] [--model ID] [--size WxH] [--format png|svg] [--language LANG] [--regenerate N]`: Parses schema `"0"` (legacy) or `"1"` briefs, rejects unknown schemas, validates overrides and `1 <= N <= len(final_prompts)`, and prints normalized JSON with `"untrusted_data": true`.
