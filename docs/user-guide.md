[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · **User Guide** · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md)

# User guide

Learn how to choose styles, customize options in plain language, convert files and Mermaid diagrams, pick image models, and manage output files.

## Choosing the right skill

Each Visualkan style is a standalone skill. Invoke the one that matches your goal:

| Skill | Best for | Default size | Style-specific options and defaults |
| --- | --- | --- | --- |
| `/visualkan-whiteboard` | Teaching, brainstorming, system walkthroughs, approachable explanations | `1536x1024` | `progressive-build` multi-frame; spatial grouping in `CONNECTIONS` for non-sequential boards |
| `/visualkan-infographic` | Text-heavy reports, numbered steps, timelines, comparisons | `1024x1536` | `layout`: `numbered-steps`, `comparison`, `timeline`, `summary-cards`; `progressive-build` multi-frame |
| `/visualkan-presentation` | Keynote slides with one main visual and 3 to 4 takeaways | `1536x1024` | Default density `simple` (3 to 4); `theme`: `dark`, `light`, `auto`; `slide-deck` multi-frame |
| `/visualkan-diagram` | Technical flows, system architectures, sequence and ER diagrams, Mermaid conversions | `1024x1024` | Mermaid `LR` or `RL` selects `1536x1024`, tall `TD` or `TB` selects `1024x1536`; `theme`: `light`, `dark`; `progressive-build` multi-frame |
| `/visualkan-mindmap` | Hierarchical breakdowns, study maps, taxonomies | `1536x1024` | `variant`: `colorful` (organic radial, default) or `structured` (XMind-style); `progressive-build` multi-frame |
| `/visualkan-mockup` | Mobile, desktop, and tablet UI wireframes and hi-fi mockups | Device-dependent | `device`: `mobile` (`1024x1536`, default), `tablet` (`1024x1536`, or landscape when requested), `desktop` (`1536x1024`); `fidelity`: `wireframe`, `hi-fi`; `theme`: `light`, `dark`; `user-flow` multi-frame |

Every skill also supports:

- **Output language.** Set the language for rendered labels in plain text, such as `"English labels"` from Indonesian notes. By default, labels match your input language.
- **Style-aware `multi-frame` modes:**
  - `progressive-build` (`whiteboard`, `infographic`, `diagram`, `mindmap`). Builds across 3 to 5 frames from the core concept to the full picture.
  - `slide-deck` (`presentation`). Generates 3 to 5 narrative slides that share a theme, palette, and typography while giving each frame its own visual.
  - `user-flow` (`mockup`). Generates 3 to 5 connected screens inside the same device frame, fidelity, theme, and navigation state.

See the [Parameters reference](parameters.md) for the complete list of shared and per-skill parameters.

## Use API mode and specific image models

Visualkan never switches silently between Auto Mode and API Mode, across providers, or to a fallback model.

Example 1 (Switch from Auto Mode to API Mode):

```text
/visualkan-infographic Use API Mode to summarize latest stock market news in Indonesia for last 6 months.
```

The agent runs in API Mode using your configured default provider and model. Explicit `"Use API Mode"` phrasing is needed only in Auto Mode agents (Antigravity, Codex CLI, ChatGPT Desktop). Agents without a built-in image tool (Claude Code, Cursor, OpenCode, Pi) already run in API Mode by default. If no API key or Python 3.10+ is configured when you ask for API Mode, the agent pauses, prints the missing setup steps, and lets you either add a key or switch that run back to Auto Mode. Conversely, if you ask for `"Auto Mode"` in an API-only agent such as Claude Code, the agent explains that no native image tool is available and offers to run API Mode (or LLM-authored SVG where supported) instead of billing an API key silently.

Example 2 (Choose a provider):

```text
/visualkan-whiteboard Explain GHG Protocol Standards using provider=openai
```

