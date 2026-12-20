[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · **FAQ** · **EN** | [ID](id/faq.md)

# Frequently asked questions

Find answers to common questions about installing, configuring, and running Visualkan.

## Do I need Python installed?

Only if you use API Mode, or run `sanitize-svg` for LLM-written SVG output. You do not need Python to install Visualkan skills, and you do not need Python in Auto Mode on Antigravity, Codex CLI, ChatGPT Desktop, or enterprise/API-key Gemini CLI. Companion Markdown briefs use `visualkan_runtime.py write-brief` when Python is installed and fall back to native `Write` in Auto Mode when Python is absent.

AI agents do not install Python automatically. Most macOS and Linux systems already include Python 3, while Windows users running API Mode can install Python 3.10 or later from [python.org/downloads](https://www.python.org/downloads/). Visualkan's script uses only the Python standard library, so no `pip install` steps are needed.

## Do I need an API key to use Visualkan?

No, if you use Antigravity, Codex CLI, ChatGPT Desktop, or enterprise/API-key Gemini CLI. Those AI agents use Auto Mode, which calls the agent's built-in image tool at no extra API charge. You only need an API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) in AI agents without a built-in image tool, such as Claude Code, OpenCode, Cursor, or Pi, or when you want to pick a specific API model.

## Can I install just one style instead of all six?

Yes. Every skill in `skills/` is standalone with zero cross-skill dependencies. Run `npx skills add dapih/visualkan -s visualkan-whiteboard`, or replace `visualkan-whiteboard` with any of the six skill names, to install only what you need.

## What happened to `visualkan-wizard` and `--style` CLI flags?

Both were retired in `v0.1.0`. Typing command flags inside chat is awkward for non-technical users, and maintaining a separate wizard skill doubled the setup steps. Every standalone skill now includes a two-part interactive interview inside its workflow, and still lets you pre-fill choices in plain language.

## Why does Visualkan ask questions before generating?

Image models draw whatever you specify and guess everything you leave vague. Asking deterministic options plus 1 to 3 targeted clarifying questions prevents wasted image calls and catches dense topics that work better as a 3 to 5 frame `progressive-build`, `slide-deck`, or `user-flow` series. It also shows you the confirmation plan before building the prompt or spending API credits. If your input is ready and defaults fit, reply `"use defaults"` in Part 1 to skip to Content Analysis and Confirmation.

## Can Visualkan read my project files, codebase, or URLs?

- **Files and codebases.** Yes, once they are in chat. Ask your AI agent to read or summarize them in the same turn, such as `Read docs/api-spec.md, then /visualkan-diagram the auth flow`, or attach the file using your AI agent's file mention.
- **Why you must share them first.** This is a deliberate security boundary. Visualkan restricts its own `Read` access to its internal template files so a skill cannot scan your workspace or pull `.env` secrets into an external image prompt.
- **What happens if you forget.** Nothing breaks. If you pass only a bare file path or folder name, the skill pauses in Step 0 and asks you to let your AI agent read or paste the content into chat first.
- **URLs.** Visualkan skills cannot fetch web pages because `visualkan_runtime.py` only contacts the three image API endpoints. If your AI agent has web browsing or fetch tools, ask it to fetch and summarize the URL into chat first, then run a Visualkan skill on that summary or paste the page text.

## Can I prompt in one language and render labels in another?

Yes. All six skills include an output language step during the interview rather than a separate CLI flag or config file key. By default, rendered labels match your input language. Mention another language in plain text inside your prompt or interview reply, such as asking for English labels from Indonesian notes, to override it.

## Which API provider and model should I pick first?

- **OpenAI.** Start with the default `gpt-image-2.6-sunburst`.
- **Gemini.** Start with the default `gemini-nano-banana-3`. Google AI Studio often provides a free tier to try.
- **OpenRouter.** Start with `bytedance-seed/seedream-5-5` for `png` (`standard` mode) or `recraft/recraft-v4.1-vector` for `svg` (`vector` mode). Use OpenRouter's live discovery during the interview for `png` if you want to compare prices and newer models.

## How much does generating an image cost?

- **Auto Mode.** Included in your Antigravity, ChatGPT, Codex, or enterprise Gemini plan.
- **API Mode.** OpenAI, Google, and OpenRouter bill per image or token at their current API rates (separate from consumer chat subscriptions). Running `multi-frame` mode validates every prompt before spending credits and runs 3 to 5 calls concurrently (`batch-generate` in API Mode, or parallel native calls in Auto Mode when supported). The Confirmation Gate always shows the call count before any prompt is constructed. `--quality` supports `draft`, `standard`, and `high` (default). OpenAI maps `draft` to `low`, `standard` to `medium`, and `high` to `high`. OpenRouter maps `--quality` per model using `quality_tiers` (mapping `standard` to `high` on `black-forest-labs/flux-3-1-image` with a stderr note, and omitting `quality` on models without quality tiers). Gemini ignores `--quality` with a stderr note. OpenRouter live discovery displays per-model pricing before you choose.

## What data leaves my machine when I use API Mode?

Visualkan sends only the constructed visual prompt (and any explicitly passed `--ref` reference image) to the chosen provider's HTTPS endpoint (`api.openai.com/v1/images/generations` or `/v1/images/edits` with `--ref`, `generativelanguage.googleapis.com`, or `openrouter.ai`). Skills use only content shared in conversation, skip secrets and `.env` values, and require your approval on the exact endpoint, model, and call count in the Confirmation Gate before building or sending any prompt. When you choose OpenRouter, it routes the prompt to the third-party provider hosting that model.

## Can Visualkan generate SVG vector files or animated GIFs?

Visualkan supports `png` and `svg` only. Animated GIF and static GIF output were removed in `v0.1.7`.

- **`svg` (`vector` mode).** Routes OpenRouter to `recraft/recraft-v4.1-vector` by default and strips unsafe XML/CSS/URIs with strict allowlist checks in `sanitize_svg`. For `diagram`, `structured` mindmaps, and `mockup` wireframes, your AI agent can also write deterministic SVG and save it through `visualkan_runtime.py sanitize-svg` at zero API cost.
- **Auto Mode note.** Built-in AI agent image tools usually output raster PNG or WebP images. If you pick `svg` in Auto Mode, Visualkan warns you and offers switching to API Mode, opt-in LLM-authored SVG, or `png`.

## Can I switch between Auto Mode and API Mode?

- **Auto Mode to API Mode (Antigravity, Codex CLI, ChatGPT Desktop).** Yes. Ensure Python 3.10 or later and your target provider's API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) are set in your environment, then ask for API Mode, a provider, or a specific model (such as `Use Nano Banana 2.1`). If no key is set, Visualkan pauses with setup instructions and asks whether to configure a key or stay in Auto Mode rather than switching silently.
- **API-only agents to Auto Mode (Claude Code, OpenCode, Cursor, Pi).** These agents do not include a built-in image tool. If you ask for Auto Mode there, Visualkan informs you transparently instead of billing an API key silently, and offers API Mode or zero-cost LLM-authored SVG where supported.

## What happens if my subscription quota or API credits run out mid-run?

Visualkan never silently auto-switches providers or billing accounts, because that would bypass Step 4 billing and data-transfer consent. Instead, it prints the error verbatim and keeps your approved Content Analysis and prompt intact. It checks available alternatives (`visualkan_runtime.py status` or Auto Mode) and asks you to confirm a manual switch before retrying only the failed generation step. On partial `batch-generate` failures, completed frames remain on disk so you only retry the failed frames with the same `--timestamp`.

## Where are saved images and model preferences stored?

- **Images.** Saved in `<workspace>/visualkan-output/` when a workspace is open, or in the output folder you approve during confirmation when no workspace is open. Files follow `<prefix>_<yyyymmdd>_<hhmmss>.<ext>`, or `<prefix>_<yyyymmdd>_<hhmmss>_fXofY.<ext>` for `--frame` series runs and single-frame retries.
- **Companion Markdown briefs.** When you choose `image + markdown brief`, Visualkan writes one `<prefix>_<yyyymmdd>_<hhmmss>.md` file per run in the same folder, listing every frame filename on multi-frame runs. It stores run metadata (`created_at`, `style`, `agent_harness`, `llm_model`, `route`, `provider`, `image_model`) in double-quoted YAML frontmatter, and keeps outputs, your prompt, referenced file names only, the parameters table, visual spec, and final prompts in the Markdown body.
- **Default model preferences.** Controlled by four optional read-only environment variables (`VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_PROVIDER`, and `VISUALKAN_VECTOR_MODEL`) that you manage outside Visualkan. Legacy `VISUALKAN_VECTOR_GIF_*` variables were removed in `v0.1.8`.
- **Curated themes and zero-API SVG re-theming.** All six skills bundle 4 WCAG-compliant theme presets (`editorial-slate`, `warm-studio`, `nordic-blueprint`, `high-contrast-mono`) under `references/themes/`. Swap SVG palettes with zero API calls using `visualkan_runtime.py retheme-svg`.

## How do I update or uninstall Visualkan?

- **Update with `npx skills`.** Run `npx skills update`.
- **Update as a Claude Code plugin.** Run `/plugin update visualkan@visualkan`.
- **Uninstall.** Delete the `visualkan-*` folders from your AI agent's skills directory, such as `.claude/skills/visualkan-whiteboard/` or `~/.agents/skills/visualkan-whiteboard/`.
