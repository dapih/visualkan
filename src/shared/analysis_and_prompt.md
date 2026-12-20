## Content analysis and confirmation

### Step 3: Read template and analyze content

Read `<skill-dir>/references/style-template.md` (and `<skill-dir>/references/layouts/<layout>.md` + `styles/<visual_style>.md` when present). Write a 7-field Content Analysis from chat input before asking for approval:

1. **Core concept**: One sentence naming the main idea.
2. **Sections**: Numbered titles traceable to input plus `Count: N` within density (`simple` 3 to 4, `moderate` 5 to 7, `detailed` 8 to 12). Group large Mermaid graphs while keeping every node.
3. **Relationships**: One line per connection (`Source -> Target: exact label`).
4. **Visual metaphors**: Concrete drawable object per section (for example `"a brass padlock"`, not `"security icon"`), or plain labeled box.
5. **Layout strategy**: Spatial arrangement matching the template and reading path.
6. **Colors**: Named palette (plus hex codes) mapped to sections and `light`/`dark` background.
7. **Exact text**: Split into **Claims** (numbers/dates/proper nouns marked `traced` or `invented`; drop `invented` claims), **Specimen text** (one-line summary), and **Connective text** (arrow labels/cues).

### Step 4: Confirmation gate BEFORE prompt construction

Resolve the output directory: `<workspace>/visualkan-output/` when a workspace is open, otherwise ask the user for an explicit directory and permission first. Print one summary block and wait for explicit approval (if `plan_only` was requested, stop after approval without calling generation):

```text
Style: [skill name]     Options: [variant/device/platform/fidelity/layout/visual_style/theme, or none]
Format: [png|svg]       Language: [output language]       Quality: [draft|standard|high]
Size: [WxH]             Draw feel: [sketch|normal|polished]
Density: [simple|moderate|detailed]   Frames: [1 | 3-5 recommended (max 10) <multi_frame_mode>]
Output: [image only | image + markdown brief]
API calls: [0 (Auto Mode) | 1 | N]    Output dir: [resolved path]
Route: [Auto Mode (<tool>) | API Mode (<provider> / <model> -> <endpoint>)]
Core concept: [one sentence]
Sections: [numbered titles]
```

When OpenRouter is the active route, include the intermediary notice: OpenRouter forwards the prompt to the underlying third-party model provider for the chosen slug.

### Step 5: Construct prompt AFTER approval

Build a 300+ word prompt directly from `style-template.md`:
- Keep every required ALL-CAPS header spelled cleanly at line start and non-empty.
- Resolve draw-level branches (`sketch`/`normal`/`polished`) into plain prose for the chosen level only.
- Remove every non-literal bracket instruction (`[...]`); keep only quoted wireframe literals such as `"[Image]"`.
- Specify explicit positions, concrete icons, and named colors. **Language Lock**: keep all visible titles, labels, and callouts in the chosen output language unless bilingual text was requested.
- **SVG modifier**: For `svg`, require flat solid fills, clean closed paths, and zero paper grain, smudges, gradients, or drop shadows.
- **`multi-frame` series** (3 to 5 recommended, up to 10 runtime max; include `"this is frame X of Y in a series"` and hold palette, typography, and anchors steady): follow `multi_frame_mode` from `## Style defaults` (`progressive-build` adds sections incrementally, `slide-deck` gives one narrative beat per slide, `user-flow` renders connected screens sharing device frame and navigation state).

Checklist: all sections present, concrete icons, relationships clear, zero unresolved brackets or invented claims. Optionally run `visualkan_runtime.py validate-prompt --prompt-file -` via stdin before generating.
