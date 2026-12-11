## Generation modes, models, and confirmation

### Mode routing (Auto Mode vs API Mode)

Check the tools available in your current assistant environment:

- **Auto Mode (Antigravity, Gemini CLI, Codex / ChatGPT Desktop)**:
  - If the platform exposes a native image generation tool (`generate_image` or `image_generation`) and the user did not ask for API Mode, use Auto Mode by default.
  - Auto Mode has no model list, no default model, and no API key. The platform selects the image model automatically.
  - Users on these platforms may optionally ask to switch to API Mode during the interview.
- **API Mode (automatic on Claude Code, OpenCode, Cursor, and platforms without a native image tool; optional on Auto Mode platforms)**:
  - Run the bundled runtime at `scripts/visualkan_runtime.py` inside this skill's own directory. Resolve that relative path against the directory this skill was loaded from, not against the current working directory, and write it with forward slashes:

```bash
python3 "<this skill's own directory>/scripts/visualkan_runtime.py" status --mode <standard|vector-gif>
```

Use `standard` for `png` output and `vector-gif` for `svg`, `gif`, or `animated-gif` output. Never inspect raw API key values or call provider APIs with `curl`.

### API Mode model registries

#### Standard image generation (`png`)

- **OpenAI (`OPENAI_API_KEY`)**:
  - `gpt-image-2.6-sunburst` (GPT Image 2.6 Sunburst, default)
  - `gpt-image-2.6-flare` (GPT Image 2.6 Flare)
- **Gemini (`GEMINI_API_KEY`)**:
  - `gemini-nano-banana-3` (Gemini Nano Banana 3, default)
  - `gemini-nano-banana-2.1` (Gemini Nano Banana 2.1)
- **OpenRouter (`OPENROUTER_API_KEY`)**:
  - `microsoft/mai-image-2.7` (MAI-Image-2.7, default)
  - `bytedance-seed/seedream-5-5` (Seedream 5.5)
  - `black-forest-labs/flux-3-1-image` (FLUX 3.1 Image)
  - `recraft/recraft-v4.1-flash-v2` (Recraft V4.1 Flash V2)
  - `recraft/recraft-v4.1-vector` (Recraft V4.1 Vector)
  - `sourceful/riverflow-v2.6-pro` (Riverflow V2.6 Pro)
  - `qwen/qwen-image-2.1-pro` (Qwen Image 2.1 Pro)
  - `google/gemini-nano-banana-3` (Nano Banana 3)
  - `openai/gpt-image-2.6-sunburst` (GPT Image 2.6 Sunburst)

**OpenRouter extended discovery (Standard image generation only)**:
When the user selects OpenRouter for standard image generation, ask if they want to see more models. If yes:
1. Run:
```bash
python3 "<this skill's own directory>/scripts/visualkan_runtime.py" discover-openrouter --mode standard
```
2. Display the full table with model ID, provider, release date, and pricing info.
3. Let the user pick any model from the list.
4. Ask whether to save that choice as their default model. If yes, run:
```bash
python3 "<this skill's own directory>/scripts/visualkan_runtime.py" set-default --mode standard --provider openrouter --model <chosen-model-id>
```

#### Static Vector (SVG), GIF, and Animated GIF (`svg`, `gif`, `animated-gif`)

- **OpenAI (`OPENAI_API_KEY`)**:
  - `gpt-image-2.6-sunburst` (GPT Image 2.6 Sunburst, default)
  - `gpt-image-2.6-flare` (GPT Image 2.6 Flare)
- **Gemini (`GEMINI_API_KEY`)**:
  - `gemini-nano-banana-3` (Gemini Nano Banana 3, default)
  - `gemini-nano-banana-2.1` (Gemini Nano Banana 2.1)
- **OpenRouter (`OPENROUTER_API_KEY`, hardcoded list only; do NOT offer dynamic discovery)**:
  - `recraft/recraft-v4.1-vector` (Recraft V4.1 Vector, default)
  - `google/gemini-nano-banana-3` (Nano Banana 3)
  - `openai/gpt-image-2.6-sunburst` (GPT Image 2.6 Sunburst)

### Step 5: Confirmation gate

Before generating any image or sending data off-machine, print one concise confirmation summary and wait for explicit user approval:

```text
Style: [skill name]         Format: [png | svg | gif | animated-gif]
Size: [WxH]                 Draw feel: [sketch | normal | polished]
Density: [simple|moderate|detailed]   Frames: [1 | 3-5 multi-frame]
Route: [Auto Mode (<tool>) | API Mode (<provider> / <model> -> <endpoint>)]
Core concept: [one sentence]
Sections: [numbered titles]
```

### Step 6: Generate and save output

Resolve the output directory to `<workspace>/visualkan-output/` (or `~/visualkan-output/` when no workspace is open). Never write inside this skill's directory or tool configuration folders.

- **Auto Mode**: Call the platform's native image tool with the finished prompt and matching aspect ratio (`3:2` landscape, `2:3` portrait, `1:1` square). Move or save the generated output to `<output-dir>/<prefix>_<yyyymmdd>_<hhmmss>.<ext>`.
- **API Mode**: Write the finished prompt to a temporary file (for example `.visualkan-prompt.txt`), never as a shell argument, then run:
```bash
python3 "<this skill's own directory>/scripts/visualkan_runtime.py" generate --prompt-file .visualkan-prompt.txt --output-format <format> --size <WxH> --output "<output-dir>"
```
Pass `--provider <name>`, `--model <id>`, `--variant <name>`, or `--device <name>` when selected. Delete the temporary prompt file immediately after the command finishes. If the runtime exits non-zero, display its error message verbatim and stop.

### Step 7: Structured summary

After saving the image(s), present:
- Saved file path(s)
- Style, format, route/model, draw feel, and density used
- Numbered sections and key relationships depicted
- Any `invented` specimen text the user should verify
