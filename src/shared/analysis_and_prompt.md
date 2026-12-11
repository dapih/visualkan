## Content analysis and prompt construction

### Step 3: Content analysis

Write a 7-field Content Analysis in the conversation before writing any image prompt or spending API credits:

1. **Core concept**: One sentence naming the single idea the image communicates.
2. **Sections**: Numbered list of section titles traceable directly to the user's input or read files, plus the count (`Count: N`). Keep `N` within the selected density (`simple` 3 to 4, `moderate` 5 to 7, `detailed` 8 to 12). Group large Mermaid diagrams into logical sections while keeping every node in the prompt.
3. **Relationships**: One line per connection (`Source -> Target: exact label`).
4. **Visual metaphors**: One concrete, drawable object per section (for example, "a brass padlock with a key inside", not "a security icon"). Use a plain labeled box when no concrete metaphor fits.
5. **Layout strategy**: Spatial arrangement plus the visual reading path from entry to finish.
6. **Colors**: Named palette (exact color names or hex codes) mapped to sections and background.
7. **Exact text**: Separate factual **Claims** (numbers, dates, metrics, proper nouns) from **Specimen text** (example labels or placeholder rows needed for wireframes). Mark each claim `traced` or `invented`, and drop or generalize any `invented` claim before generating.

### Step 4: Read the style template and build the prompt

Read `references/style-template.md` from this skill's own directory. Resolve that relative path against the directory this skill was loaded from, not against the current working directory, and write it with forward slashes:

`<this skill's own directory>/references/style-template.md`

Build the image prompt directly from that template:
- Keep every ALL-CAPS section header spelled exactly as the template specifies. The runtime validates these headers and requires at least 300 words.
- Resolve every draw-level branch (`sketch`, `normal`, `polished`) into plain descriptive prose for the chosen level only.
- Remove every non-literal bracketed instruction (`[...]`). Keep only literal quoted text such as `"[Image]"` when the template calls for it inside a wireframe.
- State explicit spatial positions, exact text strings, specific icons, and exact color names.

For `multi-frame` mode:
- Plan 3 to 5 progressive frames (Frame 1 introduces the core concept, intermediate frames add sections step by step, the final frame shows the complete picture).
- Include `"this is frame X of Y in a series"` and keep colors, typography, and layout anchors consistent across every frame.

### Prompt quality checklist

Verify before generating:
- Every section from the Content Analysis appears under its own title.
- Every icon is described concretely rather than named by category.
- Every relationship is rendered with its label or clear spatial grouping.
- Color names and layout positions are explicit.
- Zero instruction brackets (`[`, `]`) remain in the prompt.
- Zero invented numeric claims remain in the prompt.
