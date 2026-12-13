[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · **FAQ**

# Frequently asked questions

Answers to common questions about installing, configuring, and running Visualkan.

## Do I need Python installed?

Only if you use **API Mode** (or run `sanitize-svg` for LLM-authored SVG output). You do **not** need Python to install Visualkan skills, and you do **not** need Python in **Auto Mode** (Antigravity, Gemini CLI, or Codex / ChatGPT Desktop). Opt-in companion Markdown briefs use `visualkan_runtime.py write-brief` when Python is installed and fall back to native `Write` in Auto Mode when Python is absent.

Agent harnesses do not install Python automatically when you install the harness. Most macOS and Linux systems already include Python 3, while Windows users running API Mode can install Python 3.10+ from [python.org/downloads](https://www.python.org/downloads/). Visualkan's script uses only the Python standard library, so zero `pip install` steps are needed.

## Do I need an API key to use Visualkan?

No, if you use **Antigravity**, **Gemini CLI**, or **Codex / ChatGPT Desktop**. Those agent harnesses use **Auto Mode**, which calls the agent harness's built-in image tool at no extra API charge. You only need an API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) in agent harnesses without a built-in image tool, such as Claude Code, OpenCode, Cursor, or Pi, or when you want to pick a specific API model.

## Can I install just one style instead of all six?

Yes. Every skill in `skills/` is standalone with zero cross-skill dependencies. Run `npx skills add dapih/visualkan -s visualkan-whiteboard` (or replace `visualkan-whiteboard` with any of the six skill names) to install only what you need.

## What happened to `visualkan-wizard` and `--style` CLI flags?

Both were retired in `v0.1.0`. Typing command flags inside chat is awkward for non-technical users, and maintaining a separate wizard skill doubled the setup steps. Every standalone skill now includes a two-part interactive interview directly inside its workflow, and still lets you pre-fill choices in plain language.

## Why does Visualkan ask questions before generating?

Image models draw whatever you specify and guess everything you leave vague. Asking deterministic options plus 1 to 3 targeted clarifying questions prevents wasted image calls, catches dense topics that work better as a 3 to 5 frame series (`progressive-build`, `slide-deck`, or `user-flow`), and shows you the confirmation plan before building the prompt or spending API credits. If your input is ready and defaults fit, reply `"use defaults"` in Part 1 to skip straight to Content Analysis and Confirmation.

## Can Visualkan read my project files, codebase, or URLs?

- **Files and codebases:** Yes, once they are in chat. Ask your agent harness to read or summarize them in the same turn (for example, `Read docs/api-spec.md, then /visualkan-diagram the auth flow`), or attach the file using your agent harness's file mention.
- **Why you must share them first:** This is a deliberate security boundary, not a missing feature. Visualkan restricts its own `Read` access to its internal template files so a skill cannot silently scan your workspace or pull `.env` secrets into an external image prompt.
- **What happens if you forget:** Nothing breaks. If you pass only a bare file path or folder name, the skill pauses in Step 0 and asks you to let your agent harness read or paste the content into chat first.
- **URLs:** Visualkan skills cannot fetch web pages directly because `visualkan_runtime.py` only contacts the three image API endpoints. If your agent harness has web browsing or fetch tools, ask it to fetch and summarize the URL into chat first, then run a Visualkan skill on that summary (or paste the page text directly).

## Can I prompt in one language and render labels in another?

Yes. All six skills include an output text language step during the interview (not a separate CLI flag or config file key). By default, rendered labels match your input language. Mention another language in plain language inside your prompt or interview reply (for example, asking for English labels from Indonesian notes) to override it.

## Which API provider and model should I pick first?

- For **OpenAI**: start with the default `gpt-image-2.6-sunburst`.
- For **Gemini**: start with the default `gemini-nano-banana-3` (Google AI Studio often provides a free tier to try).
- For **OpenRouter**: start with `microsoft/mai-image-2.7` for `png` (`standard` mode), `recraft/recraft-v4.1-vector` for `svg` (`vector` mode), or `google/gemini-nano-banana-3` for `gif` and `animated-gif` (`gif` mode). Use OpenRouter's live discovery during the interview for `png` if you want to compare prices and newer models.

## How much does generating an image cost?

- **Auto Mode**: Included in your Antigravity, Gemini, or ChatGPT/Codex plan.
- **API Mode**: Billed per image by OpenAI, Google, or OpenRouter at their current rates. Running `multi-frame` mode validates every prompt before spending credits and runs 3 to 5 calls concurrently (`batch-generate` in API Mode, or parallel native calls in Auto Mode when supported), always shown in the Confirmation Gate before any prompt is constructed. On OpenAI, you can iterate at lower cost using `--quality draft` (`medium`) before rendering a final `--quality high` image. OpenRouter live discovery displays per-model pricing before you choose.

## What data leaves my machine when I use API Mode?

Visualkan sends only the constructed visual prompt to the chosen provider's HTTPS endpoint (`api.openai.com`, `generativelanguage.googleapis.com`, or `openrouter.ai`). Skills operate strictly on content shared in conversation, skip secrets and `.env` values, and require your approval on the exact endpoint, model, and call count in the Confirmation Gate before building or sending any prompt. When you choose OpenRouter, OpenRouter routes the prompt to the third-party provider hosting that model.

## Can Visualkan generate SVG vector files and animated GIFs?

Yes. Pick `svg`, `gif`, or `animated-gif` during Part 1 of the interview:

- **`svg` (`vector` mode)**: Routes OpenRouter to `recraft/recraft-v4.1-vector` by default and strips unsafe XML via `sanitize_svg`. For structured styles (`diagram`, `structured` mindmaps, and `mockup` wireframes), your agent harness can also author deterministic SVG directly and save it through `visualkan_runtime.py sanitize-svg` at zero API cost.
- **`gif` and `animated-gif` (`gif` mode)**: Routes OpenRouter to `google/gemini-nano-banana-3` by default (`recraft/recraft-v4.1-vector` is excluded because it outputs SVG rather than GIF frames). For `animated-gif`, the runtime counts GIF image descriptor blocks (`count_gif_frames`) and rejects single-frame static GIFs.
- **Auto Mode note**: Built-in agent harness image tools usually output raster PNG or WebP images; if you pick `svg`, `gif`, or `animated-gif` in Auto Mode, Visualkan warns you and offers switching to API Mode or `png`.

## Can I switch from Auto Mode to API Mode on Antigravity, Gemini CLI, or Codex?

Yes. Ensure Python 3.10+ and your target provider's API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) are set in your environment, then ask for API Mode and the provider or model in your prompt (for example, `Switch to API Mode with OpenAI gpt-image-2.6-sunburst`), in Part 1 of the interview, or at the Step 4 Confirmation Gate.

## What happens if my subscription quota or API credits run out mid-run?

Visualkan never silently auto-switches providers or billing accounts, because that would bypass Step 4 billing and data-transfer consent. Instead, it prints the error verbatim, keeps your approved Content Analysis and prompt intact, checks available alternatives (`visualkan_runtime.py status` or Auto Mode), and asks you to confirm a manual switch before retrying only the failed generation step. On partial `batch-generate` failures, already-saved frames remain on disk so only the failed frame(s) need retrying with the same `--timestamp`.

## Where are saved images and model preferences stored?

- **Images**: Saved in `<workspace>/visualkan-output/` when a workspace is open, or in the output folder you approve during confirmation when no workspace is open, named `<prefix>_<yyyymmdd>_<hhmmss>.<ext>` (or `<prefix>_<yyyymmdd>_<hhmmss>_fXofY.<ext>` for `--frame` series runs and single-frame retries).
- **Companion Markdown briefs (opt-in)**: When you choose `image + markdown brief`, Visualkan writes one `<prefix>_<yyyymmdd>_<hhmmss>.md` file per run in the same folder (listing every frame filename on multi-frame runs) with your prompt, referenced file names only, parameters, visual spec, final prompt(s), agent harness, LLM/image model, and created date.
- **Default model preferences**: Controlled by four optional read-only environment variables (`VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_GIF_PROVIDER`, and `VISUALKAN_VECTOR_GIF_MODEL`) that you manage yourself outside Visualkan. `VISUALKAN_VECTOR_GIF_*` applies to both `vector` and `gif` modes; avoid setting `VISUALKAN_VECTOR_GIF_MODEL` to `recraft/recraft-v4.1-vector` if you also generate `gif` or `animated-gif` on OpenRouter.

## How do I update or uninstall Visualkan?

- **Update via `npx skills`**: Run `npx skills update`.
- **Update via Claude Code plugin**: Run `/plugin update visualkan@visualkan`.
- **Uninstall**: Delete the `visualkan-*` folder(s) from your agent harness's skills directory (for example `.claude/skills/visualkan-whiteboard/` or `~/.agents/skills/visualkan-whiteboard/`).
