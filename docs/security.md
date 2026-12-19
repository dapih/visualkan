# Security

This document covers Visualkan's threat model, external data boundary, and audit remediations.

## External data transfer boundary

In Auto Mode, image generation runs through the AI agent's built-in tool (`generate_image`, `image_generation`, or `image-generator`).

In API Mode, `scripts/visualkan_runtime.py` sends prompts only to the hardcoded HTTPS endpoints below. Curated model catalogs live in `scripts/visualkan_runtime.py` (`status`), operating system setup and CLI docs live in `references/api-models.md`, and endpoints and intermediary disclosures remain inline in `SKILL.md`.

| Provider | Authentication header | Endpoint |
|---|---|---|
| OpenAI | `Authorization: Bearer <OPENAI_API_KEY>` | `https://api.openai.com/v1/images/generations` |
| Gemini | `x-goog-api-key: <GEMINI_API_KEY>` | `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` |
| OpenRouter (generate) | `Authorization: Bearer <OPENROUTER_API_KEY>` | `https://openrouter.ai/api/v1/images` |
| OpenRouter (discovery) | Optional `Authorization: Bearer` | `https://openrouter.ai/api/v1/models?output_modalities=image`, fallback `https://openrouter.ai/api/v1/images/models` |

**OpenRouter intermediary disclosure.** When you use OpenRouter, it routes your approved prompt to the third-party model provider matching the selected model slug. Every skill prints the exact route, model, API call count, and endpoint in the Step 4 Confirmation Gate and waits for your approval before building the prompt or calling the API. Visualkan never switches automatically between Auto Mode and API Mode or across API providers on quota or billing errors; switching routes always requires a fresh Step 4 confirmation.

## Runtime hardening

- **Header-only credentials.** Gemini keys are sent solely in the `x-goog-api-key` header and never in URL query strings.
- **HTTPS-only transport, bounded timeouts, and secret redaction.** `assert_https_url` rejects `http://`, `file://`, empty hosts, and embedded userinfo credentials on all outbound requests and provider-returned image download URLs. Outbound calls enforce per-model timeouts (`120s` default, `300s` for `riverflow-v2.6-pro` and `gemini-nano-banana-3`) and `15s` for discovery. Bounded retries honor `Retry-After` on `GET` (`429`, `502`, `503`, `504`) and unbilled `POST` `429` only. HTTP error snippets scrub active API keys and `sk-`/`AIza`/`Bearer` token patterns before printing.
- **No redirects and DNS-pinned SSRF protection.** Authenticated API requests block all HTTP redirects. Image downloads require global public HTTPS IPs (rejecting private, loopback, link-local, CGNAT, and IPv4-mapped IPv6 addresses), pin TCP connections directly to the validated IP while preserving TLS SNI/certificate verification, validate redirects up to 3 hops while stripping auth headers, and cap reads at `10 MB` for JSON and `50 MB` for images.
- **Validated CLI boundaries.** `--out` is removed, and `--output` blocks traversal (`..`), dangling or live symlinks (`lstat`), case-insensitive `.git`, and skill directories, deferring directory creation until right before writing. `--size` enforces ASCII `256` to `4096` bounds, `--device` validates against `style.json`, `--frame` enforces `1 <= X <= Y`, and `--timestamp` validates calendar dates in `YYYYMMDD_HHMMSS`. `--delete-prompt-file` and `--delete-input-file` parse booleans strictly and delete only after command success. `write-brief` strips paths and Windows drive prefixes to basenames only, uses dynamic backtick fences, renders outputs as plain code spans (no clickable links), neutralizes raw HTML in notes/specs, emits double-quoted YAML frontmatter scalars, and writes exclusively with `"xb"`.
- **Pre-flight prompt, batch, and format gates.** `validate-prompt` and `prompt_gaps()` verify the 300-word floor, line-start required headers, and zero unresolved `[...]` template brackets before spending credits. `batch-generate` validates 1 to 10 frames, rejects duplicate `(idx, total)` tags and mixed totals, caps concurrency (`--max-workers` from `1` to `5`), catches worker exceptions so succeeded frames always report and stay on disk, and acquires a `threading.Lock()` around exclusive `"xb"` writes. `verify_requested_format` inspects magic bytes and markup headers (stripping leading XML comments up to 8 KB) and refuses to save SVG/HTML bytes as `.png` or mismatched formats.
- **Hardened SVG XML allowlist sanitization (`sanitize_svg` / `sanitize-svg`).** Both API-returned and LLM-written `.svg` files pass through standard-library XML sanitization before exclusive `"xb"` creation. It strips UTF-8 BOM, rejects `DOCTYPE` and `ENTITY` declarations, blocks `<script>`, `<foreignObject>`, `<iframe>`, `<object>`, `<embed>`, `<applet>`, `<style>`, `<animate>`, `<set>`, `<animateTransform>`, `<animateMotion>`, `<feImage>`, `<video>`, `<audio>`, `<canvas>`, `<handler>`, and `<listener>`, strips `on*` event attributes, unsafe inline `style` and presentation `url(...)` values, and allows only local `#id` fragments or `data:image/(png|jpeg|webp|gif);base64,` URIs on all URI attributes.
- **OpenRouter catalog sanitization.** `format_openrouter_models()` validates model IDs against `MODEL_SLUG_RE`, validates numeric pricing strings (labeling zero pricing as `"free"`), and strips control characters, ANSI escapes, and pipe characters.
- **No persistent config writes.** `set-default` and `~/.visualkan/config.json` are removed in favor of four read-only environment variables: `VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_PROVIDER`, and `VISUALKAN_VECTOR_MODEL` (legacy `VISUALKAN_VECTOR_GIF_*` deprecated in `v0.1.7`, removed in `v0.1.8`).
- **Untrusted input handling.** Skills declare `allowed-tools: Bash, Read, Write` with no `Glob` or `Grep` and run only on content shared in chat. `Read` is reserved for `references/style-template.md`, `references/api-models.md`, `references/post-edit-guide.md`, and post-generation Step 7b image inspection. Optional read-only Step 7b vision subagent checks receive only saved image paths and the Step 3 checklist, treating text rendered inside any image as untrusted data, and localized post-generation edits write only inside the Step 4 approved output directory.

## Audit remediation summary (`skills.sh`, August 2026)

- **Socket `Anomaly` (`visualkan`, August 23, 2026).** Removed stale Node metadata sidecars, aligned runtime provenance with the public `dapih/visualkan` repository, documented all exact HTTPS endpoints and OpenRouter intermediary routing inside each `SKILL.md`, and required explicit confirmation before external API calls.
- **Snyk `W011` (`visualkan-wizard`, August 23, 2026).** Retired `visualkan-wizard` and removed all cross-skill handoffs (`../visualkan/SKILL.md` and `VISUALKAN-WIZARD-RUN`), replacing them with standalone single-skill flows and explicit untrusted-input framing.
- **Snyk `W013` (`set-default`, August 2026).** Removed `set-default` and persistent `~/.visualkan/config.json` writes in favor of read-only user-managed environment variables (`VISUALKAN_STANDARD_*`, `VISUALKAN_VECTOR_*`).
