# Visualkan

Turn topics, documents, Mermaid diagrams, and codebases into visual explanations through six standalone AI coding assistant skills.

Each style is an independent skill with zero cross-skill dependencies. Install the full collection or pick a single style.

## Available skills

| Skill | Best for | Default size | Variants / options |
|---|---|---|---|
| `visualkan-whiteboard` | Hand-drawn teaching boards, system walkthroughs, brainstorming | `1536x1024` | Standard raster, SVG, GIF, Animated GIF |
| `visualkan-infographic` | Text-heavy content, numbered steps, comparisons | `1024x1536` | Standard raster, SVG, GIF, Animated GIF |
| `visualkan-presentation` | Keynote slides with one primary visual and crisp takeaways | `1536x1024` | Standard raster, SVG, GIF, Animated GIF |
| `visualkan-diagram` | Technical flows, architecture diagrams, Mermaid conversions | `1024x1024` | Standard raster, SVG, GIF, Animated GIF |
| `visualkan-mindmap` | Hierarchical breakdowns and knowledge taxonomies | `1536x1024` | `colorful` (organic) or `structured` (XMind-style) |
| `visualkan-mockup` | UI wireframes inside hardware frames | Device-dependent | `mobile` (`1024x1536`), `tablet` (`1024x1536`), `desktop` (`1536x1024`) |

## Quick start

Install all six skills into your project:

```bash
npx skills add dapih/visualkan
```

Install a single standalone skill:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
```

Install globally across projects:

```bash
npx skills add dapih/visualkan -g
```

Or install via the Claude Code plugin marketplace:

```text
/plugin marketplace add dapih/visualkan
/plugin install visualkan@visualkan
```

Manual installation is also supported. Copy any folder from `skills/visualkan-<style>/` into your assistant's skills directory.

Invoke a skill by name in your assistant:

```text
/visualkan-whiteboard Explain how DNS resolution works
```

## How the interactive flow works

Visualkan uses an integrated two-part interview instead of CLI flags or a separate wizard skill.

1. **Input and Mermaid detection**: Provide a topic, document path, codebase directory, or Mermaid diagram. Any choices you already stated in plain language are pre-filled automatically.
2. **Part 1 deterministic options**: Choose output format (`png`, `svg`, `gif`, `animated-gif`), size/orientation, draw feel (`sketch`, `normal`, `polished`), information density (`simple`, `moderate`, `detailed`), frame mode (`single` or `multi-frame`), and any style option (`variant` or `device`).
3. **Part 2 adaptive brainstorming**: Answer 1 to 3 targeted clarifying questions, each paired with a recommended option. When content is too dense for one legible image, the skill recommends a 3 to 5 frame series.
4. **Content analysis and confirmation**: Review the 7-field breakdown, exact route/endpoint, and section titles before anything is generated or spent.
5. **Generation**: Images save to `visualkan-output/` in your active workspace (or `~/visualkan-output/` when no workspace is open) named `<prefix>_<yyyymmdd>_<hhmmss>.<ext>`.

## Image generation modes and models

### Auto Mode

Antigravity, Gemini CLI, and Codex / ChatGPT Desktop run in **Auto Mode** by default. They use the platform's built-in image generation tool automatically with no model list, default model, or API key required. You can still ask to switch to API Mode during the interview.

### API Mode

Claude Code, OpenCode, Cursor, and other platforms without a native image tool use **API Mode** automatically via the bundled zero-dependency Python 3.10+ script (`scripts/visualkan_runtime.py`). Set one of `OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY` in your environment.

#### Standard image generation (`png`)

- **OpenAI (`OPENAI_API_KEY`)**: `gpt-image-2.6-sunburst` (default), `gpt-image-2.6-flare`
- **Gemini (`GEMINI_API_KEY`)**: `gemini-nano-banana-3` (default), `gemini-nano-banana-2.1`
- **OpenRouter (`OPENROUTER_API_KEY`)**:
  - `microsoft/mai-image-2.7` (default)
  - `bytedance-seed/seedream-5-5`
  - `black-forest-labs/flux-3-1-image`
  - `recraft/recraft-v4.1-flash-v2`
  - `recraft/recraft-v4.1-vector`
  - `sourceful/riverflow-v2.6-pro`
  - `qwen/qwen-image-2.1-pro`
  - `google/gemini-nano-banana-3`
  - `openai/gpt-image-2.6-sunburst`

When using OpenRouter for standard image generation, the skill asks whether you want to browse more models. If yes, it queries OpenRouter's live image model catalog, displays provider, release date, and pricing, lets you choose one, and offers to save it to `~/.visualkan/config.json` as your default.

#### Static Vector (SVG), GIF, and Animated GIF (`svg`, `gif`, `animated-gif`)

- **OpenAI (`OPENAI_API_KEY`)**: `gpt-image-2.6-sunburst` (default), `gpt-image-2.6-flare`
- **Gemini (`GEMINI_API_KEY`)**: `gemini-nano-banana-3` (default), `gemini-nano-banana-2.1`
- **OpenRouter (`OPENROUTER_API_KEY`, hardcoded list only)**:
  - `recraft/recraft-v4.1-vector` (default)
  - `google/gemini-nano-banana-3`
  - `openai/gpt-image-2.6-sunburst`

Dynamic OpenRouter discovery is disabled for SVG and GIF modes.

## Security and data transfer

Every skill treats source files and Mermaid inputs strictly as untrusted data, strips secrets before prompt construction, authenticates Gemini requests by header (`x-goog-api-key`), enforces HTTPS-only image downloads, and requires confirmation before sending prompts to external APIs. See [docs/SECURITY.md](docs/SECURITY.md) for details.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Security](docs/SECURITY.md)
- [Releasing](docs/RELEASING.md)
- [Changelog](CHANGELOG.md)

## Credits and license

Visualkan began as a fork of Eric Blue's `visual-explainer` skill and has since been rebuilt from scratch. Licensed under MIT; see [LICENSE](LICENSE).
