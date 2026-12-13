# API Mode Models and Setup

Curated providers, models, OpenRouter discovery, and read-only environment variable setup for API Mode.

## Standard (`png`) models

| Provider | API Key Env | Model ID | Label | Default |
| --- | --- | --- | --- | --- |
| OpenAI (`openai`) | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst` | GPT Image 2.6 Sunburst | yes |
| OpenAI (`openai`) | `OPENAI_API_KEY` | `gpt-image-2.6-flare` | GPT Image 2.6 Flare |  |
| Gemini (`gemini`) | `GEMINI_API_KEY` | `gemini-nano-banana-3` | Gemini Nano Banana 3 | yes |
| Gemini (`gemini`) | `GEMINI_API_KEY` | `gemini-nano-banana-2.1` | Gemini Nano Banana 2.1 |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `microsoft/mai-image-2.7` | MAI-Image-2.7 | yes |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `bytedance-seed/seedream-5-5` | Seedream 5.5 |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `black-forest-labs/flux-3-1-image` | FLUX 3.1 Image |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-flash-v2` | Recraft V4.1 Flash V2 |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector` | Recraft V4.1 Vector |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `sourceful/riverflow-v2.6-pro` | Riverflow V2.6 Pro |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `qwen/qwen-image-2.1-pro` | Qwen Image 2.1 Pro |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `google/gemini-nano-banana-3` | Nano Banana 3 |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `openai/gpt-image-2.6-sunburst` | GPT Image 2.6 Sunburst |  |

## Static Vector (`svg`) models

| Provider | API Key Env | Model ID | Label | Default |
| --- | --- | --- | --- | --- |
| OpenAI (`openai`) | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst` | GPT Image 2.6 Sunburst | yes |
| OpenAI (`openai`) | `OPENAI_API_KEY` | `gpt-image-2.6-flare` | GPT Image 2.6 Flare |  |
| Gemini (`gemini`) | `GEMINI_API_KEY` | `gemini-nano-banana-3` | Gemini Nano Banana 3 | yes |
| Gemini (`gemini`) | `GEMINI_API_KEY` | `gemini-nano-banana-2.1` | Gemini Nano Banana 2.1 |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector` | Recraft V4.1 Vector | yes |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `google/gemini-nano-banana-3` | Nano Banana 3 |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `openai/gpt-image-2.6-sunburst` | GPT Image 2.6 Sunburst |  |

Static Vector (`svg`) uses the curated list above only; OpenRouter dynamic discovery is disabled for vector output.

## GIF and Animated GIF (`gif`, `animated-gif`) models

| Provider | API Key Env | Model ID | Label | Default |
| --- | --- | --- | --- | --- |
| OpenAI (`openai`) | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst` | GPT Image 2.6 Sunburst | yes |
| OpenAI (`openai`) | `OPENAI_API_KEY` | `gpt-image-2.6-flare` | GPT Image 2.6 Flare |  |
| Gemini (`gemini`) | `GEMINI_API_KEY` | `gemini-nano-banana-3` | Gemini Nano Banana 3 | yes |
| Gemini (`gemini`) | `GEMINI_API_KEY` | `gemini-nano-banana-2.1` | Gemini Nano Banana 2.1 |  |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `google/gemini-nano-banana-3` | Nano Banana 3 | yes |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` | `openai/gpt-image-2.6-sunburst` | GPT Image 2.6 Sunburst |  |

GIF and Animated GIF (`gif`, `animated-gif`) use the curated list above only; OpenRouter dynamic discovery is disabled for GIF output.

## OS-aware Python commands and status check

Use the Python command appropriate for your OS when invoking `scripts/visualkan_runtime.py`:

- **macOS / Linux / WSL**: `python3 "<this skill's own directory>/scripts/visualkan_runtime.py" status --mode <standard|vector|gif>`
- **Windows PowerShell**: `python "<this skill's own directory>/scripts/visualkan_runtime.py" status --mode <standard|vector|gif>` (or `py -3 ...`; avoid broken Microsoft Store `python3` alias stubs)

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

User defaults are read-only environment variables configured manually outside the skill (`VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` for `png`; `VISUALKAN_VECTOR_GIF_PROVIDER` and `VISUALKAN_VECTOR_GIF_MODEL` for `svg`, `gif`, and `animated-gif`):

### Windows PowerShell

```powershell
# Standard (png)
$env:VISUALKAN_STANDARD_PROVIDER = "<provider>"
$env:VISUALKAN_STANDARD_MODEL = "<model-id>"

# Vector / GIF (svg, gif, animated-gif)
$env:VISUALKAN_VECTOR_GIF_PROVIDER = "<provider>"
$env:VISUALKAN_VECTOR_GIF_MODEL = "<model-id>"
```

For permanent setup on Windows, add these under **Edit environment variables for your account**.

### macOS (`~/.zshrc`)

```zsh
# Standard (png)
export VISUALKAN_STANDARD_PROVIDER="<provider>"
export VISUALKAN_STANDARD_MODEL="<model-id>"

# Vector / GIF (svg, gif, animated-gif)
export VISUALKAN_VECTOR_GIF_PROVIDER="<provider>"
export VISUALKAN_VECTOR_GIF_MODEL="<model-id>"
```

### Linux (`~/.bashrc`)

```bash
# Standard (png)
export VISUALKAN_STANDARD_PROVIDER="<provider>"
export VISUALKAN_STANDARD_MODEL="<model-id>"

# Vector / GIF (svg, gif, animated-gif)
export VISUALKAN_VECTOR_GIF_PROVIDER="<provider>"
export VISUALKAN_VECTOR_GIF_MODEL="<model-id>"
```

## Runtime CLI capabilities

`scripts/visualkan_runtime.py` supports:
- `--quality draft|standard|high` for OpenAI image generation
- `--frame XofY` for `multi-frame` output filenames (for example `_f1of4`)
- `--prompt-file -` to read the prompt from stdin
- `--delete-prompt-file` to delete a temporary prompt file automatically after reading
- `validate-prompt` subcommand (for example `validate-prompt --prompt-file -`) to verify word count, required headers, and bracket leaks before generating
- `sanitize-svg` subcommand (for example `sanitize-svg --input-file - --output "<output-dir>" --prefix "<prefix>"`) to sanitize and write standalone SVG XML safely with exclusive-create guards
