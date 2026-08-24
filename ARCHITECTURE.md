# Architecture

How Visualkan works: what the pieces are, where the boundaries sit, and how a run flows through them. This is for a reader who has installed Visualkan and wants to understand what it actually does — not a reference. For how to use it, see [README.md](README.md).

## Reading the diagrams

Four shapes, used consistently:

| Shape | Meaning |
|---|---|
| Rectangle | A file or component that exists on disk |
| Rounded | A step that happens |
| Diamond | A gate — a point that can refuse |
| Cylinder | An external service |

## What gets installed

```mermaid
flowchart LR
  subgraph sk1["visualkan/"]
    body1["SKILL.md"]
    runtime["scripts/visualkan_run.py<br/>the Runtime"]
    refs["references/style-*.md<br/>7 Style Templates"]
  end
  subgraph sk2["visualkan-wizard/"]
    body2["SKILL.md"]
    controls["references/controls.md"]
  end
  body1 -->|agent reads| refs
  body2 -->|agent reads| controls
  body2 -->|agent reads| body1
```

Two skill directories, always installed together, landing as siblings in your platform's skills folder.

The **Runtime** (`visualkan/scripts/visualkan_run.py`) owns the Control catalog, the prompt gate, and image generation. It lives inside a skill directory so an agent can run it by absolute path with no PATH lookup — and because every Channel copies the whole subtree rooted at `SKILL.md`, anything outside that directory would not ship at all.

Policy — the legal Control values, the backend detection order, the prompt gate — lives in the Runtime and nowhere else.

The **Style Templates** ride beside the Runtime in `references/`. The agent reads them directly as files; the Runtime never serves them.

There is no installer. Installation is a copy performed by the Channel, and nothing of ours runs on your machine to make it happen.

## Install time

```mermaid
flowchart TD
  cmd("npx skills add dapih/visualkan") --> clone("Clone the default branch")
  clone --> find{"Directories holding<br/>a file named SKILL.md?"}
  find -->|none| fail("No valid skills found")
  find -->|two| copy("Copy each whole subtree, rooted at its SKILL.md")
  copy --> l1["the platform skills dir /visualkan/<br/>SKILL.md, scripts/, references/"]
  copy --> l2["the platform skills dir /visualkan-wizard/<br/>SKILL.md, references/"]
  l1 --> anchor("At run time the agent resolves the Anchor Sentence<br/>against the directory it loaded the skill from")
  l2 --> anchor
```

Install is a copy, and nothing else. No step rewrites anything, and no program of ours runs.

Two properties of the Channel do all the work. Discovery keys on the **exact filename `SKILL.md`**. And the copy is rooted at **that file's own directory**, taking everything beneath it — which is why `scripts/` and `references/` live inside each skill directory rather than beside it.

Addressing is left entirely to the agent. Each skill body carries one **Anchor Sentence**: a literal line naming a path relative to the skill's own directory, asking the agent to resolve it against the directory the skill was loaded from and to write it with forward slashes. Most platforms hand the agent that directory as text; the forward-slash clause is what turns it into a command that survives bash, `cmd.exe`, and PowerShell alike.

This mechanism rests on model behaviour rather than a platform guarantee. Where a platform states no skill directory at all, the agent degrades from one deterministic command into a filesystem search — which is why Open Agent Standard is unsupported. A platform that serves skill files through a tool instead of a path has the same problem for the same reason: reading a Style Template still works, but there is no path to hand an interpreter, so only the native route is available there. The mitigation everywhere else is that failure is loud: the interpreter exits non-zero on the first command.

Both skills always install together. An optional Wizard would mean you have to know the Wizard exists, which is the problem the Wizard solves. They land as siblings, which the Wizard depends on — it reads `../visualkan/SKILL.md`.

## Run time

```mermaid
flowchart TD
  invoke("/visualkan [flags] content") --> s1("Step 1: parse flags, choose the route")
  s1 --> s1b("Step 1b: parse Mermaid, if the input is Mermaid")
  s1b --> s2("Step 2: Content Analysis, seven fields")
  s2 --> floor{"Section Floor met?"}
  floor -->|no| clar("Step 3: Clarification, at most 3 questions")
  clar --> s2
  floor -->|yes| conf{"Confirmation triggered?"}
  conf -->|yes| wait("State the plan, wait for the user")
  conf -->|no| s5("Step 5: read the Style Template, build the Image Prompt")
  wait --> s5
  s5 --> route{"Which route?"}
  route -->|native| ntv("Host platform's own<br/>image generation tool")
  route -->|CLI| gate{"Runtime prompt gate"}
  gate -->|fails| reject("UserError, nothing spent")
  gate -->|passes| api[("Image API")]
  api --> file["Image file on disk"]
  ntv --> file
  file --> s8("Step 8: Structured Summary")
```

The skill body (`visualkan/SKILL.md`) is the program here — its nine steps are executable prose, and the agent is the interpreter. This is why a dangling pointer in that file is a defect of the same class as a null dereference: the step reads fine and does nothing.

