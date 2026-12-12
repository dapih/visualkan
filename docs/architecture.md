# Architecture

How Visualkan is structured, built, installed, and executed at runtime.

## Build pipeline (`src/` to `skills/`)

Maintainers edit shared conventions once under `src/shared/` and style definitions under `src/styles/<style>/`. Running `python scripts/build_skills.py` materializes six completely self-contained skill folders under `skills/`.

```mermaid
flowchart LR
  subgraph src["src/ (single source of truth)"]
    shared["shared/runtime.py, models.json, *.md"]
    styles["styles/<style>/style.json, intro.md, template.md"]
  end
  build["scripts/build_skills.py"]
  subgraph out["skills/ (committed standalone packages)"]
    s1["visualkan-whiteboard/"]
    s2["visualkan-infographic/"]
    s3["visualkan-presentation/"]
    s4["visualkan-diagram/"]
    s5["visualkan-mindmap/"]
    s6["visualkan-mockup/"]
  end
  shared --> build
  styles --> build
  build --> out
```

Each generated skill directory contains three parts:
1. `SKILL.md`: complete standalone instructions with frontmatter, style defaults, two-part interview flow, content analysis rules, model tables, and security rules.
2. `references/style-template.md`: the prompt template for that style.
3. `scripts/visualkan_runtime.py`: stdlib-only Python 3.10+ script with `STYLE_CONFIG` and `MODELS_CONFIG` baked in directly.

Because `npx skills add` copies only the subtree under a skill's `SKILL.md`, baking shared rules and configs into each skill guarantees zero cross-skill dependencies whether a user installs one skill or all six. `python scripts/build_skills.py --check` fails in CI if generated files drift from `src/`.

## Runtime flow

```mermaid
flowchart TD
  start("Invoke /visualkan-<style>") --> s0("Step 0: Read input and parse Mermaid")
  s0 --> s1("Step 1: Part 1 deterministic options")
  s1 --> s2("Step 2: Part 2 adaptive brainstorming")
  s2 --> s3("Step 3: 7-field Content Analysis")
  s3 --> s4("Step 4: Read style-template.md and build prompt")
  s4 --> s5{"Step 5: User confirms plan?"}
  s5 -->|No| s1
  s5 -->|Yes| route{"Auto Mode or API Mode?"}
  route -->|Auto Mode| native("Platform native image tool")
  route -->|API Mode| gate{"Prompt >= 300 words and required headers?"}
  gate -->|Fail| fix("UserError before network call")
  gate -->|Pass| api["Hardcoded HTTPS endpoint"]
  native --> save["visualkan-output/<prefix>_<timestamp>.<ext>"]
  api --> save
```

## Configuration

User defaults are configured manually as read-only environment variables (`VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_GIF_PROVIDER`, `VISUALKAN_VECTOR_GIF_MODEL`). Visualkan writes no persistent config files in the user's home directory, and API keys stay in environment variables (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`).
