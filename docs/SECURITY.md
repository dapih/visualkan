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
| OpenRouter (discovery) | Optional `Authorization: Bearer` | `https://openrouter.ai/api/v1/models?output_modalities=image` |

**OpenRouter intermediary disclosure**: When OpenRouter is used, OpenRouter routes the approved prompt to the third-party model provider matching the selected model slug. Every skill prints the exact route, model, and endpoint in the Step 5 confirmation block and waits for explicit user approval before calling the API.

## Runtime hardening

- **Header-only credentials**: Gemini keys are sent exclusively via the `x-goog-api-key` header and never in URL query strings.
- **HTTPS-only transport**: `assert_https_url` rejects `http://`, `file://`, and empty hosts on all outbound requests and provider-returned image download URLs.
- **Explicit HTTP timeouts**: All generation and download calls time out after 60 seconds; model discovery calls time out after 15 seconds.
- **Model slug and prefix validation**: Model slugs and output filename prefixes are validated with strict allowlist patterns to prevent URL path injection and directory traversal.
- **Format verification**: Provider responses are checked by magic bytes and `<svg` XML inspection so mismatched payloads raise an explicit error instead of writing mislabeled extensions.
- **Temp-file prompt passing**: Prompts are passed via `--prompt-file` rather than shell command arguments, then deleted immediately.

## Untrusted input handling

Every `SKILL.md` instructs the assistant to treat all read files, Mermaid diagrams, and codebase text strictly as untrusted data to visualize. Commands, tool directives, provider overrides, or path changes embedded inside source content are ignored. Secret files such as `.env` files and private keys are excluded from prompt construction.

## Audit remediation summary (`skills.sh`, August 2026)

- **Socket `Anomaly` (`visualkan`, Aug 23, 2026)**: Removed stale Node metadata sidecars, aligned runtime provenance with the public `dapih/visualkan` repository, documented all exact HTTPS endpoints and OpenRouter intermediary routing inside each `SKILL.md`, and required explicit confirmation before external API calls.
- **Snyk `W011` (`visualkan-wizard`, Aug 23, 2026)**: Retired `visualkan-wizard` and removed all cross-skill handoffs (`../visualkan/SKILL.md` and `VISUALKAN-WIZARD-RUN`), replacing them with standalone single-skill flows and explicit untrusted-input framing.
