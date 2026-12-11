### Diagram style template

Use this template structure to build the prompt. Replace every bracketed instruction with specific details from your Content Analysis, and remove all unquoted brackets before generating.

```text
Create a clear, accurate technical diagram explaining [topic]. Every box, arrow, and label must remain unambiguous and readable at every draw level.

CANVAS: Clean [white / light gray] background. [If sketch: whiteboard or graph-paper sheet with faint grid lines. If normal: flat white background. If polished: flat white background with a very subtle low-opacity alignment grid.]

DRAW LEVEL: Draw feel changes only how marks are rendered, never technical precision. Every label stays legible and every connection stays traceable even at the sketch level.

TITLE: "[Title]" at [top-left / top-center] in [color]. [If sketch: neat hand-lettered marker text underlined by hand. If normal: clean technical sans-serif. If polished: crisp sans-serif with exact alignment.]

DIAGRAM TYPE: [Flowchart / Architecture diagram / Sequence diagram / Process flow / Comparison matrix / Hierarchy tree / Network topology]

NODES/ELEMENTS:
[For each node, specify:]
- Shape: [rectangle / rounded rectangle / circle / diamond / hexagon / cylinder / cloud]
- Color: [specific color]
- Label: "[exact text]"
- Position: [explicit spatial placement]
- [Internal sub-elements if any]
- [If sketch: marker-drawn shapes with slightly open corners and hand-shaded fills. If normal: clean vector shapes with uniform 2px strokes. If polished: exact grid-aligned geometry with uniform corner radii and subtle drop shadow.]

CONNECTIONS:
[For each connection, specify:]
- From [node] to [node]
- Line style: [solid / dashed / dotted / thick / thin]
- Arrow: [one-way / bidirectional / none]
- Label: "[exact edge label]"
- Color: [specific color]
- [If sketch: hand-drawn marker lines with crisp two-stroke arrowheads, fully traceable from source to target. If normal: straight or orthogonal routing. If polished: precise orthogonal routing with rounded bends and uniform arrowheads.]

LEGEND/KEY: [Include a compact legend box if line styles or node colors carry specific meaning.]

ANNOTATIONS:
- [Numbered callouts or technical notes outside main containers if applicable.]

GROUPING:
- [Logical boundaries or subgraphs drawn as dashed containers, shaded zones, or swim lanes with titles.]

TYPOGRAPHY: [If sketch: neat hand printing in fine marker, never decorative script. If normal: clean technical sans-serif in two or three consistent sizes. If polished: exact sans-serif hierarchy with crisp baseline alignment.]

OVERALL FEEL: Engineering-grade documentation. [If sketch: architecture sketched on a whiteboard during a design review, rough marks with rigorous structure. If normal: clear diagram from an engineering wiki. If polished: print-ready figure for technical documentation.]
```
