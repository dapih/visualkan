# Changelog

| Version | Date | Summary |
|---|---|---|
| 0.1.0 | 2026-12-12 | Standalone style skills, integrated two-part interview flow, updated models, OpenRouter discovery, SVG/GIF support, and security hardening |

### v0.1.0

Visualkan is rebuilt from the ground up as six standalone, style-based skills with zero cross-skill dependencies.

- **Standalone style skills**: Split into `visualkan-whiteboard`, `visualkan-infographic`, `visualkan-presentation`, `visualkan-diagram`, `visualkan-mindmap` (with `colorful` and `structured` variants), and `visualkan-mockup`. Every skill installs and runs independently.
- **Integrated two-part interview flow**: Retired `visualkan-wizard` and CLI-style slash flags. Each skill runs a deterministic Part 1 setup (output format, size/orientation, draw level, density, frame mode, and style options) followed by an adaptive Part 2 brainstorming and clarification step before generation.
- **Updated model registries and Auto Mode**: Antigravity, Gemini CLI, and Codex / ChatGPT Desktop run in Auto Mode by default using the platform's native image tool with no API key or model list. API Mode supports selectable models for OpenAI (`gpt-image-2.6-sunburst`, `gpt-image-2.6-flare`), Gemini (`gemini-nano-banana-3`, `gemini-nano-banana-2.1`), and OpenRouter (`microsoft/mai-image-2.7` and 8 curated models).
- **OpenRouter discovery and saved defaults**: Standard image mode on OpenRouter supports live model discovery (`discover-openrouter`) showing provider, release date, and pricing, plus saving user defaults in `~/.visualkan/config.json`.
- **Static Vector (SVG), GIF, and Animated GIF support**: Added a dedicated `vector-gif` model registry (`recraft/recraft-v4.1-vector` default on OpenRouter, hardcoded list with discovery disabled) and strict output format verification.
- **Security audit remediation**: Removed cross-skill handoffs, added untrusted-input framing and external-transfer disclosures, switched Gemini authentication to header-only (`x-goog-api-key`), enforced `https://`-only downloads and explicit HTTP timeouts, and sanitized output filename prefixes.
- **Dropped legacy items**: Removed `visualkan-wizard`, CLI slash-command flags, `controls.md`, `VISUALKAN-WIZARD-RUN`, xAI Grok, and Node CI helper scripts.
