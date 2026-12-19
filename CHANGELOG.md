# Changelog

| Version | Date | Summary |
|---|---|---|
| 0.1.7 | 2026-12-19 | Security/reliability hardening (P0-01 to P0-09), removal of GIF/animated-GIF output, env-var rename to VISUALKAN_VECTOR_*, DNS-pinned SSRF checks, bounded retries, CI pinning, and 80+ tests |
| 0.1.6 | 2026-12-16 | YAML frontmatter metadata in companion Markdown briefs and on-demand surgical post-edit guide |
| 0.1.5 | 2026-12-14 | 1-3 turn wizard interview, OpenRouter default switched to bytedance-seed/seedream-5-5, and transparent route/model resolution with Did-you-mean hints |
| 0.1.4 | 2026-12-13 | Concurrent multi-frame batch-generate, parallel Auto Mode multi-frame, partial-batch recovery, and optional read-only Step 7b vision QA |
| 0.1.3 | 2026-12-13 | Opt-in companion Markdown briefs, slim api-models guide, Auto-to-API switching, manual failure recovery, parameters reference, and terminology cleanup |
| 0.1.2 | 2026-12-13 | Split vector/gif modes, workflow reordering, progressive API model docs, per-style craft upgrades, runtime hardening, and evals |
| 0.1.1 | 2026-12-12 | Security hardening (Snyk W011/W013 fixes, SSRF/redirect/SVG guards) and mode-separated env var defaults |
| 0.1.0 | 2026-12-12 | Standalone style skills, integrated two-part interview flow, updated models, OpenRouter discovery, SVG/GIF support, and security hardening |

### v0.1.7

Stabilization and safety release closing P0 security, data-loss, and supply-chain defects, removing GIF/animated-GIF output (`png` and `svg` only), hardening HTTP/provider contracts, and expanding automated verification.

- **Removed GIF and animated GIF generation (`png` and `svg` only)**: Dropped `gif` mode from `src/shared/models.json`, dropped `gemini-nano-banana-2.1` from `vector` mode, removed `count_gif_frames` and GIF options across `runtime.py`, shared skill partials, `evals/evals.json`, `live_smoke.py`, and docs. Renamed `VISUALKAN_VECTOR_GIF_*` to `VISUALKAN_VECTOR_*` with a warn-only fallback in `v0.1.7` (scheduled for removal in `v0.1.8`).
- **Strict SVG allowlist and markup detection**: Switched `sanitize_svg` to strip UTF-8 BOM, block `<feImage>`, `<video>`, `<audio>`, `<canvas>`, `<handler>`, and `<listener>`, reject unsafe inline `style` and presentation `url(...)` values, and allow only `#id` fragments or `data:image/(png|jpeg|webp|gif);base64,` URIs across all URI attributes. Updated `detect_format` to strip leading XML comments up to 8 KB and updated `verify_requested_format` to reject SVG/HTML bytes and mismatched raster formats for `png`.
- **Output, boolean delete, and brief hardening**: Updated `validate_output_dir` to catch dangling symlinks via `is_symlink()`, check `.git` case-insensitively, and defer `mkdir` until right before writing. Added strict `_parse_bool_flag` (`true`/`1`/`false`/`0`/bare flag) and moved input-file deletion out of `finally:` so files delete only after command success. Hardened `format_brief_markdown` with dynamic backtick fences, inline code escaping, Windows drive-prefix stripping, plain code-span outputs (no Markdown links), neutralized raw HTML in notes/specs, and Unicode line-separator scrubbing.
- **HTTP, retry, SSRF, and provider contracts**: Added per-model `timeout_seconds` (`300s` for `riverflow-v2.6-pro` and `gemini-nano-banana-3`), bounded retries honoring `Retry-After` on `GET` (`429`/`502`/`503`/`504`) and unbilled `POST` `429` only, DNS-pinned HTTPS downloads rejecting non-global IPs and userinfo URLs, whitespace-stripped key checks, secret redaction in HTTP error snippets, explicit `UserError` for unknown providers, OpenAI `draft` mapped to `low`, OpenRouter `quality`/`size` forwarding, Gemini `--quality` ignore notice, unexpected-exception survival in `batch-generate`, calendar-validated timestamps, consistent `(idx, total)` frame tags, `--flag=value`/`--`/duplicate-flag handling, and `"free"` pricing labels.
- **Build, CI, manifests, and docs**: Aligned `.claude-plugin/marketplace.json` owner to `Davi Muammar` and synced `version` in `scripts/build_skills.py` alongside empty-dir detection, YAML scalar quoting, duplicate skill-name rejection, and strict CLI flag checks. Hardened `scripts/release_notes.py` (`removeprefix`, fenced `#` handling, non-empty plugin name check, `marketplace.json` version check, summary-table check, and `--check-main` tag ancestry check). Pinned GitHub Actions to 40-char SHAs, pinned `skills@1.11.0` and `pytest==9.1.1`, scoped `contents: write` strictly to `publish_release`, passed `${{ ... }}` via `env:`, added `ruff`/`mypy` checks and `live_smoke.py --dry-run` in CI, expanded `channel_smoke` to Ubuntu + Windows, and updated `README.md` and `docs/` (Gemini CLI scope, API billing vs consumer plans, `Pi` row, `~/.agents/skills/` guidance, `--quality`, and Snyk `W013`). Deleted stale `assets/readme/parameters-reference.jpg` and untracked `.vscode/settings.json`.

