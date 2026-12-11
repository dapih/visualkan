### Mockup style template

Use this template structure to build the prompt for the selected device (`mobile`, `desktop`, or `tablet`). Replace every bracketed instruction with specific details from your Content Analysis, and remove all unquoted brackets before generating. Keep literal quoted wireframe placeholder labels such as `"[Image]"` when needed.

```text
Create a [If sketch: hand-drawn wireframe. If normal: clean mid-fidelity wireframe. If polished: crisp high-precision Figma-style wireframe] mockup of [content description].

BACKGROUND: Clean pure white (#FFFFFF). [If sketch: subtle dot-grid paper texture. If normal: plain white with a faint alignment grid. If polished: completely pure white.]

DEVICE FRAME:
[Select the chosen device only:]
- Mobile: A modern smartphone outline (rounded rectangle, thin bezels, top notch or dynamic island, bottom home indicator) centered on the canvas.
- Desktop: A clean browser window frame centered on the canvas with window controls and URL bar ("https://app.example.com").
- Tablet: A modern tablet frame centered on the canvas with thin bezels and subtle home indicator.
[If sketch: drawn with dark gray marker lines and slightly uneven corners. If normal: clean medium-gray lines with subtle drop shadow. If polished: crisp medium-gray (#999999) border with refined shadow.]

All UI components sit INSIDE the device frame.

SCREEN CONTENTS (top to bottom with clear vertical spacing):
[Describe every UI section and control explicitly:]
- Navigation/Header: [Nav bar, title, logo, tabs, or back button]
- Input Fields: [Label above, rounded box, left icon, placeholder text]
- Buttons: [Primary button style (hatched if sketch, dark charcoal fill if normal/polished) and secondary outlined buttons]
- Text Elements: [Exact headlines, body text, and link labels]
- Lists/Tables/Cards: [Exact specimen rows, columns, and card groupings]
- Media Placeholders: [Crossed placeholder box labeled "[Image]" or "[Photo]"]
- Interactive Controls: [Toggles, dropdowns, segmented tabs, or status pills]

SPACING AND LAYOUT:
- [Single-column scrollable layout for mobile; multi-column grid or sidebar layout for desktop/tablet]
- Consistent element padding and clear visual hierarchy between primary and secondary actions.

ANNOTATIONS (outside the device frame):
[If sketch or normal: 3 to 5 thin gray (#AAAAAA) callout arrows pointing from outside labels to key UX decisions or component specs. If polished: omit annotations so the wireframe stands on its own.]

COLORS:
[If sketch: grayscale markers with light blue only for interactive links/actions. If normal: grayscale with blue (#4A90D9) for interactive controls and light blue (#E8F0FE) for active states. If polished: dark charcoal (#333333) primary text, medium gray (#888888) secondary text, light gray (#DDDDDD) borders, and blue (#4A90D9) accents.]

TYPOGRAPHY:
[If sketch: fine-tip marker handwriting with thicker headers and thinner body text. If normal: clean horizontal sans-serif (Inter/SF Pro style). If polished: crisp sans-serif with exact alignment and weight hierarchy.]

OVERALL FEEL:
[If sketch: UX designer's sprint sketchbook page. If normal: clean Balsamiq or Whimsical mid-fidelity wireframe. If polished: clean Figma wireframe export ready for design review.]
```
