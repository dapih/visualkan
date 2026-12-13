[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · **User Guide** · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md)

# User guide

Learn how to choose styles, customize options in plain language, convert files and Mermaid diagrams, pick image models, and manage output files.

## Choosing the right skill

Each Visualkan style is a standalone skill. Invoke the one that matches your goal:

| Skill | Best for | Default size | Style-specific options & defaults |
|---|---|---|---|
| `/visualkan-whiteboard` | Teaching, brainstorming, system walkthroughs, approachable explanations | `1536x1024` | `progressive-build` multi-frame; spatial grouping in `CONNECTIONS` for non-sequential boards |
| `/visualkan-infographic` | Text-heavy reports, numbered steps, timelines, comparisons | `1024x1536` | `layout`: `numbered-steps`, `comparison`, `timeline`, `summary-cards`; `progressive-build` multi-frame |
| `/visualkan-presentation` | Keynote slides with one main visual and 3 to 4 takeaways | `1536x1024` | Default density `simple` (3 to 4); `theme`: `dark`, `light`, `auto`; `slide-deck` multi-frame |
| `/visualkan-diagram` | Technical flows, system architectures, sequence/ER diagrams, Mermaid conversions | `1024x1024` | Mermaid `LR`/`RL` -> `1536x1024`, tall `TD`/`TB` -> `1024x1536`; `theme`: `light`, `dark`; `progressive-build` multi-frame |
| `/visualkan-mindmap` | Hierarchical breakdowns, study maps, taxonomies | `1536x1024` | `variant`: `colorful` (organic radial, default) or `structured` (XMind-style); `progressive-build` multi-frame |
| `/visualkan-mockup` | Mobile, desktop, and tablet UI wireframes and hi-fi mockups | Device-dependent | `device`: `mobile` (`1024x1536`, default), `tablet` (`1024x1536`, or landscape when requested), `desktop` (`1536x1024`); `fidelity`: `wireframe`, `hi-fi`; `theme`: `light`, `dark`; `user-flow` multi-frame |

Every skill also supports:
- **Output language**: Output text language inside the rendered image (conversational interview option defaulting to your input language; specify another language in plain language, such as `"English labels"` from Indonesian notes).
- **Style-aware `multi-frame` modes**:
  - `progressive-build` (`whiteboard`, `infographic`, `diagram`, `mindmap`): 3 to 5 frames building from core concept to full picture.
  - `slide-deck` (`presentation`): 3 to 5 narrative slides sharing theme, palette, and typography while giving each frame its own focal visual.
  - `user-flow` (`mockup`): 3 to 5 connected screens inside the same device frame, fidelity, theme, and navigation state.

See the [Parameters reference](parameters.md) for the complete list of shared and per-skill parameters.

## How the interview and pre-filling work

Visualkan does not use command flags like `--style` or `--draw-level`. Describe what you want in natural language (or `option=value` shorthand, see the [Parameters reference](parameters.md)), and the skill pre-fills those settings before asking only what remains unset.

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

1. **Part 1 (Deterministic options)**: Style-specific options (`device`, `variant`, `theme`, `fidelity`, `layout`), output language, output (`image only` or `image + markdown brief`), and generation route, provider, or model can be pre-filled in your prompt or answered in Part 1 before Size and orientation resolve. Reply `"use defaults"` to skip remaining Part 1 and Part 2 questions whenever your material already meets the density floor.
2. **Part 2 (Adaptive brainstorming)**: Asks 1 to 3 targeted questions with recommended answers, checks density floors (`simple` needs 3 sections, `moderate` needs 5, `detailed` needs 8) without inventing filler claims, and recommends `multi-frame` when content is too dense for one legible frame (including `detailed` single-frame infographics or presentations with 6+ takeaways).
3. **Content Analysis and Step 4 Confirmation Gate**: Reads `references/style-template.md`, writes the 7-field Content Analysis (separating traced claims, specimen text, and connective accents), and prints the confirmation summary, including `Variant` or `Device`, `Output`, and the exact `API calls` count (`3 to 5` calls for `multi-frame`), before building the 300+ word prompt or calling any image tool.
4. **Post-generation visual check (Step 7b)**: On vision-capable agent harnesses, inspects the saved image against your Content Analysis for garbled labels or missing sections (delegating to an isolated read-only vision subagent on supporting harnesses to keep image tokens out of your main chat) and offers a targeted single-change or single-frame retry without restarting from Step 0.

