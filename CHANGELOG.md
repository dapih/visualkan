# Changelog

| Version | Date | Summary |
|---|---|---|
| 0.1.1 | 2026-12-12 | Security hardening (Snyk W011/W013 fixes, SSRF/redirect/SVG guards) and mode-separated env var defaults |
| 0.1.0 | 2026-12-12 | Standalone style skills, integrated two-part interview flow, updated models, OpenRouter discovery, SVG/GIF support, and security hardening |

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