### v0.1.6

Double-quoted YAML frontmatter metadata in companion Markdown briefs and an on-demand surgical post-generation image editing guide across all six skills.

- **YAML frontmatter companion Markdown briefs**: Updated `format_brief_markdown()` in `src/shared/runtime.py` (with stdlib `_clean_yaml_scalar()` and `_yaml_double_quoted()`) to emit the 7 run metadata fields (`created_at`, `style`, `agent_harness`, `llm_model`, `route`, `provider`, `image_model`) as double-quoted YAML frontmatter while keeping `## Outputs`, `## Context input`, `## Parameters` (including `output`), `## Visual specification`, and `## Final image prompt(s)` in the Markdown body. Updated the no-Python Auto Mode fallback in `src/shared/generation_and_models.md` to match.
- **On-demand post-generation editing guide (`references/post-edit-guide.md`)**: Added `src/shared/post_edit_guide.md` and materialized it into all six skills via `scripts/build_skills.py` with progressive disclosure in Step 7b (`src/shared/generation_and_models.md`) and explicit `Read` boundary inclusion (`src/shared/security_boundary.md`), covering strict edit scope, target-resolution pixel bounds, interior/polygon masking, intermediate border/icon checks, and base-strip restoration.
- **Documentation and tests**: Synced `README.md`, `docs/` (`architecture`, `security`, `user-guide`, `parameters`, `faq`), and generated `references/api-models.md`; added YAML frontmatter escaping and progressive-disclosure integrity tests in `tests/test_runtime.py` and `tests/test_build_integrity.py` (43 passing checks).

### v0.1.5

Step-by-step 1 to 3 turn wizard interview, updated OpenRouter standard default model (`bytedance-seed/seedream-5-5`), and transparent route and model resolution with runtime `"Did you mean"` suggestions.

- **Step-by-step 1 to 3 turn wizard interview**: Updated `src/shared/interview_flow.md` so Part 1 and Part 2 ask only unanswered questions in 1 to 3 calm turns (at most 3 tabbed questions per turn, or 1 focused question at a time in plain text) with defaults listed first and conditional language/route prompts.
- **OpenRouter standard default model update**: Switched `modes.standard.openrouter.default` in `src/shared/models.json` from `microsoft/mai-image-2.7` to `bytedance-seed/seedream-5-5` and moved `microsoft/mai-image-2.7` to the end of the OpenRouter `standard` list.
- **Transparent route and model resolution**: Added `### Route and model resolution rules` in `src/shared/generation_and_models.md` covering Auto-to-API switches with missing keys or Python, explicit Auto Mode requests on API-only harnesses, older/specific model requests in Auto Mode (including OpenRouter live discovery with intermediary consent), and OpenRouter prefix normalization, typo handling, and non-existent model rejection with zero silent fallback.
- **Runtime model suggestions, docs, and verification**: Added stdlib `suggest_models()` and `"Did you mean"` hints in `validate_model_for_mode()` (`src/shared/runtime.py`), synced `README.md` and `docs/` (`user-guide`, `quick-start`, `faq`, `troubleshooting`, `installation`), added 2 eval cases in `evals/evals.json` (12 total), and expanded tests to 41 passing checks.

### v0.1.4

Concurrent multi-frame image generation in API Mode and Auto Mode, partial-batch failure preservation, and optional read-only Step 7b vision subagent checks.

