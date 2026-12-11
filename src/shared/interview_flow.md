## Interview and brainstorming flow

Gather the user's intent, preferences, and source content before generating anything. Never invent missing facts, metrics, or claims to fill a layout.

### Step 0: Read initial input and detect Mermaid

Accept any topic description, file path, directory/codebase reference, or Mermaid diagram (inline or in a `.mmd` or `.md` file). If the user already stated clear preferences in natural language (such as portrait orientation, sketch look, or multi-frame output), pre-fill those choices and ask only about what remains unset.

If the input contains Mermaid syntax (`flowchart`, `graph`, `sequenceDiagram`, `classDiagram`, `stateDiagram`, `erDiagram`, `gantt`, `pie`, `mindmap`, `timeline`, or a `mermaid` fenced block), parse it first to extract:
1. Title (if declared, otherwise infer from the diagram).
2. Every node ID, display label, and shape hint.
3. Every edge (source, target, arrow style, and exact label).
4. Subgraphs, sequence participants, class/ER fields, or timeline dates.

Keep every parsed node label and edge label word for word.

### Step 1: Part 1 deterministic options

Use the platform's interactive question tool if available; otherwise present one compact numbered message with defaults marked and an option to accept all defaults at once.

Ask for these settings (skipping any already given by the user):
1. **Output format**:
   - Standard raster image (`png`, default)
   - Static vector (`svg`)
   - Still GIF (`gif`)
   - Animated GIF (`animated-gif`)
2. **Size and orientation**:
   - Style default (marked explicitly in the style overview above)
   - Landscape (`1536x1024`)
   - Portrait (`1024x1536`)
   - Square (`1024x1024`)
3. **Draw feel**:
   - `sketch` (rough, hand-drawn)
   - `normal` (balanced, default)
   - `polished` (clean, publication-grade)
4. **Information density**:
   - `simple` (3 to 4 sections)
   - `moderate` (5 to 7 sections, default)
   - `detailed` (8 to 12 sections)
5. **Frame mode**:
   - `single` (one image, default)
   - `multi-frame` (progressive 3 to 5 frame series)
6. **Style-specific option** (only if listed in the style overview above, such as variant or device frame).

### Step 2: Part 2 adaptive brainstorming and clarification

Review the user's topic or source files against the selected density and frame mode, then ask 1 to 3 focused open-ended questions. Pair every question with a clear recommended option that the user can accept in one reply.

Cover only what helps this specific run:
- **Audience and goal**: Clarify who reads the image and what primary takeaway matters most.
- **Multi-frame advisory**: If the topic or source material has too many stages, actors, or branches to stay legible in one frame, recommend switching to `multi-frame` and propose a 3 to 5 frame progression.
- **Missing real content**: If the user gave too little material to fill the chosen density floor (`simple` needs 3 sections, `moderate` needs 5, `detailed` needs 8), ask which real points or files to read. Suggest a file or scope to inspect, never invented section titles. If the user declines to add detail, lower the density to match the real content, or stop if fewer than 3 real sections exist.