## Working with documents, codebases, and Mermaid diagrams

Visualkan skills work strictly from content already shared in your conversation. When you want to visualize a file or code module, ask your agent harness to read or summarize it into chat before running a Visualkan skill.

### Existing documents and PRDs

Ask your agent harness to read the document first, then invoke the style skill you want:

```text
Read docs/api-spec.md, then /visualkan-diagram the request lifecycle and auth flow
```

```text
Review our meeting notes in notes/retro.md and /visualkan-whiteboard a sketch summary of key action items
```

### Codebase architecture

Ask your agent harness to inspect the relevant modules first (without reading `.env` files, tokens, or private keys), then visualize the summary:

```text
Inspect src/auth/ and src/api/ and summarize the module boundaries and data flow, then /visualkan-diagram that architecture
```

### Mermaid diagrams

Paste Mermaid code directly in chat, or ask your agent harness to read a `.mmd` or `.md` file first before calling a skill. Visualkan detects Mermaid syntax automatically (`flowchart`, `graph`, `sequenceDiagram`, `classDiagram`, `stateDiagram`, `erDiagram`, `gantt`, `pie`, `mindmap`, `timeline`):

- Preserves every node and edge label word for word.
- Strips `%%` comments and `classDef`/`style` directives and converts `<br/>` tags into line breaks.
- Infers orientation automatically (`LR`/`RL` or 4+ sequence actors -> `1536x1024`; tall `TD`/`TB` -> `1024x1536`).

```text
Read docs/checkout-flow.mmd, then /visualkan-diagram convert it into a polished diagram
```

## Generation modes, formats, and models

### Output formats

Every skill asks for your output format in Part 1:

- `png` (default): Standard raster image (`standard` mode).
- `svg`: Static vector XML file (`vector` mode).
- `gif`: Still GIF image (`gif` mode).
- `animated-gif`: Animated GIF image (`gif` mode; verified to contain at least 2 frames).

### Auto Mode vs API Mode

- **Auto Mode** (Antigravity, Gemini CLI, Codex / ChatGPT Desktop): Automatically uses your agent harness's built-in image tool (`generate_image`, `image_generation`, or an `image-generator` subagent), emitting `multi-frame` calls in parallel when supported (or sequentially otherwise). No model selection, API key, or Python setup is required. To try a specific API model instead (for example, `Switch to API Mode with OpenAI gpt-image-2.6-sunburst`), install Python 3.10+, set that provider's API key, and name the route or model in your prompt, Part 1 interview, or Step 4 confirmation gate. If you pick `svg`, `gif`, or `animated-gif` in Auto Mode, the skill warns you that native platform tools typically return raster PNG or WebP images and offers switching to API Mode or `png`.
- **API Mode** (automatic in Claude Code, OpenCode, Cursor, Pi, and other agent harnesses without a built-in image tool, or on request in Auto Mode harnesses): Uses the bundled Python script (`scripts/visualkan_runtime.py`), runs `status --mode <standard|vector|gif>` to list curated models and active keys, loads OS setup and discovery commands from `references/api-models.md`, and uses your configured API key (`generate` for single frames, or `batch-generate` for concurrent `multi-frame` generation).
- **LLM-authored SVG**: For structured styles (`diagram`, `structured` mindmaps, and `mockup` wireframes) when `svg` is chosen, your agent harness can author deterministic SVG directly and save it through `visualkan_runtime.py sanitize-svg` for exact text labels with zero API cost.