**Two routes, never three.** If the host platform exposes its own image generation tool — `generate_image` on some platforms, `image_generation` on others — the agent uses it and the Runtime is never involved. Otherwise the agent shells out to the Runtime at the path it resolved from the Anchor Sentence. The route is decided at Step 1 by reading the available tool list, never by calling the tool to find out.

**An explicit `--backend` is read before that tool list.** Naming a backend takes the CLI route even where a native tool exists, because a run that discards the backend you asked for and generates with a different model is indistinguishable from one that honoured it. The native route is what auto-detection chooses, not what overrides a choice already made. `--backend native` on a platform with no such tool stops rather than falling back — that request was for the option that costs nothing.

**Backend selection happens inside the Runtime**, on the CLI route only. `--backend` wins if given; otherwise the first key present in the fixed order `OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `XAI_API_KEY` decides. The agent never reads a key, never picks a backend, and never calls an image API with `curl`.

**Both routes write to the same place.** An image lands in `visualkan-output/` under the workspace you are working in, named `visualkan_<yyyymmdd>_<hhmmss>.<ext>` so that a multi-frame series sorts in the order it was generated. The Runtime enforces this for the CLI route; on the native route the platform's own tool produces the image and the agent places it, because those tools differ in whether they return a file or the bytes themselves.

**The Content Analysis precedes every prompt.** An image model draws what the prompt names and invents the rest, so structural decisions left out of the analysis become decisions the model makes silently.

## The Wizard handoff

```mermaid
flowchart TD
  w("/visualkan-wizard") --> c1("Step 1: read references/controls.md")
  c1 --> c2("Step 2: ask Style, then Device if mockup, Draw Level, Complexity")
  c2 --> c3("Step 3: ask for the Content")
  c3 --> c4("Step 4: read the sibling visualkan/SKILL.md")
  c4 --> entry("Enter the visualkan flow at Step 1b")
  entry --> token["Print VISUALKAN-WIZARD-RUN"]
  token --> confirm("visualkan Step 4 states the plan")
```

The Wizard is a **separate skill, not a mode**, because a platform starts a skill by name or by description match — never mid-run. A `--wizard` flag on the first skill could not be reached by a user who does not already know the Controls.

Three details carry the handoff, and each exists because its absence broke something:

- **It reads the sibling body and follows it.** The Wizard never builds an Image Prompt and never calls an image API. One copy of the generation flow is the point.
- **It enters at Step 1b, not Step 2.** Step 3 of the Wizard accepts a Mermaid diagram, and an entry at Step 2 would carry that diagram into the analysis unparsed — nodes and edges never becoming Sections and Relationships.
- **It prints the Handoff Token.** The literal line `VISUALKAN-WIZARD-RUN` is one of the three conditions that trigger confirmation. A token rather than a sentence, because the sentence did not survive the agent restating it.

Both skills are `disable-model-invocation: true`: neither fires on its own, and the Wizard runs only when you name it.

## The gates

```mermaid
flowchart TD
  subgraph agent["Agent-side, enforced by SKILL.md"]
    g1{"Content fills the Section Floor?"}
    g2{"Clarification ran, or Handoff Token seen,<br/>or all five shaping Controls unset?"}
  end
  subgraph rt["Runtime-side, enforced by visualkan_run.py"]
    g3{"Every flag known?"}
    g4{"Prompt at least 300 words, and carries<br/>every header its Style requires?"}
    g5{"The --model flag used only<br/>with --backend openrouter?"}
  end
  g1 -->|no| ask("Clarification. Never invent Sections")
  g1 -->|yes| g2
  g2 -->|yes| pause("State the plan, wait for approval")
  g2 -->|no| g3
  pause --> g3
  g3 -->|no| e1("UserError naming the agent-side Controls")
  g3 -->|yes| g4
  g4 -->|no| e2("UserError pointing at the Style Template")
  g4 -->|yes| g5
  g5 -->|no| e3("UserError: --model needs --backend openrouter")
  g5 -->|yes| spend[("Image API — the only place money is spent")]
```

Every gate sits before the spend, and each one exists because the failure it prevents is expensive and quiet.

**The Section Floor** (`simple` 3, `moderate` 5, `detailed` 8) is the Clarification trigger. Content that cannot fill it would force the agent to invent Sections, and an invented Section produces an image that looks confident and states nothing true.

**Confirmation** fires on three conditions: Clarification ran, the Handoff Token is present, or you passed none of `--style`, `--draw-level`, `--complexity`, `--device`, `--mode`. The third is the subtle one — someone who typed exact flags asked for an image, not a conversation, so they are never interrupted.

**The prompt gate** is what makes keeping the Style Templates outside the skill body safe. It checks the word floor and the ALL-CAPS headers each Style declares. An agent that skipped the template fails here rather than quietly producing a weaker image.

**Unknown flags are rejected, never ignored.** A typo like `--styel`, or an agent-side Control like `--complexity` that never reaches the CLI, used to be swallowed in silence — buying a confident wrong image at full price. There are no fallback chains anywhere in the Runtime: they multiply the paths that need testing and produce failures that are rare and hard to reproduce.