- **Concurrent `batch-generate` runtime subcommand**: Added `batch-generate` and shared `_fetch_and_prepare_image` in `src/shared/runtime.py` using Python stdlib `ThreadPoolExecutor` (`--max-workers` bounded to `1..5`). Validates the JSON payload (`1..10` frames, auto-assigned `1ofN..NofN` frame tags when omitted), rejects duplicate frame tags, checks `prompt_gaps()` on every frame before any API call, locks path selection and exclusive `"xb"` file writes under `threading.Lock()` with one shared `--timestamp`, and preserves succeeded frames on disk when a subset fails.
- **Parallel Auto Mode `multi-frame` and partial-batch recovery**: Updated Step 6 in `src/shared/generation_and_models.md` so Auto Mode emits parallel native image calls for `multi-frame` runs when supported (with sequential fallback), API Mode routes `multi-frame` runs through `batch-generate --input-file -`, and partial `batch-generate` failures retry only the failed frame(s) under the shared `--timestamp`.
- **Optional read-only Step 7b vision subagent QA**: Updated Step 7b so subagent-capable vision harnesses may delegate post-generation image inspection to a fresh read-only subagent given only saved image path(s) and the Step 3 checklist (with untrusted-data framing and automatic single-agent fallback), keeping `allowed-tools: Bash, Read, Write` and zero cross-skill dependencies intact.
- **Documentation and behavioral tests**: Updated `README.md`, `docs/architecture.md`, `docs/security.md`, `docs/user-guide.md`, `docs/parameters.md`, `docs/troubleshooting.md`, `docs/faq.md`, and generated `references/api-models.md`; added 5 behavioral tests in `tests/test_runtime.py` and a `batch-generate` token check in `tests/test_build_integrity.py` (39 passing tests total).

### v0.1.3

Opt-in companion Markdown briefs, slimmed `api-models.md` reference, Auto-to-API route switching, manual quota/credit failure recovery, complete parameters reference, and documentation alignment.

- **Opt-in companion Markdown briefs and shared run timestamps**: Added an opt-in `Output` interview and Step 4 confirmation option (`image only` default, or `image + markdown brief`), `--timestamp YYYYMMDD_HHMMSS` on `generate` and `sanitize-svg` so multi-frame series and companion briefs share one timestamp, `write-brief` subcommand in `runtime.py` with basename-only path stripping and exclusive `"xb"` creation, and Option A progressive fallback in `SKILL.md` (runtime `write-brief` when Python is available, native `Write` in Auto Mode when Python is absent).
- **Slimmed `references/api-models.md`**: Removed duplicated curated model tables from `build_skills.py` so `visualkan_runtime.py status --mode <standard|vector|gif>` serves as the single runtime model listing while `api-models.md` keeps OS Python commands, OpenRouter discovery, env-var setup, and CLI capabilities.
- **Auto-to-API switching and manual failure recovery**: Added route, provider, model, and companion brief pre-fill cues in Step 0 and Step 1, and added manual failure recovery in Step 6 so quota, `402`, or `429` errors preserve the approved Content Analysis and prompt(s) and offer a re-confirmed route switch without silent auto-failover.
- **Documentation and parameters reference**: Added `docs/parameters.md`, standardized terminology across docs and skills on `agent harness` and `plain language`, constrained `VISUALKAN_*_PROVIDER` docs to `openai`, `gemini`, or `openrouter`, clarified output language as an interview option, aligned `README.md` and `docs/` (`quick-start`, `user-guide`, `installation`, `architecture`, `security`, `troubleshooting`, `faq`) with `v0.1.3` behavior, and expanded FAQ coverage for files, codebases, URLs, Auto-to-API switching, and quota recovery.

### v0.1.2

End-to-end runtime hardening, split vector and GIF routing, reordered workflow with progressive API docs, per-style craft upgrades, and expanded verification.

- **Split `vector` and `gif` model modes**: Separated `vector` (`svg`, OpenRouter default `recraft/recraft-v4.1-vector`) from `gif` (`gif`, `animated-gif`, OpenRouter default `google/gemini-nano-banana-3`) in `models.json` while keeping `VISUALKAN_VECTOR_GIF_*` environment variable compatibility and legacy `--mode vector-gif` mapping. Added stdlib `count_gif_frames` validation so `animated-gif` rejects single-frame static GIF responses.
- **Runtime CLI and security boundary hardening**: Added `--device` validation against `style.json` (`device_sizes`), `--size` bounds (`256` to `4096`) and nearest standard aspect-ratio mapping, line-start header matching with `|` aliases and unresolved template-bracket detection in `prompt_gaps`, hardened `sanitize_svg` (blocking `<style>`, `<animate>`, `<set>`, `data:image/svg+xml`, and external `<image>`/`<use>` URIs), 120s generation timeout, Gemini `imageConfig.aspectRatio` and safety block reporting, `--quality draft|standard|high` for OpenAI, `--frame XofY` output naming, `--prompt-file -` (stdin), `--delete-prompt-file`, `validate-prompt`, and `sanitize-svg` subcommands.
- **Workflow reordering and progressive disclosure**: Moved Confirmation Gate before prompt construction, generated `## Style defaults` and `references/api-models.md` from `style.json` and `models.json` in `build_skills.py` (cutting `SKILL.md` size by ~16% per skill), added `"use defaults"` fast-path, output text language control, OS-aware Windows Python guidance, opt-in LLM-authored SVG via `sanitize-svg`, and Step 7b optional visual check.
- **Per-style upgrades**: Added `theme` (`presentation`, `diagram`, `mockup`), `fidelity` (`wireframe`/`hi-fi`) and `user-flow` `multi-frame` (`mockup`), `simple` default density and `slide-deck` `multi-frame` (`presentation`), `layout` archetypes and `SECTIONS|NUMBERED SECTIONS` (`infographic`), Mermaid normalization (`%%`, `classDef`, `<br/>`), direction-based orientation pre-fill, and subtype cues (`diagram`), fixed `mindmap` hardcoded orientation and added `SUB-BRANCHES` required header check, and allowed spatial clustering in `whiteboard`.
- **Tests, evals, and smoke checks**: Expanded unit and build-integrity coverage to 32 passing tests, added a 10-case behavioral suite in `evals/evals.json`, and added an opt-in `scripts/live_smoke.py` contract checker.

