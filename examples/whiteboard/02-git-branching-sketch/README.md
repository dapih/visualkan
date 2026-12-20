[Examples Gallery](../../README.md) · [Home](../../../README.md)

# Whiteboard example 2: Git feature branching and pull requests

- **Skill**: `visualkan-whiteboard`
- **Style settings**: `png` · `1536x1024` (Landscape) · `sketch` draw feel · `simple` density (4 sections) · `single` frame

## Provenance

| Field | Value |
| --- | --- |
| `visualkan_version` | `0.1.0` (walkthrough refreshed for `0.2.0`) |
| `date` | `2026-12-12` |
| `agent_harness` | `Antigravity` |
| `llm_model` | `unknown` |
| `image_model` | `built-in generate_image` |
| `route` | `Auto Mode (generate_image)` |
| `est_cost` | `$0.00 (Auto Mode)` |

## 1. Initial prompt

```text
/visualkan-whiteboard Sketch how Git feature branching and pull requests work for new teammates
```

## 2. Interview summary

### Part 1: Deterministic options

- **Output format**: `png` (default)
- **Size and orientation**: `1536x1024` Landscape (style default)
- **Draw feel**: `sketch` (pre-filled from "Sketch")
- **Information density**: `simple` (3 to 4 sections)
- **Frame mode**: `single` (default)

### Part 2: Adaptive brainstorming

1. **Audience and scope**: Should we focus on the four everyday team steps (`Main Branch` -> `Feature Branch & Commits` -> `Pull Request Review` -> `Merge Back to Main`) without covering rebase or cherry-pick?
   - *Accepted recommendation*: Yes, keep it to those four core steps so new teammates grasp the safe workflow immediately.

## 3. Mid-work brief (before image generation)

### Content analysis

1. **Core concept**: Teammates protect the shared main branch by building changes on an isolated feature branch and reviewing them through a pull request before merging.
2. **Sections**:
   1. Protected Main Branch
   2. Feature Branch and Commits
   3. Pull Request Review
   4. Clean Merge to Main
   Count: 4
3. **Relationships**:
   - Protected Main Branch -> Feature Branch and Commits: `git switch -c feat`
   - Feature Branch and Commits -> Pull Request Review: `push and open PR`
   - Pull Request Review -> Clean Merge to Main: `approved and merged`
4. **Visual metaphors**:
   - Protected Main Branch: A wide paved highway with a small padlock shield at the start.
   - Feature Branch and Commits: A scenic curved side road with three stepping-stone commit circles.
   - Pull Request Review: Two teammates looking at a clipboard with a magnifying glass and green checkmarks.
   - Clean Merge to Main: The side road curving cleanly back onto the main highway under a celebration flag.
5. **Layout strategy**: Left-to-right horizontal track across the middle of the board with the branch detour arcing below the main line and merging back on the right.
6. **Colors**: Off-white textured board; ocean blue (`Main`), emerald green (`Feature Branch`), tangerine orange (`Pull Request`), and cherry red (`Merge / Flag`), with dark charcoal marker ink for handwritten notes.
7. **Exact text**:
   - Claims: `git switch -c feat` (traced standard Git command). Zero invented stats.
   - Specimen text: `"feat/login"` branch label and `"LGTM!"` review note.

### Confirmation gate (Step 4)

```text
Style: visualkan-whiteboard   Format: png     Options: theme=light
Language: English     Quality: high
Size: 1536x1024               Draw feel: sketch
Density: simple               Frames: 1
Output: image only
API calls: 0 (Auto Mode)     Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Teammates protect main by working on a feature branch and reviewing changes through a pull request before merging.
Sections: 1. Protected Main Branch, 2. Feature Branch and Commits, 3. Pull Request Review, 4. Clean Merge to Main
```

<details>
<summary>Full image prompt sent to the model</summary>

```text
Create a hand-drawn whiteboard visual explanation. The image should look like an educator sketched an approachable, lively whiteboard diagram during a team onboarding session.

CANVAS: A large landscape whiteboard with a slightly off-white textured board, visible aluminum frame edges, minor marker smudges, and faint eraser marks near the margins.

TITLE: "Git Branching & Pull Requests" written in large, bold, slightly uneven marker hand-lettering across the top left. Use ocean blue for the title text with a rough double cherry red underline and a small hand-drawn tree branch doodle beside it.

LAYOUT: Left-to-right horizontal flow across the center of the board. A straight upper track represents the main branch, while a curved lower detour track splits downward after Stage 1, passes through Stage 2 and Stage 3, and curves back up into Stage 4 on the right.

SECTIONS:
- "1. Safe Main Branch" in bold ocean blue marker text at top-left inside a hand-sketched rounded border. Illustration of a straight highway rail with a brass padlock shield resting beside it. Handwritten pen text reads: "Always working, never edit directly".
- "2. Feature Branch" in bold emerald green marker text at bottom-left-center inside a wobbly green cloud outline. Illustration of a curving side lane labeled "feat/login" containing three hand-drawn dot commits along the curve. Handwritten pen text reads: "Build and test safely in isolation".
- "3. Pull Request Review" in bold tangerine orange marker text at bottom-right-center inside an orange sketched box. Illustration of two smiling stick figures holding a clipboard with a magnifying glass and two checkmarks, plus a speech bubble reading "LGTM!". Handwritten pen text reads: "Teammates inspect diff and tests".
- "4. Merge to Main" in bold cherry red marker text at top-right inside a rough starburst box. Illustration of the side lane smoothly joining back into the main highway under a small checkered flag. Handwritten pen text reads: "Approved code lands cleanly".

CONNECTIONS:
- A thick curved emerald green marker arrow dipping down from Section 1 to Section 2 labeled "git switch -c feat".
- A rough dashed orange arrow running rightward from Section 2 to Section 3 labeled "push & open PR".
- A thick cherry red curved arrow sweeping upward from Section 3 to Section 4 labeled "approved & merged".

DECORATIVE ELEMENTS:
- Playful scattered marker doodles: hand-drawn stars, small checkmarks, exclamation marks, and lightbulbs around the margins.
- Color splashes and underlined keywords like "safe" and "review".
- Margin speech bubble near top-center reading "Keep main deployable!".

COLORS: Use a vivid four-color marker palette of ocean blue, emerald green, tangerine orange, and cherry red on the off-white board, with dark charcoal ink for rough annotations. Keep each stage distinct with its assigned color.

TYPOGRAPHY: Casual, slightly messy marker handwriting throughout. Thick dry-erase marker strokes for headings and thinner pen-style handwriting for sub-notes and arrow labels, all kept horizontal and legible.

OVERALL FEEL: Warm, informal, and encouraging, like watching a senior teammate sketch the workflow live on a classroom whiteboard so a newcomer grasps it in thirty seconds.
```

</details>

## 4. Generated output

![Git branching sketch whiteboard](output.jpg)

## 5. Delivery summary

- **Saved file**: `examples/whiteboard/02-git-branching-sketch/output.jpg`
- **Configuration**: `visualkan-whiteboard` · `png` · `Auto Mode (generate_image)` · `sketch` draw feel · `simple` density (`1536x1024`)
- **Sections**:
  1. Safe Main Branch
  2. Feature Branch
  3. Pull Request Review
  4. Merge to Main
- **Key relationships**: `git switch -c feat` -> `push & open PR` -> `approved & merged`
- **Specimen text to check**: `feat/login` and `LGTM!` (example branch name and review comment).
