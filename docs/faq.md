[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Troubleshooting](troubleshooting.md) · **FAQ**

# Frequently asked questions

Answers to common questions about installing, configuring, and running Visualkan.

## Do I need Python installed?

Only if you use **API Mode** (or run `sanitize-svg` for LLM-authored SVG output). You do **not** need Python to install Visualkan skills, and you do **not** need Python in **Auto Mode** (Antigravity, Gemini CLI, or Codex / ChatGPT Desktop).

AI assistants do not install Python automatically when you install the assistant. Most macOS and Linux systems already include Python 3, while Windows users running API Mode can install Python 3.10+ from [python.org/downloads](https://www.python.org/downloads/). Visualkan's script uses only the Python standard library, so zero `pip install` steps are needed.

## Do I need an API key to use Visualkan?

No, if you use **Antigravity**, **Gemini CLI**, or **Codex / ChatGPT Desktop**. Those AI assistants use **Auto Mode**, which calls the assistant's built-in image tool at no extra API charge. You only need an API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) in assistants without a built-in image tool, such as Claude Code, OpenCode, Cursor, or Pi, or when you want to pick a specific API model.

## Can I install just one style instead of all six?

Yes. Every skill in `skills/` is standalone with zero cross-skill dependencies. Run `npx skills add dapih/visualkan -s visualkan-whiteboard` (or replace `visualkan-whiteboard` with any of the six skill names) to install only what you need.

## What happened to `visualkan-wizard` and `--style` CLI flags?

Both were retired in `v0.1.0`. Typing command flags inside chat is awkward for non-technical users, and maintaining a separate wizard skill doubled the setup steps. Every standalone skill now includes a two-part interactive interview directly inside its workflow, and still lets you pre-fill choices in plain English.

## Why does Visualkan ask questions before generating?

Image models draw whatever you specify and guess everything you leave vague. Asking deterministic options plus 1 to 3 targeted clarifying questions prevents wasted image calls, catches dense topics that work better as a 3 to 5 frame series (`progressive-build`, `slide-deck`, or `user-flow`), and shows you the confirmation plan before building the prompt or spending API credits. If your input is ready and defaults fit, reply `"use defaults"` in Part 1 to skip straight to Content Analysis and Confirmation.

## Can I prompt in one language and render labels in another?

Yes. All six skills support an output `language` setting. By default, rendered text matches your conversation language; mention another language in plain English (for example, asking for English labels from Indonesian notes) to override it.

## Which API provider and model should I pick first?

- For **OpenAI**: start with the default `gpt-image-2.6-sunburst`.
- For **Gemini**: start with the default `gemini-nano-banana-3` (Google AI Studio often provides a free tier to try).
- For **OpenRouter**: start with `microsoft/mai-image-2.7` for `png` (`standard` mode), `recraft/recraft-v4.1-vector` for `svg` (`vector` mode), or `google/gemini-nano-banana-3` for `gif` and `animated-gif` (`gif` mode). Use OpenRouter's live discovery during the interview for `png` if you want to compare prices and newer models.

## How much does generating an image cost?

- **Auto Mode**: Included in your Antigravity, Gemini, or ChatGPT/Codex plan.
- **API Mode**: Billed per image by OpenAI, Google, or OpenRouter at their current rates. Running `multi-frame` mode makes 3 to 5 separate calls per run, always shown in the Confirmation Gate before any prompt is constructed. On OpenAI, you can iterate at lower cost using `--quality draft` (`medium`) before rendering a final `--quality high` image. OpenRouter live discovery displays per-model pricing before you choose.

## What data leaves my machine when I use API Mode?

Visualkan sends only the constructed visual prompt to the chosen provider's HTTPS endpoint (`api.openai.com`, `generativelanguage.googleapis.com`, or `openrouter.ai`). Skills operate strictly on content shared in conversation, skip secrets and `.env` values, and require your approval on the exact endpoint, model, and call count in the Confirmation Gate before building or sending any prompt. When you choose OpenRouter, OpenRouter routes the prompt to the third-party provider hosting that model.

## Can Visualkan generate SVG vector files and animated GIFs?

Yes. Pick `svg`, `gif`, or `animated-gif` during Part 1 of the interview:

- **`svg` (`vector` mode)**: Routes OpenRouter to `recraft/recraft-v4.1-vector` by default and strips unsafe XML via `sanitize_svg`. For structured styles (`diagram`, `structured` mindmaps, and `mockup` wireframes), your assistant can also author deterministic SVG directly and save it through `visualkan_runtime.py sanitize-svg` at zero API cost.
- **`gif` and `animated-gif` (`gif` mode)**: Routes OpenRouter to `google/gemini-nano-banana-3` by default (`recraft/recraft-v4.1-vector` is excluded because it outputs SVG rather than GIF frames). For `animated-gif`, the runtime counts GIF image descriptor blocks (`count_gif_frames`) and rejects single-frame static GIFs.
- **Auto Mode note**: Built-in assistant image tools usually output raster PNG or WebP images; if you pick `svg`, `gif`, or `animated-gif` in Auto Mode, Visualkan warns you and offers switching to API Mode or `png`.

## Where are saved images and model preferences stored?

- **Images**: Saved in `<workspace>/visualkan-output/` when a workspace is open, or in the output folder you approve during confirmation when no workspace is open, named `<prefix>_<yyyymmdd>_<hhmmss>.<ext>` (or `<prefix>_<yyyymmdd>_<hhmmss>_fXofY.<ext>` for `--frame` series runs and single-frame retries).
- **Default model preferences**: Controlled by four optional read-only environment variables (`VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_GIF_PROVIDER`, and `VISUALKAN_VECTOR_GIF_MODEL`) that you manage yourself outside Visualkan. `VISUALKAN_VECTOR_GIF_*` applies to both `vector` and `gif` modes; avoid setting `VISUALKAN_VECTOR_GIF_MODEL` to `recraft/recraft-v4.1-vector` if you also generate `gif` or `animated-gif` on OpenRouter.

## How do I update or uninstall Visualkan?

- **Update via `npx skills`**: Run `npx skills update`.
- **Update via Claude Code plugin**: Run `/plugin update visualkan@visualkan`.
- **Uninstall**: Delete the `visualkan-*` folder(s) from your assistant's skills directory (for example `.claude/skills/visualkan-whiteboard/` or `~/.agents/skills/visualkan-whiteboard/`).
