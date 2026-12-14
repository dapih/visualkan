## Interview and brainstorming flow

Gather intent, settings, and content from this conversation before generating anything. Never invent facts, metrics, or claims.

### Step 0: Read input and detect Mermaid

Work strictly from content already shared in chat. Reserve `Read` for `<skill-dir>/references/style-template.md` and `<skill-dir>/references/api-models.md` (resolve `<skill-dir>` from where this skill loaded, using forward slashes). If given only a bare file path or folder name not yet read into chat, ask the user to read or paste it first.

Pre-fill any choices the user already stated in plain text (orientation, size, draw feel, density, frame mode, output format, style options, output text language defaulting to the input language, generation route, provider, model, and output files) and ask only what remains unset.

If the input contains Mermaid syntax (`flowchart`, `graph`, `sequenceDiagram`, `classDiagram`, `stateDiagram`, `erDiagram`, `gantt`, `pie`, `mindmap`, `timeline`, or a `mermaid` block), parse it first:
1. Strip `%%` comments and `classDef` or `style` directives.
2. Convert `<br/>` tags to line breaks while keeping node and edge labels verbatim.
3. Extract the title, every node (ID, label, shape), every edge (source, target, arrow style, verbatim label), subgraphs, participants, fields, and dates.
4. Pre-fill orientation when unset: `LR` or `RL` or 4+ sequence actors maps to `1536x1024`; tall `TD` or `TB` maps to `1024x1536`.

### Step 1: Part 1 deterministic options (wizard flow)

Run a calm, step-by-step wizard instead of dumping all 8 or 9 options at once. Ask **only unanswered questions** (skip anything already pre-filled in Step 0), and place the default or recommended option first on every question (marked `(Recommended)` or `(default)`).

**Fast-path rule**: If the user already specified choices or replies `"use defaults"` (or `"accept all defaults"`) on any turn, skip remaining Part 1 and Part 2 questions when the content meets the density floor (`simple` 3, `moderate` 5, `detailed` 8), and jump to Step 3 and Step 4. Mention on the first interview turn that the user can reply `"use defaults"` at any time.

**Wizard delivery mode**:
- **Interactive tabbed question tool available** (`ask_question` or `AskUserQuestion`): Send remaining unset Part 1 questions in **1 to 2 compact tabbed turns** of **at most 3 questions per turn**, so each tab presents one focused question with its default/recommended option first.
- **Plain-text chat (no interactive question tool)**: Ask **1 focused question at a time** when 1 to 3 unset items remain, or group into **1 to 2 short steps** of at most 2 to 3 closely related options per turn with defaults marked so the entire interview finishes in **1 to 3 turns total**.

**Wizard step A (Style & Canvas)**:
1. **Style options** (if listed in `## Style defaults`: `variant`, `device`, `theme`, `fidelity`, or `layout`; always ask `device` before `size` on `visualkan-mockup`).
2. **Output format**: `png` (default), `svg`, `gif`, or `animated-gif`. In Auto Mode, warn that native image tools typically return raster PNG or WebP rather than SVG or GIF, and offer API Mode or `png`.
3. **Size and orientation**: Style or Device default, Landscape (`1536x1024`), Portrait (`1024x1536`), or Square (`1024x1024`).

**Wizard step B (Feel, Scope & Output)**:
4. **Draw feel**: `normal` (default), `sketch`, or `polished`.
5. **Information density**: `simple` (3 to 4), `moderate` (5 to 7), or `detailed` (8 to 12); default from `## Style defaults`.
6. **Frame mode**: `single` (default) or `multi-frame` (3 to 5 frames using the style's `multi-frame` mode).
7. **Output**: `image only` (default) or `image + markdown brief` (opt-in; saves `<prefix>_<timestamp>.md` alongside the image with prompt, referenced file names only, parameters, visual spec, final prompt(s), agent harness, LLM/image model, and created date). Confirm explicitly when unset unless the user requested `"use defaults"`.

If more than 6 unset items exist (for example, `visualkan-mockup` with zero pre-filled options), split cleanly at 3 questions per turn without exceeding 3 Part 1 turns.

**Conditional items (ask only when relevant, never unconditionally)**:
- **Output text language**: Defaults to input language; ask only for bilingual input or explicit override.
- **Generation route**: Ask or pause on route, provider, or model only when the user explicitly requests Auto Mode, API Mode, a provider, or a model; when `svg`, `gif`, or `animated-gif` is selected in Auto Mode; or when API Mode has multiple configured keys without an env override (otherwise use the platform or env default and confirm it at Step 4). Follow `### Route and model resolution rules` in all route and model edge cases.

### Step 2: Part 2 adaptive brainstorming

Keep the total interview (Part 1 plus Part 2) to **1 to 3 turns** whenever possible. Skip Step 2 if no adaptive question is needed and content meets the density floor. Otherwise, ask **1 to 3 targeted questions** in one tabbed turn (or one question at a time in plain text), each paired with a `(Recommended)` option. Cover only what helps this run:
- **Audience and goal**: Who reads the image and what takeaway matters most.
- **Crowding or multi-frame check**: Recommend `multi-frame` or trimming when dense content risks small text (such as 8 to 12 infographic sections in one frame or over 5 points on a presentation slide).
- **Missing real content**: If content falls below the density floor (`simple` 3, `moderate` 5, `detailed` 8), ask for the missing real points instead of inventing titles. If declined, lower density to fit, or stop if fewer than 3 real sections exist.
- **Style-fit note**: If input clearly fits another Visualkan style better, suggest that style concept in plain text only, with zero cross-skill paths.
