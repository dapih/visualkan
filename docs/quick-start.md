[Home](../README.md) · **Quick Start** · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md)

# Quick start

Install a skill and save your first visual explanation in about five minutes.

## What you will build

You will install `visualkan-whiteboard`, walk through its interview on how DNS resolution works, approve the visual plan before the prompt is built, and inspect the generated image in `visualkan-output/`.

## 1. Install one skill

Open a terminal in your project folder and install the whiteboard skill:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
```
If your operating system reports that `npx` is not found, install [Node.js](https://nodejs.org/en/download) and run the command again.

If you prefer installing from inside your AI agent or installing all six skills at once, see [Installation and configuration](installation.md).

## 2. Check your generation mode

- If you use Antigravity, Gemini CLI, Codex CLI, or ChatGPT Desktop, you are ready. Auto Mode uses your AI agent's built-in image generator with no API key.
- If you use Claude Code, OpenCode, Cursor, or another AI agent without a built-in image tool, set one API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) as an environment variable before starting your AI agent. See [Installation and configuration](installation.md#image-generation-setup).

## 3. Start the skill

In your AI agent chat, type:

```text
/visualkan-whiteboard Explain how DNS resolution works
```

## 4. Complete the two-part interview

The skill runs a short interview before building the prompt or generating anything.

### Part 1: Deterministic options

Your AI agent asks you to confirm core settings, with defaults marked:

```text
1. Output format: png (default), svg, gif, animated-gif
2. Size and orientation: Landscape 1536x1024 (default), Portrait 1024x1536, Square 1024x1024
3. Draw feel: sketch, normal (default), polished
4. Information density: simple (3 to 4 sections), moderate (5 to 7, default), detailed (8 to 12)
5. Frame mode: single (default), multi-frame (3 to 5 progressive frames)
6. Output language: Matches your input language (default)
7. Output: image only (default), image + markdown brief
```

Reply `Use defaults` to skip to Content Analysis if your topic already has enough detail, or name any changes you want, such as `Use sketch draw feel`.

### Part 2: Adaptive brainstorming

Next, your AI agent asks 1 to 3 targeted questions about your audience and content, each with a recommended option. For DNS resolution, it might ask:

```text
1. Who is the main reader?
   Recommended: Developers learning web fundamentals.
2. Should we trace a single lookup from browser cache to authoritative nameserver in 6 steps?
   Recommended: Yes, 6 sequential steps.
```

Reply `Accept recommendations` or adjust the scope in plain language.

## 5. Review and approve the confirmation plan (Step 4)

Your AI agent reads `references/style-template.md`, writes a 7-field Content Analysis, and shows a confirmation block before constructing the 300+ word image prompt or spending any API credits:

```text
Style: visualkan-whiteboard     Options: none
Format: png                     Language: English
Size: 1536x1024                 Draw feel: normal
Density: moderate               Frames: 1
Output: image only
API calls: 0 (Auto Mode)        Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: How a browser translates a domain name into an IP address through four DNS servers.
Sections: 1. Browser & OS Cache, 2. Recursive Resolver, 3. Root Nameserver, 4. TLD Nameserver, 5. Authoritative Nameserver, 6. IP Returned
```

Reply `Confirm`, or ask to change a section title or model first.

## 6. Inspect your saved image and run visual check

After you approve, your AI agent builds and validates the prompt and saves the finished image inside your project folder:

```text
visualkan-output/whiteboard_20261212_011530.png
```

It then prints a structured summary. On vision-capable AI agents, it also checks the rendered image for label accuracy so you can tweak one detail or frame if needed. Open that file to inspect your whiteboard illustration.

## Next steps

- Visualize an existing Markdown document or codebase by asking your AI agent to read the file first, then running `/visualkan-diagram` or `/visualkan-infographic`.
- Read the [User guide](user-guide.md) and [Parameters reference](parameters.md) to explore all six styles, `theme`, `fidelity`, `layout`, and output language options. Those guides also cover companion Markdown briefs, SVG and GIF output, style-aware `multi-frame` modes, switching from Auto Mode to API Mode, and OpenRouter model discovery.
