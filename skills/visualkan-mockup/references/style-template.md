### Mockup style template

Use this template structure to build the prompt for the selected device (`mobile`, `tablet`, `tablet-landscape`, or `desktop`), platform (`auto`, `ios`, `android`, `web`, or `desktop`), fidelity (`wireframe` or `hi-fi`), and theme (`light` or `dark`). Replace every bracketed instruction with specific details from your Content Analysis, and remove all unquoted brackets before generating. Keep literal quoted wireframe placeholder labels such as `"[Image]"` or `"[Photo]"` intact when needed.

> Authoring notes:
> - **`user-flow` multi-frame**: Render 3 to 5 connected screens (up to 10 runtime max) sharing device frame, platform chrome, fidelity, palette, theme, and active navigation state across frames.
> - **Negative constraints**: No lorem ipsum or garbled filler words; no clipped navigation bars, overlapping buttons, or broken status icons; no distorted device aspect ratios; keep text horizontal and legible.
> - **SVG output mode**: When `format` is `svg`, use flat solid fills, clean closed UI rectangles/vectors, and zero paper grain, smudges, or drop shadows.

```text
Create a [If wireframe + sketch: hand-drawn wireframe. If wireframe + normal: clean mid-fidelity wireframe. If wireframe + polished: crisp high-precision Figma-style wireframe. If hi-fi: high-fidelity UI mockup with realistic visual polish] of [content description].

CANVAS: [If theme = light: clean pure white (#FFFFFF) (with subtle dot-grid paper texture if sketch, faint alignment grid if normal, or pure white if polished). If theme = dark: deep neutral canvas (#0F172A or #111827) framing the device cleanly without harsh glare.]

DEVICE FRAME:
[Select the chosen device and platform chrome:]
- Mobile (`1024x1536`): Modern smartphone outline centered on canvas. For `platform = ios` (or `auto`): Dynamic Island, rounded corners, bottom home indicator. For `platform = android`: punch-hole camera, Material status icons, gesture bar.
- Tablet (`1024x1536` portrait) / Tablet-landscape (`1536x1024` landscape): Modern tablet bezel centered on canvas with platform-matched status bar and gesture bar (or clean split-pane layout on `tablet-landscape`).
- Desktop (`1536x1024`): Clean browser window for `platform = web` (tab strip, URL bar `"https://app.example.com"`, window controls) or native OS window chrome for `platform = desktop` (menu/title bar matching macOS or Windows feel).
[If sketch: drawn with dark gray marker lines and slightly uneven corners. If normal: clean medium-gray lines with subtle drop shadow. If polished: crisp border (#999999 on light, #334155 on dark) with refined shadow.]

All UI components sit INSIDE the device frame.

SCREEN CONTENTS: (top to bottom with clear vertical spacing)
[Describe every UI section and control explicitly:]
- Navigation/Header: [Nav bar, title, logo, tabs, or back button]
- Input Fields: [Label above, rounded box, left icon, placeholder text]
- Buttons: [Primary button style (hatched if wireframe+sketch, dark charcoal fill if wireframe+normal/polished, or branded accent fill if hi-fi) and secondary outlined buttons]
- Text Elements: [Exact headlines, body text, and link labels]
- Lists/Tables/Cards: [Exact specimen rows, columns, and card groupings]
- Media Placeholders: [If wireframe: crossed placeholder box labeled "[Image]" or "[Photo]". If hi-fi: clean rendered thumbnail/illustration or crisp placeholder card labeled "[Image]" / "[Photo]" if no subject specified]
- Interactive Controls: [Toggles, dropdowns, segmented tabs, or status pills]

SPACING AND LAYOUT:
- [Single-column scrollable layout for mobile; multi-column grid or sidebar layout for desktop/tablet]
- Consistent element padding and clear visual hierarchy between primary and secondary actions.

ANNOTATIONS (optional — outside the device frame):
[If wireframe and (sketch or normal): 3 to 5 thin gray (#AAAAAA) callout arrows pointing from outside labels to key UX decisions or component specs. If polished or hi-fi: omit annotations so the interface stands on its own.]

COLORS:
[Apply chosen fidelity and theme:]
- [If fidelity = wireframe + light theme: grayscale markers/surfaces (#FFFFFF, #F5F5F5, #DDDDDD borders, #333333 primary text, #888888 secondary text) with blue (#4A90D9) strictly for interactive links/controls and light blue (#E8F0FE) for active states.]
- [If fidelity = wireframe + dark theme: dark slate grayscale surfaces (#1E293B, #0F172A, #334155 borders, #F8FAFC primary text, #94A3B8 secondary text) with blue (#60A5FA / #4A90D9) strictly for interactive controls.]
- [If fidelity = hi-fi + light theme: full branded light-mode UI palette with crisp surface elevation, realistic semantic status colors, and cohesive primary/secondary accents.]
- [If fidelity = hi-fi + dark theme: full branded dark-mode UI palette (#0F172A / #18181B surfaces, subtle surface elevation, crisp light typography, and glowing/accessible accent colors).]

TYPOGRAPHY:
[If sketch: fine-tip marker handwriting with thicker headers and thinner body text. If normal: clean horizontal sans-serif (Inter/SF Pro style). If polished or hi-fi: crisp sans-serif with exact alignment, spacing, and weight hierarchy.]

OVERALL FEEL:
[If wireframe + sketch: UX designer's sprint sketchbook page. If wireframe + normal: clean Balsamiq or Whimsical mid-fidelity wireframe. If wireframe + polished: clean Figma wireframe export ready for design review. If hi-fi: production-ready UI screen ready for stakeholder sign-off.]
```