### v0.1.1

Security hardening and configuration cleanup across all six standalone skills.

- **Read-only environment variable defaults (`W013` fix)**: Removed `set-default` and `~/.visualkan/config.json`. Replaced them with four user-managed, read-only environment variables: `VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_GIF_PROVIDER`, and `VISUALKAN_VECTOR_GIF_MODEL`.
- **Conversation-scoped skill inputs (`W011` Option 2A fix)**: Narrowed `allowed-tools` to `Bash, Read, Write` (removing `Glob` and `Grep`). Skills now operate strictly on content shared in conversation and reserve `Read` for their bundled `references/style-template.md`.
- **Explicit output path permission**: When no workspace is open, skills ask for the user's preferred output directory and permission before generating instead of writing automatically to `~/visualkan-output/`.
- **Runtime security hardening**:
  - Removed `--out` and hardened `--output` against traversal, symlinks, `.git`, and skill-directory writes, using exclusive file creation (`"xb"`).
  - Blocked HTTP redirects on authenticated API requests, enforced public-IP SSRF checks and redirect limits on image downloads, and capped JSON (`10 MB`) and image (`50 MB`) response sizes.
  - Added stdlib XML sanitization for `.svg` outputs (`<script>`, `<foreignObject>`, `on*` handlers, unsafe URIs, and `DOCTYPE`/`ENTITY` declarations).
  - Validated and sanitized OpenRouter discovery catalog fields (`id`, `provider`, `pricing`) and disclosed the fallback discovery URL `https://openrouter.ai/api/v1/images/models`.

### v0.1.0

Visualkan is rebuilt from the ground up as six standalone, style-based skills with zero cross-skill dependencies.

- **Standalone style skills**: Split into `visualkan-whiteboard`, `visualkan-infographic`, `visualkan-presentation`, `visualkan-diagram`, `visualkan-mindmap` (with `colorful` and `structured` variants), and `visualkan-mockup`. Every skill installs and runs independently.
- **Integrated two-part interview flow**: Retired `visualkan-wizard` and CLI-style slash flags. Each skill runs a deterministic Part 1 setup (output format, size/orientation, draw feel, density, frame mode, and style options) followed by an adaptive Part 2 brainstorming and clarification step before generation.
- **Updated model registries and Auto Mode**: Antigravity, Gemini CLI, and Codex / ChatGPT Desktop run in Auto Mode by default using the platform's native image tool with no API key or model list. API Mode supports selectable models for OpenAI (`gpt-image-2.6-sunburst`, `gpt-image-2.6-flare`), Gemini (`gemini-nano-banana-3`, `gemini-nano-banana-2.1`), and OpenRouter (`microsoft/mai-image-2.7` and 8 curated models).
- **OpenRouter discovery and saved defaults**: Standard image mode on OpenRouter supports live model discovery (`discover-openrouter`) showing provider, release date, and pricing.
- **Static Vector (SVG), GIF, and Animated GIF support**: Added a dedicated `vector-gif` model registry (`recraft/recraft-v4.1-vector` default on OpenRouter, hardcoded list with discovery disabled) and strict output format verification.
- **Security audit remediation**: Removed cross-skill handoffs, added untrusted-input framing and external-transfer disclosures, switched Gemini authentication to header-only (`x-goog-api-key`), enforced `https://`-only downloads and explicit HTTP timeouts, and sanitized output filename prefixes.
- **Dropped legacy items**: Removed `visualkan-wizard`, CLI slash-command flags, `controls.md`, `VISUALKAN-WIZARD-RUN`, xAI Grok, and Node CI helper scripts.
