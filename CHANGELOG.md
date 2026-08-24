# Changelog

| Version | Date | Description |
|---------|------|-------------|
| 0.0.3 | 2026-08-24 | Grok, two more platforms, and images that land where you work |
| 0.0.2 | 2026-08-23 | The automated pipeline publishes this repository |
| 0.0.1 | 2026-08-23 | First release |

### v0.0.3 — Grok, two more platforms, and images that land where you work

**Your images move.** They now land in `visualkan-output/` inside the project or workspace you are working in, named `visualkan_<yyyymmdd>_<hhmmss>.<ext>` instead of `<prefix>-<n>.<ext>`. Nothing reads the old location, and nothing migrates the old names.

- **Images land where you work, on every backend.** The Runtime used to write to whatever directory its shell was standing in, and a platform's own image tool filed its output under its own configuration directory — `~/.codex/generated_images`, for instance. Both routes now write to `visualkan-output/` under your workspace, or under your home directory if your assistant has no workspace open. The saved path is printed in full.
- **The filename states when it was made, and that is also its order.** A `--mode multi-frame` series sorts in the order it was generated, with no counter to scan for. A number is appended only when two images land inside the same second.
- **`--backend` now wins over your platform's built-in tool.** Passing `--backend openrouter --model qwen/qwen-image` on a platform with native image generation used to be accepted and then quietly ignored, generating with the platform's model instead. Naming a backend takes that backend. `--backend native` where no such tool exists now stops instead of spending money on an API.
- **xAI Grok Imagine is a fourth API backend.** Set `XAI_API_KEY` and pass `--backend grok`. It runs `grok-imagine-image-2.0` at `2k` resolution, so labels stay legible. Auto-detection checks it last, so no existing setup changes backend.
- **Your platform's image tool is recognised under both names.** `generate_image` and `image_generation` both count. A Grok Build user was previously told the native route did not exist and charged for an API image instead.
- **Grok Build and Hermes Agent join the coverage matrix**, installable with `npx skills add dapih/visualkan -a grok` and `-a hermes-agent`. See the coverage matrix in [README.md](README.md#channels-and-compatibility).

### v0.0.2 — The automated pipeline publishes this repository

No functional change. v0.0.1 was published by hand while moving to this repository. This release is the first one the automated pipeline produced, and it exists to prove that path works before a release anybody needs depends on it.

### v0.0.1 — First release

Visualkan turns content into a visual explanation and installs as a skill into an AI coding assistant. It ships two skills, `visualkan` and `visualkan-wizard`, and a Runtime that owns the Controls and image generation.

- **Seven Styles**: `whiteboard`, `infographic`, `presentation`, `diagram`, `mindmap`, `mindmap-structured`, and `mockup`. Each carries its own Style Template in `skills/visualkan/references/`, and the agent reads only the one it needs.
- **Four backends**: the host platform's own `generate_image` where one exists, and OpenAI, Gemini, and OpenRouter otherwise. The Runtime detects which, and reports it before it spends anything.
- **A Content Analysis precedes every prompt.** Seven fields: Core Concept, Sections, Relationships, Visual Metaphors, Layout Strategy, Colors, and Exact Text. The Section Floor stops a run whose Content cannot fill the Sections its Complexity needs, and the Exact Text field separates a claim the Content stated from one the agent invented.
- **A prompt gate.** `generate` rejects a prompt that misses the section headers its Style requires, or that falls under 300 words, and points the agent back at the Style Template. It also rejects a flag it does not read, so a typo like `--styel` cannot buy a default-style image at full price.
- **Nothing is generated from defaults the user never saw.** A run with no Control flags confirms the plan first, the same as a run that met Clarification or came from the Wizard, and points the user at `/visualkan-wizard`.
- **Both skills start by name only.** Neither carries a description that a platform can match against a plain request, so a run never begins on a request the user did not aim at it.
- **Three install Channels**: `npx skills add`, the Claude Code plugin marketplace, and a manual copy. Installation is a copy and nothing else — no installer runs, and nothing rewrites anything. See the coverage matrix in [README.md](README.md#channels-and-compatibility).
- **81 tests** on `pytest`, and zero dependencies at runtime.

## Credits

Visualkan began as a fork of the `visual-explainer` skill by [Eric Blue](https://about.ericblue.com) ([GitHub](https://github.com/ericblue)), used under the MIT license. It has since diverged. See [LICENSE](LICENSE) for the original copyright notice.
