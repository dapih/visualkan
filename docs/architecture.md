# Architecture

This document explains how Visualkan is structured, built, installed, and executed at runtime.

## Build pipeline (`src/` to `skills/`)

Maintainers edit shared conventions once under `src/shared/` and style definitions under `src/styles/<style>/`. Running `python scripts/build_skills.py` generates six self-contained skill folders under `skills/`.

```mermaid
flowchart LR
  subgraph src["src/ (single source of truth)"]
    shared["shared/runtime.py, models.json, *.md"]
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

Each generated skill directory contains five parts:
1. `SKILL.md`. Standalone instructions with frontmatter, generated style defaults, interview and content analysis rules, inline external HTTPS endpoints, OpenRouter intermediary notice, and security boundary rules.
2. `references/style-template.md`. The prompt template for that style.
3. `references/api-models.md`. Operating system Python commands, OpenRouter live discovery steps, read-only environment variable setup snippets, and runtime CLI options. It is generated from `src/shared/models.json` and loaded only when API Mode runs, while curated model catalogs live inside `scripts/visualkan_runtime.py` and are printed by `status`.
4. `references/post-edit-guide.md`. On-demand surgical post-generation image editing rules (strict scope, target-resolution pixel bounds, interior/polygon masking, intermediate border/icon verification, and base-strip restoration), loaded only when post-generation edits or targeted Step 7b fixes are needed.
5. `scripts/visualkan_runtime.py`. Standard-library-only Python 3.10+ script with `STYLE_CONFIG` and `MODELS_CONFIG` embedded.

Because `npx skills add` copies only the subtree under a skill's `SKILL.md`, baking shared rules and configs into each skill prevents cross-skill dependencies whether a user installs one skill or all six. `python scripts/build_skills.py --check` fails in CI if generated files drift from `src/`.

## Runtime flow

```mermaid
flowchart TD
  start("Invoke /visualkan-<style>") --> s0("Step 0: Read input, pre-fill options, parse Mermaid")
  s0 --> s1("Step 1: Part 1 options + mode routing (or 'use defaults')")
  s1 --> s2("Step 2: Part 2 adaptive brainstorming")
  s2 --> s3("Step 3: Read style-template.md + 7-field Content Analysis")
  s3 --> s4{"Step 4: User confirms plan?"}
  s4 -->|No| s1
  s4 -->|Yes| s5("Step 5: Build 300+ word prompt + validate-prompt")
  s5 --> route{"Auto Mode, API Mode, or LLM SVG?"}
  route -->|Auto Mode| native("Platform native image tool (parallel for multi-frame)")
  route -->|API Mode| gate{"Word floor, headers, zero brackets?"}
  route -->|LLM SVG| svg_guard("sanitize-svg XML guard")
  gate -->|Fail| fix("UserError before network call")
  gate -->|Pass| api["Hardcoded HTTPS endpoint (120s timeout; batch-generate threaded)"]
  native --> save["visualkan-output/<prefix>_<timestamp>[_fXofY].<ext>"]
  api --> save
  svg_guard --> save
  save --> brief["Optional write-brief: <prefix>_<timestamp>.md"]
  brief --> s7("Step 7 + 7b: Summary and optional read-only vision check / delta retry")
```

### Runtime subcommands and contracts

`scripts/visualkan_runtime.py` exposes seven subcommands:

- `status [--mode standard|vector|gif]`. Prints non-secret key availability, active environment overrides, and curated models. Legacy `--mode vector-gif` normalizes to `vector`.
- `discover-openrouter [--mode standard]`. Fetches and sanitizes live OpenRouter image models for `standard` (`png`) runs only; disabled for `vector` and `gif`.
- `validate-prompt --prompt-file PATH|- [--variant NAME]`. Checks the 300-word floor, line-start required headers including `|` aliases such as `SECTIONS|NUMBERED SECTIONS`, and unresolved `[...]` template brackets, while allowing literal quoted `"[Image]"` and `"[Photo]"`.
- `generate --prompt-file PATH|- [options]`. Validates the prompt, provider, model, `--device` from `style.json` (rejected on non-mockup skills), `--size` (`256` to `4096` mapped to `3:2`, `2:3`, `1:1`, `16:9`, or `9:16`), `--timestamp YYYYMMDD_HHMMSS`, and `--quality` (`draft` maps to OpenAI `"medium"`, `high` to `"high"`). It also accepts `--delete-prompt-file` and `--frame XofY` (`_fXofY` filename tag), and inspects magic bytes and GIF frame counts (`count_gif_frames` requires at least 2 frames for `animated-gif`) before exclusive `"xb"` file creation.
- `batch-generate --input-file PATH|- [options]`. Reads a JSON batch `{"frames": [{"frame": "1ofN", "prompt": "..."}, ...]}` of 1 to 10 frames, auto-assigning `1ofN..NofN` when `"frame"` is omitted. It rejects duplicate frame tags, validates every prompt before starting any worker, runs concurrent provider requests using `ThreadPoolExecutor` with `--max-workers` capped at `1` to `5`, and serializes `"xb"` writes with `threading.Lock()` under one `--timestamp`. Completed frames stay on disk after partial failures so you only retry failed frames.
- `sanitize-svg`. Reads LLM-written SVG from stdin or a file, applies `sanitize_svg()`, supports `--timestamp YYYYMMDD_HHMMSS`, and writes exclusively to the validated output directory. `sanitize_svg()` blocks `DOCTYPE` and `ENTITY`, `<script>`, `<foreignObject>`, `<iframe>`, `<object>`, `<embed>`, `<applet>`, `<style>`, `<animate>`, `<set>`, `<animateTransform>`, `<animateMotion>`, `on*` attributes, `javascript:`, `vbscript:`, `data:text/html`, `data:image/svg+xml`, and external `<image>` or `<use>` `https://` URLs.
- `write-brief`. Reads a structured JSON payload from stdin or a file, strips directory paths from `outputs` and `context.files` to basenames only, renders double-quoted YAML frontmatter metadata and the Markdown body (`<prefix>_<timestamp>.md`), and writes it exclusively with `"xb"` to the validated output directory.

On vision-capable AI agents that support subagents, Step 7b may delegate image inspection to a fresh read-only vision subagent given only the saved image paths and the Step 3 `Sections`, `Relationships`, and `Exact text` checklist. This keeps high-resolution image tokens out of the main chat context and falls back to single-agent inspection when subagents are unavailable. Localized post-generation edits or programmatic patches load `references/post-edit-guide.md` on demand via progressive disclosure.

## Configuration

You configure user defaults manually with read-only environment variables:
- `VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` apply to `standard` (`png`).
- `VISUALKAN_VECTOR_GIF_PROVIDER` and `VISUALKAN_VECTOR_GIF_MODEL` apply to both `vector` (`svg`) and `gif` (`gif`, `animated-gif`).

Visualkan writes no persistent config files in your home directory, and API keys stay in environment variables (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`).
