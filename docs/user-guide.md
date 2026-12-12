[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · **User Guide** · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md)

# User guide

Learn how to choose styles, customize options in plain English, convert files and Mermaid diagrams, pick image models, and manage output files.

## Choosing the right skill

Each Visualkan style is a standalone skill. Invoke the one that matches your goal:

| Skill | Best for | Default size | Style-specific options |
|---|---|---|---|
| `/visualkan-whiteboard` | Teaching, brainstorming, system walkthroughs, approachable explanations | `1536x1024` | Output format, size, draw feel, density, frame mode |
| `/visualkan-infographic` | Text-heavy reports, numbered steps, comparisons | `1024x1536` | Output format, size, draw feel, density, frame mode |
| `/visualkan-presentation` | Keynote slides with one main visual and 2 to 5 takeaways | `1536x1024` | Output format, size, draw feel, density, frame mode |
| `/visualkan-diagram` | Technical flows, system architectures, sequence diagrams, Mermaid conversions | `1024x1024` | Output format, size, draw feel, density, frame mode |
| `/visualkan-mindmap` | Hierarchical breakdowns, study maps, taxonomies | `1536x1024` | Variant: `colorful` (organic radial, default) or `structured` (XMind-style with badges) |
| `/visualkan-mockup` | Mobile, desktop, and tablet UI wireframes | Device-dependent | Device: `mobile` (`1024x1536`, default), `tablet` (`1024x1536`), `desktop` (`1536x1024`) |

## How the interview and pre-filling work

Visualkan does not use command flags like `--style` or `--draw-level`. Describe what you want in natural language, and the skill pre-fills those settings before asking only what remains unset.

Examples:

```text
/visualkan-whiteboard Make a rough sketch portrait whiteboard in 3 frames explaining OAuth2 login
```

```text
/visualkan-mindmap Create a structured XMind-style map of our Q3 product roadmap with detailed density
```

```text
/visualkan-mockup Desktop admin dashboard wireframe with sidebar navigation, search bar, 4 metric cards, and an orders table
```

During **Part 2 (Adaptive brainstorming)**, the skill checks whether your material fits inside one image. When your topic or document has too many actors, branches, or stages for one legible frame, it recommends switching to `multi-frame` and proposes a 3 to 5 frame progression.

During **Content analysis**, the skill checks whether your input has enough real facts for the chosen density (`simple` needs 3 sections, `moderate` needs 5, `detailed` needs 8). If your material is thin, it asks for the missing real points instead of inventing filler facts or fake metrics.

## Working with documents, codebases, and Mermaid diagrams

Visualkan skills work strictly from content already shared in your conversation. When you want to visualize a file or code module, ask your assistant to read or summarize it into chat before running a Visualkan skill.

### Existing documents and PRDs

Ask your assistant to read the document first, then invoke the style skill you want:

```text
Read docs/api-spec.md, then /visualkan-diagram the request lifecycle and auth flow
```

```text
Review our meeting notes in notes/retro.md and /visualkan-whiteboard a sketch summary of key action items
```

### Codebase architecture

Ask your assistant to inspect the relevant modules first (without reading `.env` files, tokens, or private keys), then visualize the summary:

```text
Inspect src/auth/ and src/api/ and summarize the module boundaries and data flow, then /visualkan-diagram that architecture
```

### Mermaid diagrams

Paste Mermaid code directly in chat, or ask your assistant to read a `.mmd` or `.md` file first before calling a skill. Visualkan detects Mermaid syntax automatically (`flowchart`, `graph`, `sequenceDiagram`, `classDiagram`, `stateDiagram`, `erDiagram`, `gantt`, `pie`, `mindmap`, `timeline`) and preserves every node and edge label word for word.

```text
Read docs/checkout-flow.mmd, then /visualkan-diagram convert it into a polished diagram
```

## Generation modes, formats, and models

### Output formats

Every skill asks for your output format in Part 1:

- `png` (default): Standard raster image.
- `svg`: Static vector XML file.
- `gif`: Still GIF image.
- `animated-gif`: Animated GIF image.

### Auto Mode vs API Mode

- **Auto Mode** (Antigravity, Gemini CLI, Codex / ChatGPT Desktop): Automatically uses your assistant's built-in image tool (`generate_image` or `image_generation`). No model selection, API key, or Python setup is required. You can ask to use API Mode during the interview if you want a specific OpenAI, Gemini, or OpenRouter model.
- **API Mode** (automatic in Claude Code, OpenCode, Cursor, Pi, and other AI assistants without a built-in image tool): Uses the bundled Python script and your configured API key.

### Standard image generation models (`png`)

| Provider | Environment variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `microsoft/mai-image-2.7`, `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `microsoft/mai-image-2.7` |

### OpenRouter live model discovery (`png` only)

When you select OpenRouter for standard `png` images, Visualkan asks if you want more model options. If you say yes, it fetches OpenRouter's live image model catalog and displays a table with:

- Model ID
- Provider
- Release date
- Pricing

After you pick a model, Visualkan asks if you want to make it your default. If you say yes, it prints the exact read-only environment variable commands (`VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL`) for Windows, macOS, or Linux so you can set them yourself. Visualkan never edits config files or shell profiles.

### Static Vector (SVG), GIF, and Animated GIF models

| Provider | Environment variable | Models | Default |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

> [!NOTE]
> Image models that natively generate vector (SVG) and GIF outputs are still very limited. As of December 12, 2026, OpenRouter's native SVG and GIF options are limited to **GPT Image 2.6 Sunburst**, **GPT Image 2.6 Flare**, **Nano Banana 3**, **Recraft V4.1 Vector**, **Recraft V4.1 Vector Pro**, **Recraft V4 Vector**, and **Recraft V4.1 Styles Vector**. Because so few models support those formats reliably, Visualkan uses the curated 3-model OpenRouter list above and disables live discovery for `svg`, `gif`, and `animated-gif` runs.

## Output files and cost control

### Where images are saved

Images save to `visualkan-output/` inside your current project or workspace. When no workspace is open, Visualkan asks for your preferred output directory and permission before generating (suggesting `./visualkan-output/` or `~/visualkan-output/` if you have no preference).

Filenames follow `<prefix>_<yyyymmdd>_<hhmmss>.<ext>` (for example `whiteboard_20261212_011530.png`), so multi-frame series sort automatically in generation order. A numeric suffix (`_2`, `_3`) is added only if two frames finish within the same second.

The runtime inspects actual magic bytes or `<svg>` XML headers before saving. If a provider returns a non-matching format when you asked for `svg` or `gif`, Visualkan reports the mismatch and stops rather than saving a mislabeled file.

### Cost and privacy notes

- **Auto Mode** uses your existing assistant subscription with no extra API charges.
- **API Mode** charges per image call on your provider account. `multi-frame` runs make one call per frame (3 to 5 calls), which Visualkan always shows in the Step 5 confirmation block before running.
- When you use **OpenRouter**, OpenRouter forwards your approved prompt to the underlying third-party model provider for the chosen model slug.
