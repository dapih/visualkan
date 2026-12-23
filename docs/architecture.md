[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md)

# Architecture

This document explains how Visualkan is structured, built, installed, and executed at runtime.

## Build pipeline (`src/` to `skills/`)

Maintainers edit shared conventions once under `src/shared/` (including modular Python runtime files under `src/shared/runtime_src/`) and style definitions under `src/styles/<style>/`. Running `python scripts/build_skills.py` assembles `src/shared/runtime.py` and generates six self-contained skill folders under `skills/`.

```mermaid
flowchart LR
  subgraph src["src/ (single source of truth)"]
    shared["shared/runtime_src/*.py, models.json, *.md"]
    styles["styles/<style>/style.json, intro.md, template.md"]
  end
  build["scripts/build_skills.py"]
  subgraph out["skills/ (committed standalone packages)"]
    s1["visualkan-whiteboard/"]
    s2["visualkan-infographic/"]
    s3["visualkan-presentation/"]
    s4["visualkan-diagram/"]
    s5["visualkan-mindmap/"]
    s6["visualkan-mockup/"]
  end
  shared --> build
  styles --> build
  build --> out
```

Each generated skill directory contains seven parts (plus optional style-specific `references/layouts/` and `references/styles/` sheets for `visualkan-infographic`):
1. `SKILL.md`. Slimmed standalone instructions (`<=5,000` est. token CI ceiling) with frontmatter, generated style defaults, two-speed interview and content analysis rules, inline external HTTPS endpoints, OpenRouter intermediary notice, and security boundary rules.
2. `agents/openai.yaml`. Metadata for agent registries with `policy: allow_implicit_invocation: false`.
3. `references/style-template.md`. The prompt template for that style.
4. `references/api-models.md`. Operating system Python commands, the auto-generated `ESTIMATE` model catalog (costs/strengths from `src/shared/models.json` schema v2), the 4 detailed route/model resolution playbooks, OpenRouter live discovery steps, read-only environment variable setup snippets, and CLI/JSON schemas (`batch-generate`, `sanitize-svg`, `retheme-svg`, `write-brief`, `read-brief`).
5. `references/post-edit-guide.md`. On-demand surgical post-generation editing guide v2 (strict scope, pixel bounds, polygon masking, SVG XML edits + `sanitize-svg`, zero-API `retheme-svg`, 6 targeted model-edit micro-prompts, and optional `PROMPTS.md` rejection log).
6. `references/themes/*.md`. Four curated WCAG >=7:1 theme presets (`editorial-slate`, `warm-studio`, `nordic-blueprint`, `high-contrast-mono`) loaded lazily on demand.
7. `scripts/visualkan_runtime.py`. Standard-library-only Python 3.11+ script with `STYLE_CONFIG`, `MODELS_CONFIG` (schema v2), and `THEME_PRESETS` embedded.

Because `npx skills add` copies only the subtree under a skill's `SKILL.md`, baking shared rules and configs into each skill prevents cross-skill dependencies whether a user installs one skill or all six. `python scripts/build_skills.py --check` fails in CI if generated files drift from `src/`.

## Runtime flow

```mermaid
flowchart TD
  start("Invoke /visualkan-<style>") --> s0("Step 0: Read input, pre-fill options, parse Mermaid")
  s0 -->|"Brief rerun (read-brief)"| s4{"Step 4: User confirms plan?"}
  s0 -->|"New topic / Mermaid"| s1("Step 1: Part 1 options + mode routing")
  s1 -->|"Fast Lane ('use defaults')"| s3("Step 3: Read style-template.md + 7-field Content Analysis")
  s1 -->|"Normal / Deep Lane"| s2("Step 2: Part 2 adaptive brainstorming")
  s2 -->|"Below density floor: ask facts / lower density"| s2
  s2 -->|"Declined & <3 real sections"| stop_thin("Stop (no invented claims)")
  s2 -->|"Density met or textbook opt-in"| s3
  s3 --> s4
  s4 -->|No / revise| s1
  s4 -->|"plan_only approved"| stop_plan("Stop (plan only)")
  s4 -->|Yes| s5("Step 5: Build 300+ word prompt + validate-prompt")
  s5 --> route{"Auto Mode, API Mode, or LLM SVG?"}
  route -->|Auto Mode| native("Platform native image tool (parallel for multi-frame)")
  route -->|API Mode| gate{"Word floor, headers, zero brackets?"}
  route -->|LLM SVG| svg_guard("sanitize-svg XML guard")
  gate -->|Fail| fix("UserError before network call")
  gate -->|Pass| api["Hardcoded HTTPS endpoint (per-model timeout; batch-generate threaded)"]
  api -->|"Failure: no silent fallback"| recover("Inspect status, re-approve")
  recover --> s4
  native --> save["visualkan-output/<prefix>_<timestamp>[_fXofY].<ext>"]
  api --> save
  svg_guard --> save
  save --> brief["Optional write-brief: <prefix>_<timestamp>.md"]
  brief --> s7("Step 7a + 7b: Delivery summary and optional read-only vision check")
  s7 -->|"Single-frame retry (--frame XofY)"| route
  s7 -->|"Localized edit (round < 2)"| patch("Post-edit patch + erased-canvas check")
  patch -->|"Zoomed crop QA"| s7
  patch -->|"2-round stop-loss"| stop_edit("Stop and ask user")
  s7 --> done("COMPLETE / PARTIAL / BLOCKED")
```

### Runtime subcommands and contracts

`scripts/visualkan_runtime.py` exposes nine subcommands:

- `status [--mode standard|vector]`. Prints non-secret key availability, active environment overrides, and curated models from `models.json` schema v2. Legacy `--mode vector-gif` was removed in `v0.1.8`.
- `discover-openrouter [--mode standard]`. Fetches and sanitizes live OpenRouter image models for `standard` (`png`) runs only; disabled for `vector`.
- `validate-prompt --prompt-file PATH|- [--variant NAME]`. Checks the 300-word floor, line-start non-empty required headers (including `|` aliases such as `SECTIONS|NUMBERED SECTIONS` and `CANVAS|BACKGROUND`), and unresolved `[...]` template brackets while allowing literal quoted `"[Image]"` and `"[Photo]"`.
- `generate --prompt-file PATH|- [options]`. Validates the prompt, provider, model, `--device` from `style.json` (rejected on non-mockup skills), `--size` (`256` to `4096` mapped to `3:2`, `2:3`, `1:1`, `16:9`, or `9:16`), `--timestamp YYYYMMDD_HHMMSS` (calendar-validated), and `--quality` (`draft`, `standard`, `high`; OpenAI maps `draft` to `"low"`, `standard` to `"medium"`, `high` to `"high"`; OpenRouter maps via per-model `quality_tiers`, mapping `standard` to `"high"` on `black-forest-labs/flux-3-1-image` with a stderr note and omitting `quality` on models without tiers; ignored with a stderr note on Gemini). Accepts repeatable `--ref <path>` (non-symlinked PNG/JPEG/WEBP, `<=10 MB`, `3 MB` total cap on `sourceful/riverflow-v2.6-pro`), sending OpenAI requests via multipart `POST https://api.openai.com/v1/images/edits`, Gemini via `inlineData`, and OpenRouter via `input_references`, and failing fast when `supports_ref` is `false` or count exceeds `max_refs`. Accepts strict `--delete-prompt-file [true|false]` (deletes only on success) and `--frame XofY` (`1 <= X <= Y`), inspects magic bytes and markup headers (up to 8 KB, stripping leading XML comments), rejects SVG/HTML bytes for `png`, and writes exclusively with `"xb"`.
- `batch-generate --input-file PATH|- [options]`. Reads a JSON batch `{"frames": [{"frame": "1ofN", "prompt": "..."}, ...]}` of 1 to 10 frames, auto-assigning `1ofN..NofN` when `"frame"` is omitted. It rejects duplicate `(idx, total)` frame tags and mixed totals, validates every prompt before starting any worker, runs concurrent provider requests using `ThreadPoolExecutor` with `--max-workers` capped at `1` to `5`, catches worker exceptions so succeeded frames always print and stay on disk, and serializes `"xb"` writes with `threading.Lock()` under one `--timestamp`. Explicit `--ref <path>` applies to all frames. Opt-in `--anchor-first` (`png` only) generates and saves Frame 1 first under the shared `--timestamp`, then passes Frame 1 as `--ref` to Frames `2..N` concurrently while keeping partial-failure recovery intact.
- `sanitize-svg`. Reads LLM-written SVG from stdin or a file, applies strict allowlist `sanitize_svg()`, supports `--timestamp YYYYMMDD_HHMMSS` and strict `--delete-input-file [true|false]`, and writes exclusively to the validated output directory. `sanitize_svg()` strips UTF-8 BOM, rejects `DOCTYPE` and `ENTITY`, blocks `<script>`, `<foreignObject>`, `<iframe>`, `<object>`, `<embed>`, `<applet>`, `<style>`, `<animate>`, `<set>`, `<animateTransform>`, `<animateMotion>`, `<feImage>`, `<video>`, `<audio>`, `<canvas>`, `<handler>`, `<listener>`, `on*` attributes, unsafe inline `style` and presentation `url(...)` values, and any URI outside `#id` or `data:image/(png|jpeg|webp|gif);base64,`.
- `retheme-svg --input-file PATH|- (--preset NAME | --primary-color #HEX | --palette JSON | --profile-file PATH) [--mode light|dark] [--title TEXT] [--id-prefix PFX]`. Zero-API SVG re-theming using safe inline `--vk-*` CSS vars, WCAG 2.1 `>=7:1` 1-color derivation, `role="img"`/`<title>`/ID prefixing, mandatory `sanitize_svg()`, and exclusive `"xb"` writes.
- `write-brief`. Reads a structured JSON payload from stdin or a file, strips directory paths and Windows drive prefixes to basenames only, scrubs secrets via `_redact_secrets()`, renders schema `"1"` double-quoted YAML frontmatter (with optional `options:` block), dynamic backtick fences, code-span outputs (no Markdown links), neutralized HTML in notes/specs, and writes it exclusively with `"xb"` to the validated output directory.
- `read-brief --input-file PATH|- [--style NAME] [--model ID] [--size WxH] [--format png|svg] [--language LANG] [--regenerate N]`. Parses legacy schema `"0"` and schema `"1"` companion Markdown briefs (rejecting unknown schemas), validates overrides and `1 <= N <= len(final_prompts)`, and returns normalized JSON marked `"untrusted_data": true`.

On vision-capable AI agents that support subagents, Step 7b may delegate image inspection to a fresh read-only vision subagent given only the saved image paths and the Step 3 `Sections`, `Relationships`, and `Exact text` checklist. This keeps high-resolution image tokens out of the main chat context and falls back to single-agent inspection when subagents are unavailable. Localized post-generation edits or programmatic patches load `references/post-edit-guide.md` on demand via progressive disclosure.

## Configuration

You configure user defaults manually with read-only environment variables:
- `VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` apply to `standard` (`png`).
- `VISUALKAN_VECTOR_PROVIDER` and `VISUALKAN_VECTOR_MODEL` apply to `vector` (`svg`). Legacy `VISUALKAN_VECTOR_GIF_*` variables were removed in `v0.1.8`.

Visualkan writes no persistent config files in your home directory, and API keys stay in environment variables (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`).
