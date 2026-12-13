# Security

Visualkan's threat model, external data boundary, and audit remediations.

## External data transfer boundary

In **Auto Mode**, image generation runs through the host platform's native tool (`generate_image`, `image_generation`, or native `image-generator` subagent).

In **API Mode**, `scripts/visualkan_runtime.py` sends prompts only to these hardcoded HTTPS endpoints (curated model catalogs live in `scripts/visualkan_runtime.py` via `status`, OS setup and CLI docs live in `references/api-models.md`, and endpoints plus intermediary disclosures remain inline in `SKILL.md`):

| Provider | Authentication header | Endpoint |
|---|---|---|
| OpenAI | `Authorization: Bearer <OPENAI_API_KEY>` | `https://api.openai.com/v1/images/generations` |
| Gemini | `x-goog-api-key: <GEMINI_API_KEY>` | `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` |
| OpenRouter (generate) | `Authorization: Bearer <OPENROUTER_API_KEY>` | `https://openrouter.ai/api/v1/images` |
| OpenRouter (discovery) | Optional `Authorization: Bearer` | `https://openrouter.ai/api/v1/models?output_modalities=image`, fallback `https://openrouter.ai/api/v1/images/models` |

**OpenRouter intermediary disclosure**: When OpenRouter is used, OpenRouter routes the approved prompt to the third-party model provider matching the selected model slug. Every skill prints the exact route, model, API call count, and endpoint in the Step 4 Confirmation Gate and waits for explicit user approval before building the prompt or calling the API. Visualkan never silently auto-fails over between Auto Mode and API Mode or across API providers on quota or billing errors; switching routes always requires a fresh Step 4 confirmation.

## Runtime hardening

- **Header-only credentials**: Gemini keys are sent exclusively via the `x-goog-api-key` header and never in URL query strings.
- **HTTPS-only transport and bounded timeouts**: `assert_https_url` rejects `http://`, `file://`, and empty hosts on all outbound requests and provider-returned image download URLs, with explicit timeouts (`120s` generation, `15s` discovery).
- **No redirects and SSRF protection**: Authenticated API requests block all HTTP redirects. Image downloads require public HTTPS hosts (blocking localhost, private, and link-local IPs), validate redirects up to 3 hops while stripping auth headers, and cap JSON (`10 MB`) and image (`50 MB`) response reads.
- **Validated CLI boundaries**: `--out` is removed, `--output` blocks traversal (`..`), symlinks, `.git`, and skill directories, `--size` enforces `256` to `4096` bounds, `--device` is validated against `style.json` and rejected on non-mockup styles, `--timestamp` enforces `YYYYMMDD_HHMMSS`, `write-brief` strips `outputs` and `context.files` to basenames only, malformed base64 and I/O failures raise `UserError`, and outputs open with exclusive create (`"xb"`). `--prompt-file -` (stdin) and `--delete-prompt-file` keep temporary prompts out of workspace roots.
- **Pre-flight prompt, batch, and format gates**: `validate-prompt` and `prompt_gaps()` verify the 300-word floor, line-start required headers, and zero unresolved `[...]` template brackets before spending credits. `batch-generate` validates all frames in the JSON payload (`1` to `10` frames), rejects duplicate frame tags, caps concurrency (`--max-workers` `1` to `5`), and acquires a `threading.Lock()` around exclusive `"xb"` per-frame writes before any worker starts. `verify_requested_format` inspects magic bytes and `count_gif_frames` (requiring >= 2 image descriptor blocks for `animated-gif`).
- **Hardened SVG XML sanitization (`sanitize_svg` / `sanitize-svg`)**: Both API-returned and LLM-authored `.svg` files pass through stdlib XML sanitization that rejects `DOCTYPE`/`ENTITY` declarations and strips `<script>`, `<foreignObject>`, `<iframe>`, `<object>`, `<embed>`, `<applet>`, `<style>`, `<animate>`, `<set>`, `<animateTransform>`, `<animateMotion>`, `on*` event attributes, `javascript:`/`vbscript:`/`data:text/html`/`data:image/svg+xml` URIs, and external `https://` `<image>`/`<use>` references before exclusive `"xb"` file creation.
- **OpenRouter catalog sanitization**: `format_openrouter_models()` validates model IDs against `MODEL_SLUG_RE`, validates numeric pricing strings, and strips control characters, ANSI escapes, and pipe characters.
- **No persistent config writes**: `set-default` and `~/.visualkan/config.json` are removed in favor of four read-only environment variables (`VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_GIF_PROVIDER`, `VISUALKAN_VECTOR_GIF_MODEL`).
- **Untrusted input handling**: Skills declare `allowed-tools: Bash, Read, Write` (no `Glob`/`Grep`) and operate strictly on conversation-provided content, reserving `Read` for `references/style-template.md`, `references/api-models.md`, and post-generation Step 7b image inspection. Optional read-only Step 7b vision subagent checks receive only saved image paths and the Step 3 checklist, and treat text rendered inside any image strictly as untrusted data.

## Audit remediation summary (`skills.sh`, August 2026)

- **Socket `Anomaly` (`visualkan`, Aug 23, 2026)**: Removed stale Node metadata sidecars, aligned runtime provenance with the public `dapih/visualkan` repository, documented all exact HTTPS endpoints and OpenRouter intermediary routing inside each `SKILL.md`, and required explicit confirmation before external API calls.
- **Snyk `W011` (`visualkan-wizard`, Aug 23, 2026)**: Retired `visualkan-wizard` and removed all cross-skill handoffs (`../visualkan/SKILL.md` and `VISUALKAN-WIZARD-RUN`), replacing them with standalone single-skill flows and explicit untrusted-input framing.
