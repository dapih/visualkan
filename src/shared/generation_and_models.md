## Generation and delivery

### Mode routing

- **Auto Mode (Antigravity, Gemini CLI, Codex / ChatGPT Desktop)**: Default when a native image tool (`generate_image`, `image_generation`, or an `image-generator` subagent) is present and API Mode was not requested. Uses the assistant's built-in model with no API key.
- **API Mode (Claude Code, OpenCode, Cursor, Pi, or on request)**: Read `<skill-dir>/references/api-models.md` for curated model tables, OpenRouter discovery, and OS env-var setup. Run `<skill-dir>/scripts/visualkan_runtime.py` with OS-appropriate Python (`python3` on macOS/Linux/WSL; `python` or `py -3` on Windows, avoiding broken Microsoft Store `python3` stubs):

```bash
python3 "<skill-dir>/scripts/visualkan_runtime.py" status --mode <standard|vector|gif>
```

Use `standard` for `png`, `vector` for `svg`, and `gif` for `gif` or `animated-gif`. Never inspect raw API keys or call provider APIs with `curl`.

### Step 6: Generate and save output

Never write inside this skill's folder or tool config directories.

- **Auto Mode**: Pass the prompt and aspect ratio (`3:2`, `2:3`, `1:1`, etc.) to the native tool or `image-generator` subagent. Save to `<output-dir>/<prefix>_<yyyymmdd>_<hhmmss>.<ext>` using `Default prefix` from `## Style defaults` (append `_f1of4`, `_f2of4`, and so on for `multi-frame`).
- **API Mode**: Pipe the prompt via stdin (`--prompt-file -`), or pass `--prompt-file .visualkan-prompt.txt --delete-prompt-file`:

```bash
python3 "<skill-dir>/scripts/visualkan_runtime.py" generate --prompt-file - --output-format <format> --size <WxH> --output "<output-dir>"
```

Include `--provider`, `--model`, `--variant`, `--device`, `--frame <XofY>`, and `--quality <draft|standard|high>` when selected. On non-zero exit, print the error verbatim and stop.
- **Opt-in LLM-authored SVG**: For `svg` on structured styles (`diagram`, `mindmap` `structured`, or `mockup`), if approved at Step 4, the assistant may write standalone `<svg>` XML and save it via `visualkan_runtime.py sanitize-svg --input-file - --output "<output-dir>" --prefix "<prefix>"` so SVG sanitization and `"xb"` guards always run.

### Step 7: Structured summary and visual check

1. **Delivery summary**: Report saved path(s), style, options, format, route/model, draw feel, density, numbered sections, key relationships, and any `invented` specimen text to verify.
2. **Optional visual check**: On vision-capable assistants, inspect saved images against Step 3 for garbled labels or missing sections, and offer a single targeted fix or single-frame retry (`--frame XofY`) without re-running Steps 0 to 3.
