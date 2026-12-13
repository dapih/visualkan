## Content analysis and confirmation

### Step 3: Read template and analyze content

Read `<skill-dir>/references/style-template.md` first so Layout and Colors match the template. Write a 7-field Content Analysis in chat strictly from conversation content before asking for approval or writing the full prompt:

1. **Core concept**: One sentence naming the single main idea.
2. **Sections**: Numbered titles traceable to conversation input plus `Count: N` within the chosen density (`simple` 3 to 4, `moderate` 5 to 7, `detailed` 8 to 12). Group large Mermaid graphs logically while keeping every node in the prompt.
3. **Relationships**: One line per connection (`Source -> Target: exact label`).
4. **Visual metaphors**: One concrete, drawable object per section (such as `"a brass padlock with a key"`, not `"a security icon"`), or a plain labeled box.
5. **Layout strategy**: Spatial arrangement matching `style-template.md` and the reading path from start to finish.
6. **Colors**: Named palette (or hex codes) aligned with the template and mapped to sections and background.
7. **Exact text**: Split into:
   - **Claims**: Numbers, dates, metrics, and proper nouns marked `traced` or `invented`. Drop or generalize any `invented` claim.
   - **Specimen text**: Summarize wireframe or example filler in one line for review.
   - **Connective and decorative text**: Arrow labels and template cues (such as `"Key!"`); keep without listing as `invented`.

### Step 4: Confirmation gate BEFORE prompt construction

Resolve the output directory first. Use `<workspace>/visualkan-output/` when a workspace is open. When **no workspace is open**, ask the user for an explicit directory and permission first (suggesting `./visualkan-output/` or `~/visualkan-output/`).

Print one summary block and wait for explicit approval before building the prompt:

```text
Style: [skill name]         Options: [variant/device/theme/fidelity/layout, or none]
Format: [png|svg|gif|animated-gif]   Language: [output language]
Size: [WxH]                 Draw feel: [sketch | normal | polished]
Density: [simple|moderate|detailed]   Frames: [1 | 3-5 <multi_frame_mode>]
Output: [image only | image + markdown brief]
API calls: [0 (Auto Mode) | 1 | 3-5]   Output dir: [resolved path]
Route: [Auto Mode (<tool>) | API Mode (<provider> / <model> -> <endpoint>)]
Core concept: [one sentence]
Sections: [numbered titles]
```

### Step 5: Construct prompt AFTER approval

Build the 300+ word prompt directly from `style-template.md`:
- Keep every required ALL-CAPS header spelled cleanly at line start.
- Resolve every draw-level branch (`sketch`, `normal`, `polished`) into plain prose for the chosen level only.
- Remove every non-literal bracket instruction (`[...]`), keeping only quoted wireframe literals such as `"[Image]"`.
- State explicit spatial positions, output-language text strings, concrete icons, and color names.
- **Format modifiers**: For `svg`, require flat solid fills, clean paths, and no paper grain, smudges, or shadows. For `animated-gif`, describe 3 to 5 keyframe motion beats and loop behavior.
- **Style-aware `multi-frame`** (3 to 5 frames; include `"this is frame X of Y in a series"` and keep palette, typography, and layout anchors consistent):
  - `progressive-build`: Frame 1 introduces the core concept, middle frames add sections, final frame shows the full picture.
  - `slide-deck` (`presentation`): 3 to 5 sequential slides sharing one keynote visual system.
  - `user-flow` (`mockup`): 3 to 5 connected screens sharing device frame, chrome, and navigation state.

**Checklist**: Every section appears under its title, icons are concrete objects, relationships are drawn or grouped, positions and colors are explicit, zero instruction brackets or invented claims remain. Optionally run `visualkan_runtime.py validate-prompt --prompt-file -` via stdin before generating.
