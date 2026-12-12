# Security

Visualkan's threat model, external data boundary, and audit remediations.

## External data transfer boundary

In **Auto Mode**, image generation runs through the host platform's native tool (`generate_image` or `image_generation`).

In **API Mode**, `scripts/visualkan_runtime.py` sends prompts only to these hardcoded HTTPS endpoints:

| Provider | Authentication header | Endpoint |
|---|---|---|
| OpenAI | `Authorization: Bearer <OPENAI_API_KEY>` | `https://api.openai.com/v1/images/generations` |
| Gemini | `x-goog-api-key: <GEMINI_API_KEY>` | `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` |
| OpenRouter (generate) | `Authorization: Bearer <OPENROUTER_API_KEY>` | `https://openrouter.ai/api/v1/images` |
| OpenRouter (discovery) | Optional `Authorization: Bearer` | `https://openrouter.ai/api/v1/models?output_modalities=image`, fallback `https://openrouter.ai/api/v1/images/models` |

**OpenRouter intermediary disclosure**: When OpenRouter is used, OpenRouter routes the approved prompt to the third-party model provider matching the selected model slug. Every skill prints the exact route, model, and endpoint in the Step 5 confirmation block and waits for explicit user approval before calling the API.

## Runtime hardening

- **Header-only credentials**: Gemini keys are sent exclusively via the `x-goog-api-key` header and never in URL query strings.
- **HTTPS-only transport**: `assert_https_url` rejects `http://`, `file://`, and empty hosts on all outbound requests and provider-returned image download URLs.
- **No redirects and SSRF protection**: Authenticated API requests block all HTTP redirects. Image downloads require public HTTPS hosts (blocking localhost, private, and link-local IPs), validate redirects up to 3 hops while stripping auth headers, and cap JSON (`10 MB`) and image (`50 MB`) response reads.
- **Hardened output paths and exclusive writes**: `--out` is removed, `--output` blocks traversal (`..`), symlinks, `.git`, and skill directories, and images open with exclusive create (`"xb"`).
- **SVG XML sanitization**: `.svg` outputs reject `DOCTYPE`/`ENTITY` declarations and strip `<script>`, `<foreignObject>`, `<iframe>`, `<object>`, `<embed>`, `<applet>`, `on*` attributes, and `javascript:`/`vbscript:`/`data:text/html` URIs before saving.
- **OpenRouter catalog sanitization**: `format_openrouter_models()` validates model IDs against `MODEL_SLUG_RE`, validates numeric pricing strings, and strips control characters, ANSI escapes, and pipe characters.
- **No persistent config writes**: `set-default` and `~/.visualkan/config.json` are removed in favor of four read-only environment variables.
- **Untrusted input handling**: Skills declare `allowed-tools: Bash, Read, Write` (no `Glob`/`Grep`) and operate strictly on conversation-provided content, reserving `Read` for `references/style-template.md`.

## Audit remediation summary (`skills.sh`, August 2026)

- **Socket `Anomaly` (`visualkan`, Aug 23, 2026)**: Removed stale Node metadata sidecars, aligned runtime provenance with the public `dapih/visualkan` repository, documented all exact HTTPS endpoints and OpenRouter intermediary routing inside each `SKILL.md`, and required explicit confirmation before external API calls.
- **Snyk `W011` (`visualkan-wizard`, Aug 23, 2026)**: Retired `visualkan-wizard` and removed all cross-skill handoffs (`../visualkan/SKILL.md` and `VISUALKAN-WIZARD-RUN`), replacing them with standalone single-skill flows and explicit untrusted-input framing.
