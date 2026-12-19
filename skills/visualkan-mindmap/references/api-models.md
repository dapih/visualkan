# API Mode Setup and Runtime Guide

Curated providers, models, and active defaults live directly inside `scripts/visualkan_runtime.py`. Run `status --mode <standard|vector>` below to inspect available keys, active overrides, and permitted models for your chosen output format (`standard` for `png`, `vector` for `svg`).

OpenRouter dynamic model discovery is enabled for `standard` (`png`) runs only and is disabled for `vector` (`svg`) outputs.

## OS-aware Python commands and status check

Use the Python command appropriate for your OS when invoking `scripts/visualkan_runtime.py`:

- **macOS / Linux / WSL**: `python3 "<this skill's own directory>/scripts/visualkan_runtime.py" status --mode <standard|vector>`
- **Windows PowerShell**: `python "<this skill's own directory>/scripts/visualkan_runtime.py" status --mode <standard|vector>` (or `py -3 ...`; avoid broken Microsoft Store `python3` alias stubs)

## OpenRouter live discovery (`standard` `png` only)

When the user selects OpenRouter for `png` output and asks to see more models:

1. Run:
```bash
python3 "<this skill's own directory>/scripts/visualkan_runtime.py" discover-openrouter --mode standard
```
(On Windows PowerShell, replace `python3` with `python` or `py -3`.)
2. Display the returned table (`Model ID`, `Provider`, `Release Date`, `Pricing`).
3. Let the user pick any model ID from the list.
4. If they want to keep that choice as their default, print the manual environment variable commands below for their OS (never edit files or run a script to persist defaults).

## Read-only environment variable setup

User defaults are read-only environment variables configured manually outside the skill (`VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` for `png`; `VISUALKAN_VECTOR_PROVIDER` and `VISUALKAN_VECTOR_MODEL` for `svg`). Legacy `VISUALKAN_VECTOR_GIF_*` variables are deprecated in `v0.1.7` (stderr warning fallback) and will be removed in `v0.1.8`. Valid provider values are `openai`, `gemini`, `openrouter`:

### Windows PowerShell

```powershell
# Standard (png)
$env:VISUALKAN_STANDARD_PROVIDER = "<openai|gemini|openrouter>"
$env:VISUALKAN_STANDARD_MODEL = "<model-id>"

# Vector (svg)
$env:VISUALKAN_VECTOR_PROVIDER = "<openai|gemini|openrouter>"
$env:VISUALKAN_VECTOR_MODEL = "<model-id>"
```

For permanent setup on Windows, add these under **Edit environment variables for your account**.

### macOS (`~/.zshrc`)

```zsh
# Standard (png)
export VISUALKAN_STANDARD_PROVIDER="<openai|gemini|openrouter>"
export VISUALKAN_STANDARD_MODEL="<model-id>"

# Vector (svg)
export VISUALKAN_VECTOR_PROVIDER="<openai|gemini|openrouter>"
export VISUALKAN_VECTOR_MODEL="<model-id>"
```

### Linux (`~/.bashrc`)

```bash
# Standard (png)
export VISUALKAN_STANDARD_PROVIDER="<openai|gemini|openrouter>"
export VISUALKAN_STANDARD_MODEL="<model-id>"

# Vector (svg)
export VISUALKAN_VECTOR_PROVIDER="<openai|gemini|openrouter>"
export VISUALKAN_VECTOR_MODEL="<model-id>"
```

## Runtime CLI capabilities

`scripts/visualkan_runtime.py` supports:
- `--quality draft|standard|high` for OpenAI (`draft` maps to `low`, `standard` to `medium`, `high` to `high`) and OpenRouter (ignored with a stderr note on Gemini)
- `--frame XofY` for `multi-frame` output filenames (for example `_f1of4`)
- `--timestamp YYYYMMDD_HHMMSS` to keep multi-frame images and an opt-in companion Markdown brief under one shared run timestamp
- `--prompt-file -` to read the prompt from stdin
- `--delete-prompt-file [true|false]` (or `--delete-input-file [true|false]`) to delete a temporary input file strictly after command success
- `validate-prompt` subcommand (for example `validate-prompt --prompt-file -`) to verify word count, required headers, and bracket leaks before generating
- `batch-generate` subcommand (for example `batch-generate --input-file - --output "<output-dir>" --timestamp "<YYYYMMDD_HHMMSS>"`) with JSON `{"frames": [...]}` and optional `--max-workers N`, `--timestamp YYYYMMDD_HHMMSS`, and `--delete-input-file` to pre-validate and run `multi-frame` API calls concurrently
- `sanitize-svg` subcommand (for example `sanitize-svg --input-file - --output "<output-dir>" --prefix "<prefix>"`) to sanitize and write standalone SVG XML safely with exclusive-create guards
- `write-brief` subcommand (for example `write-brief --input-file - --output "<output-dir>" --prefix "<prefix>" --timestamp "<YYYYMMDD_HHMMSS>"`) to write an opt-in companion Markdown brief safely with double-quoted YAML frontmatter metadata, basename-only file sanitization, and exclusive-create guards