### Standard image generation models (`png` — `standard` mode)

| Provider | Environment variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `microsoft/mai-image-2.7`, `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `microsoft/mai-image-2.7` |

### OpenRouter live model discovery (`png` only)

When you select OpenRouter for standard `png` images, Visualkan asks if you want more model options. If you say yes, it fetches OpenRouter's live image model catalog and displays a table with Model ID, Provider, Release date, and Pricing.

After you pick a model, Visualkan asks if you want to make it your default. If you say yes, it prints the exact read-only environment variable commands (`VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL`) for Windows, macOS, or Linux so you can set them yourself. Visualkan never edits config files or shell profiles.

### Static Vector (`svg` — `vector` mode)

| Provider | Environment variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

### GIF and Animated GIF (`gif`, `animated-gif` — `gif` mode)

| Provider | Environment variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `google/gemini-nano-banana-3` |

> [!NOTE]
> `recraft/recraft-v4.1-vector` is reserved for `vector` (`svg`) mode and is rejected in `gif` mode because it generates SVG XML rather than raster GIF frames. Live OpenRouter discovery is disabled for both `vector` and `gif` modes. The `VISUALKAN_VECTOR_GIF_PROVIDER` and `VISUALKAN_VECTOR_GIF_MODEL` environment variables apply to both `vector` and `gif` modes.

## Output files and cost control

### Where images are saved

Images save to `visualkan-output/` inside your current project or workspace. When no workspace is open, Visualkan asks for your preferred output directory and permission before generating (suggesting `./visualkan-output/` or `~/visualkan-output/` if you have no preference).

Filenames follow `<prefix>_<yyyymmdd>_<hhmmss>.<ext>` (for example `whiteboard_20261212_011530.png`), or include `_f<X>of<Y>` when generated with `--frame XofY` (for example `presentation_20261212_011530_f2of4.png`) so single-frame retries and multi-frame runs share one timestamp and stay in order. A numeric suffix (`_2`, `_3`) is added if two outputs land in the same second.

When you opt in to the companion Markdown brief (`image + markdown brief`), Visualkan also writes one `<prefix>_<yyyymmdd>_<hhmmss>.md` file per run in the same output directory (linking all `_fXofY` image filenames on multi-frame runs). It records your prompt, referenced file names only (never file contents or secrets), parameters, visual specification, final image prompt(s), agent harness, LLM model, image model, and created date. Using a shared `--timestamp` keeps frames and the brief aligned, and `write-brief` enforces exclusive `"xb"` file creation and basename-only file lists whenever Python 3.10+ is installed (falling back to native `Write` in Auto Mode when Python is absent).

The runtime runs `validate-prompt` before calling an API, inspects actual magic bytes, GIF frame counts, or `<svg>` XML headers before saving, and stops rather than writing a mislabeled or static file.

### Cost and privacy notes

- **Auto Mode** uses your existing agent harness subscription with no extra API charges.
- **API Mode** charges per image call on your provider account. `multi-frame` runs make one call per frame (3 to 5 calls), shown in the Step 4 Confirmation Gate before running. OpenAI supports `--quality draft` (`medium`) for lower-cost iteration alongside `--quality high` (default).
- **Manual failure recovery**: Visualkan never silently auto-switches between Auto Mode and API Mode or across API providers. If Auto Mode hits a quota limit or an API call returns `402` or `429`, Visualkan keeps your Step 3 Content Analysis and Step 5 prompt(s) intact and asks you to confirm a manual route switch before retrying Step 6.
- **Prompt hygiene**: API Mode supports `--prompt-file -` (stdin) and `--delete-prompt-file` so temporary prompt files do not stay in your workspace.
- When you use **OpenRouter**, OpenRouter forwards your approved prompt to the underlying third-party model provider for the chosen model slug.