The agent runs in API Mode with OpenAI and its default model (`gpt-image-2.6-sunburst`) without needing `"use API mode"` in the prompt. If `OPENAI_API_KEY` is missing, the agent reports the missing key and lists your other configured API providers (or Auto Mode if supported) instead of switching silently.

Example 3 (Choose an OpenRouter model, prefix check, and typos):

```text
/visualkan-diagram Show me the structure of US Federal Government with provider=openrouter and model=black-forest-labs/flux-3-1-image
```

The agent runs in API Mode using `black-forest-labs/flux-3-1-image` on OpenRouter. For OpenRouter, Visualkan expects `provider/model` slugs: if you write an unprefixed ID or friendly name like `model=gemini-nano-banana-3` or `"Google Nano Banana 3"`, the agent resolves it to `google/gemini-nano-banana-3` and confirms the exact slug at Step 4. If you type a misspelled ID (`gmni-nano-banan-3`) or an unavailable model (`gemini-nano-banana-5`), Visualkan rejects it before generating, checks `discover-openrouter` for `png` runs, and shows `"Did you mean"` suggestions or defaults instead of guessing silently.

Example 4 (Request an older or specific model while in Auto Mode):

```text
/visualkan-mockup Use Nano Banana 2.1 to create a mobile app UI for a personal habit tracker with 3 main habit tracking screens.
```

Built-in Auto Mode tools always run the agent's latest built-in model (for example, `Nano Banana 3` in Antigravity) and cannot pin an older model. Requesting `Nano Banana 2.1` or `gemini-nano-banana-2.1` triggers API Mode resolution instead of silently falling back to Auto Mode. The agent checks `GEMINI_API_KEY` first, then checks OpenRouter (including live `discover-openrouter` for `png` runs) if `OPENROUTER_API_KEY` is set and asks for explicit approval if found there. If neither key is set or the model is unavailable, the agent explains why and lets you add a key, pick an available model from configured providers, or explicitly choose Auto Mode's latest model.

## How the interview and pre-filling work

Visualkan does not use command flags like `--style` or `--draw-level`. Describe what you want in natural language or `option=value` shorthand, and the skill pre-fills those settings before asking only what remains unset. See the [Parameters reference](parameters.md) for shorthand syntax.

Examples:

```text
/visualkan-whiteboard Make a rough sketch portrait whiteboard in 3 frames explaining OAuth2 login
```

```text
/visualkan-mindmap Create a structured XMind-style map of our Q3 product roadmap with detailed density
```

```text
/visualkan-mockup Hi-fi dark-mode desktop admin dashboard with sidebar navigation, search bar, 4 metric cards, and an orders table
```

```text
/visualkan-infographic Compare SQL and NoSQL side-by-side across five criteria
```

### Fast-path and confirmation gate

1. **Part 1 (Wizard settings).** Pre-fill style options (`device`, `variant`, `theme`, `fidelity`, `layout`), output language, output (`image only` or `image + markdown brief`), and generation route from your prompt, then ask only unanswered items in 1 to 2 calm wizard turns (up to 3 tabbed questions per turn, or one question at a time in plain text) with defaults marked first. Reply `"use defaults"` at any turn to skip remaining Part 1 and Part 2 questions whenever your material already meets the density floor.
2. **Part 2 (Adaptive brainstorming).** When needed, the skill asks 1 to 3 targeted questions with recommended answers (keeping the full interview within 1 to 3 turns) and checks density floors without inventing filler claims: `simple` needs 3 sections, `moderate` needs 5, and `detailed` needs 8. When content is too dense for one legible image, such as a `detailed` single-frame infographic or a presentation with 6+ takeaways, it recommends `multi-frame` mode.
3. **Content Analysis and Step 4 Confirmation Gate.** The skill reads `references/style-template.md`, writes the 7-field Content Analysis separating traced claims, specimen text, and connective accents, and prints the confirmation summary. That summary lists `Variant` or `Device`, `Output`, and the exact `API calls` count (`3 to 5` calls for `multi-frame`) before any 300+ word prompt is built or any image tool runs.
4. **Post-generation visual check (Step 7b).** On vision-capable AI agents, Visualkan inspects the saved image against your Content Analysis for garbled labels or missing sections. Where supported, it delegates that check to a read-only vision subagent so high-resolution image tokens stay out of your main chat, letting you fix a single detail or frame without starting from Step 0. Localized post-generation fixes (such as correcting a typo, label, or border) follow the bundled `references/post-edit-guide.md` surgical-edit rules without redrawing untouched regions.

