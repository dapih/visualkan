[Home](../README.md) · **Quick Start** · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md) · **EN** | [ID](id/quick-start.md)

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

- If you use Antigravity, Codex CLI, ChatGPT Desktop, or enterprise/API-key Gemini CLI, you are ready. Auto Mode uses your AI agent's built-in image generator with no API key. Note that consumer/individual Gemini CLI tiers ended on June 18, 2026 in favor of Antigravity CLI (`agy`).
- If you use Claude Code, OpenCode, Cursor, or another AI agent without a built-in image tool, set one API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`) as an environment variable before starting your AI agent. See [Installation and configuration](installation.md#image-generation-setup).

## 3. Start the skill

In your AI agent chat, type:

```text
/visualkan-whiteboard Explain how DNS resolution works
```

## 4. Complete the 1 to 3 turn interview wizard

The skill runs a short step-by-step wizard (never dumping every setting at once) before building the prompt or generating anything. Any option you already mentioned is skipped automatically, and defaults sit first on every question.

### Part 1: Wizard settings (1 to 2 short turns)

In AI agents with interactive tabs, your AI agent shows up to 3 unanswered questions per turn (or asks 1 focused question at a time in plain text). For example, Turn 1 covers Canvas and Format:

```text
1. Output format: png (Recommended), svg
2. Size and orientation: Landscape 1536x1024 (Recommended), Portrait 1024x1536, Square 1024x1024
```

Turn 2 covers Feel, Scope, and Output:

```text
1. Draw feel: normal (Recommended), sketch, polished
2. Information density: moderate (5 to 7, Recommended), simple (3 to 4), detailed (8 to 12)
3. Frame mode: single (Recommended), multi-frame (3 to 5 progressive frames)
```

Reply `Use defaults` at any turn to skip ahead to Content Analysis if your topic already has enough detail, or adjust any setting in plain language such as `Use sketch draw feel`.

### Part 2: Adaptive brainstorming (optional final turn)

If the topic needs focus or is too dense for one image, your AI agent asks 1 to 3 targeted questions with recommended options. For DNS resolution, it might ask:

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
- Read the [User guide](user-guide.md) and [Parameters reference](parameters.md) to explore all six styles, `theme`, `fidelity`, `layout`, and output language options. Those guides also cover companion Markdown briefs, SVG output, style-aware `multi-frame` modes, switching from Auto Mode to API Mode, and OpenRouter model discovery.
