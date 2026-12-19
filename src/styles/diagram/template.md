### Diagram style template

Use this template structure to build the prompt. Replace every bracketed instruction with specific details from your Content Analysis, and remove all unquoted brackets before generating.

> Authoring notes:
> - **Crowding cap**: Keep `<=12` primary nodes per frame and `<=15` words per node label; split dense systems into `multi-frame` progressive builds (3 to 5 frames recommended, up to 10 runtime max).
> - **6 connector-routing rules**: (1) Use orthogonal or straight routes with clear entry/exit ports; (2) Avoid crossing arrows (reposition nodes or add a bridge hop); (3) Never run a line behind text labels; (4) Keep parallel arrows evenly spaced with distinct arrowheads; (5) Place edge labels on open whitespace beside the segment; (6) Match line style (solid, dashed, dotted) to a single consistent meaning.
> - **SVG output mode**: When `format` is `svg`, use flat solid fills, crisp closed geometric paths, uniform strokes, and zero paper grain, smudges, gradients, or drop shadows.

```text
Create a clear, accurate technical diagram explaining [topic]. Every box, arrow, and label must remain unambiguous and readable at every draw level.

CANVAS: Clean [theme: light (white #FFFFFF / light gray #F8FAFC) or dark (deep slate #0F172A / charcoal #18181B) with high-contrast strokes and labels] background. [If sketch: whiteboard or graph-paper sheet (or dark chalkboard/blueprint if dark theme) with faint grid lines. If normal: flat solid background. If polished: flat solid background with a very subtle low-opacity alignment grid.]

DRAW LEVEL (optional): Draw feel changes only how marks are rendered, never technical precision. Every label stays legible and every connection stays traceable even at the sketch level.

TITLE: "[Title]" at [top-left / top-center] in [high-contrast color]. [If sketch: neat hand-lettered marker text underlined by hand. If normal: clean technical sans-serif. If polished: crisp sans-serif with exact alignment.]

DIAGRAM TYPE: [Flowchart / Architecture diagram / Sequence diagram / State diagram / ER or Class diagram / Gantt or Timeline flow / Process flow / Comparison matrix / Hierarchy tree / Network topology]
[Include subtype structural cues when applicable:]
- [Sequence diagram: participants/actors aligned across the top, vertical dashed lifelines descending from each, horizontal solid arrows for synchronous calls and dashed return arrows, optional activation bars.]
- [State diagram: solid black/filled start circle, rounded state boxes, directional transition arrows with event/guard labels, bullseye end circle.]
- [ER / Class diagram: multi-compartment boxes (header + attributes/methods), crow's-foot or numeric cardinality markers (`1`, `0..*`, `1..N`) at line ends.]
- [Gantt / Timeline flow: horizontal time axis across top, labeled swimlane rows, proportional phase/task bars with milestone diamonds and dependency connectors.]

NODES/ELEMENTS:
[For each node, actor, state, entity, or bar, specify:]
- Shape: [rectangle / rounded rectangle / circle / start-end state circle / diamond / hexagon / cylinder / cloud / compartment box / timeline bar]
- Color: [specific color tuned for light or dark theme contrast]
- Label: "[exact text]"
- Position: [explicit spatial placement]
- [Internal sub-elements: e.g., lifeline, class/ER attributes, activation box, or milestone marker if applicable]
- [If sketch: marker-drawn shapes with slightly open corners and hand-shaded fills. If normal: clean vector shapes with uniform 2px strokes. If polished: exact grid-aligned geometry with uniform corner radii and subtle drop shadow.]

CONNECTIONS:
[For each connection, transition, message, or dependency, specify:]
- From [node] to [node]
- Line style: [solid / dashed / dotted / thick / thin]
- Arrow: [one-way / bidirectional / dashed return / cardinality endpoint / none]
- Label: "[exact edge, transition, or message label]"
- Color: [specific color]
- [If sketch: hand-drawn marker lines with crisp two-stroke arrowheads, fully traceable from source to target. If normal: straight or orthogonal routing. If polished: precise orthogonal routing with rounded bends and uniform arrowheads.]
- Apply the 6 connector-routing rules above (clean ports, minimal crossings, clear labels, consistent line meaning).

LEGEND/KEY (optional — include only if line styles, arrowheads, or node colors carry distinct meaning):
- [Compact legend box explaining line or color conventions.]

ANNOTATIONS (optional — omit if self-explanatory):
- [Numbered callouts or technical notes outside main containers if applicable.]

GROUPING (optional — omit if flat):
- [Logical boundaries, subgraphs, `alt`/`loop` sequence fragments, or swimlanes drawn as dashed containers or shaded zones with titles.]

TYPOGRAPHY: [If sketch: neat hand printing in fine marker, never decorative script. If normal: clean technical sans-serif in two or three consistent sizes. If polished: exact sans-serif hierarchy with crisp baseline alignment.]

OVERALL FEEL: Engineering-grade documentation. [If sketch: architecture sketched on a whiteboard during a design review, rough marks with rigorous structure. If normal: clear diagram from an engineering wiki. If polished: print-ready figure for technical documentation.]
```