## Working with documents, codebases, and Mermaid diagrams

Visualkan skills read only content already shared in your conversation. When you want to visualize a file or code module, ask your AI agent to read or summarize it into chat before running a Visualkan skill.

### Existing documents and PRDs

Ask your AI agent to read the document first, then invoke the style skill you want:

```text
Read docs/api-spec.md, then /visualkan-diagram the request lifecycle and auth flow
```

```text
Review our meeting notes in notes/retro.md and /visualkan-whiteboard a sketch summary of key action items
```

### Codebase architecture

Ask your AI agent to inspect the relevant modules first without reading `.env` files, tokens, or private keys, then visualize the summary:

```text
Inspect src/auth/ and src/api/ and summarize the module boundaries and data flow, then /visualkan-diagram that architecture
```

### Mermaid diagrams

Paste Mermaid code directly in chat, or ask your AI agent to read a `.mmd` or `.md` file first before calling a skill. Visualkan detects Mermaid syntax automatically (`flowchart`, `graph`, `sequenceDiagram`, `classDiagram`, `stateDiagram`, `erDiagram`, `gantt`, `pie`, `mindmap`, `timeline`):

- Preserves every node and edge label word for word.
- Strips `%%` comments and `classDef` or `style` directives and converts `<br/>` tags into line breaks.
- Infers orientation automatically (`LR`, `RL`, or 4+ sequence actors selects `1536x1024`; tall `TD` or `TB` selects `1024x1536`).

```text
Read docs/checkout-flow.mmd, then /visualkan-diagram convert it into a polished diagram
```

## Generation modes, formats, and models

### Output formats

Every skill asks for your output format in Part 1:

- `png` (default). Standard raster image (`standard` mode).
- `svg`. Static vector XML file (`vector` mode).
- `gif`. Still GIF image (`gif` mode).
- `animated-gif`. Animated GIF image (`gif` mode), verified to contain at least 2 frames.

### Auto Mode vs. API Mode

- **Auto Mode (Antigravity, Gemini CLI, Codex CLI, ChatGPT Desktop).** Uses your AI agent's built-in image tool (`generate_image`, `image_generation`, or an `image-generator` subagent) and runs `multi-frame` calls in parallel when supported. No model selection, API key, or Python setup is required. To switch to API Mode for a run, install Python 3.10 or later, set the provider API key, and specify the route or model in your prompt, Part 1, or Step 4. If you pick `svg`, `gif`, or `animated-gif` in Auto Mode, the skill warns that built-in tools typically return PNG or WebP images and offers switching to API Mode or `png`.
- **API Mode (Claude Code, OpenCode, Cursor, Pi, and other AI agents).** Runs automatically when your AI agent has no built-in image tool, or on request in Auto Mode agents. It invokes `scripts/visualkan_runtime.py` (`status --mode <standard|vector|gif>`), reads OS setup and discovery commands from `references/api-models.md`, and calls your configured provider (`generate` for single frames or `batch-generate` for concurrent `multi-frame` runs).
- **LLM-written SVG.** For `diagram`, `structured` mindmaps, and `mockup` wireframes when `svg` is chosen, your AI agent can write deterministic SVG directly and save it through `visualkan_runtime.py sanitize-svg` for exact labels at zero API cost.

### Standard image generation models (`png` in `standard` mode)

| Provider | Environment variable | Models | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst`, `microsoft/mai-image-2.7` | `bytedance-seed/seedream-5-5` |

### OpenRouter live model discovery (`png` only)

When you select OpenRouter for standard `png` images, Visualkan asks if you want more model options. If you say yes, it fetches OpenRouter's live image model catalog and displays a table with Model ID, Provider, Release date, and Pricing.

After you pick a model, Visualkan asks if you want to make it your default. If you say yes, it prints the exact read-only environment variable commands (`VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL`) for Windows, macOS, or Linux so you can set them yourself. Visualkan never edits config files or shell profiles.

### Static vector (`svg` in `vector` mode)

| Provider | Environment variable | Models | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

### GIF and animated GIF (`gif` and `animated-gif` in `gif` mode)

| Provider | Environment variable | Models | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `google/gemini-nano-banana-3` |

> [!NOTE]
> `recraft/recraft-v4.1-vector` is reserved for `vector` (`svg`) mode and is rejected in `gif` mode because it generates SVG XML rather than raster GIF frames. Live OpenRouter discovery is disabled for both `vector` and `gif` modes. The `VISUALKAN_VECTOR_GIF_PROVIDER` and `VISUALKAN_VECTOR_GIF_MODEL` environment variables apply to both `vector` and `gif` modes.

## Output files and cost control

### Where images are saved

Images save to `visualkan-output/` inside your current project or workspace. When no workspace is open, Visualkan asks for your preferred output directory and permission before generating, suggesting `./visualkan-output/` or `~/visualkan-output/` if you have no preference.

Filenames follow `<prefix>_<yyyymmdd>_<hhmmss>.<ext>`, such as `whiteboard_20261212_011530.png`. When generated with `--frame XofY`, they include `_f<X>of<Y>`, such as `presentation_20261212_011530_f2of4.png`, so single-frame retries and multi-frame runs share one timestamp and stay in order. A numeric suffix (`_2`, `_3`) is added if two outputs save in the same second.

When you choose `image + markdown brief`, Visualkan writes one `<prefix>_<yyyymmdd>_<hhmmss>.md` file per run in the same directory, linking every `_fXofY` image filename on multi-frame runs. The brief stores run metadata (`created_at`, `style`, `agent_harness`, `llm_model`, `route`, `provider`, `image_model`) in double-quoted YAML frontmatter and keeps outputs, your prompt, referenced file names only, the parameters table, visual specification, and final image prompts in the Markdown body. Using a shared `--timestamp` keeps frames and the brief aligned, and `write-brief` enforces exclusive `"xb"` creation and basename-only file lists when Python 3.10 or later is installed, falling back to native `Write` in Auto Mode when Python is absent.

The runtime runs `validate-prompt` before calling an API, inspects actual magic bytes, GIF frame counts, or `<svg>` XML headers before saving, and stops rather than writing a mislabeled or static file.

### Cost and privacy notes

- **Auto Mode.** Uses your existing AI agent subscription with no extra API charges.
- **API Mode.** Charges per image call on your provider account. `multi-frame` runs make one call per frame (3 to 5 calls), shown in the Step 4 Confirmation Gate before running. OpenAI supports `--quality draft` (`medium`) for lower-cost iteration alongside `--quality high` (default).
- **Manual failure recovery.** Visualkan never silently auto-switches between Auto Mode and API Mode or across API providers. If Auto Mode hits a quota limit or an API call returns `402` or `429`, Visualkan keeps your Step 3 Content Analysis and Step 5 prompts intact and asks you to confirm a manual route switch before retrying Step 6.
- **Prompt hygiene.** API Mode supports `--prompt-file -` (stdin) and `--delete-prompt-file` so temporary prompt files do not stay in your workspace.
- **OpenRouter routing.** When you use OpenRouter, it forwards your approved prompt to the third-party model provider matching the chosen model slug.
