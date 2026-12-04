# Design: the workshop manual

Every page writer and builder reads this before changing a page.

## Subject, audience, job

- **Subject:** one engineer's games and game tools, built with AI agents and held to test records.
- **Audience:** engineers and leads at game studios who look at build, test and tooling work. Most arrive from a link and stay two to five minutes.
- **Job:** show the real engine captures first, and make every number easy to trust: what was run, when, and where the record is.

## The idea

The site is a workshop manual for six projects. The material comes from the projects themselves: a scrapyard buggy, a garage workbench, a yard of borrowed tools, a crawler on a causeway. The workshop manual is the print tradition that explains machines with real photographs, numbered callouts, chapter tabs, specification tables and plain warnings. It suits work that is taken apart and measured.

What we take from that tradition, and why each piece carries information:

| Device | What it encodes |
|---|---|
| Numbered callouts with leader lines over real captures | what each part of the picture is, in the project's own terms |
| Chapter numbers and section numbers (1, 1.2, Fig. 1.3) | the projects are chapters of one manual; sections and figures are referenced in the text |
| Thumb-index tabs on the page edge | where you are in the manual, and a way to jump |
| Specification tables | the numbers, each with its evidence mark, date and source file |
| "Not done" notes set like a manual's warning | open items, in the same place on every chapter |
| Print marks for evidence classes (solid, outline, hatched) | how strong a claim is, readable in one colour |
| Drawn plates (line drawings in ink and spot, "Drawing n.0") | one part of the project's world, drawn: the buggy, the killed zone, the workbench, the wheelbarrow |

What we do not take: brand names, logos or cover layouts of any real manual series; fake paper texture; fake wear.

## Tokens

### Colour (two-colour print: ink and one spot colour on cool paper)

| Name | Hex | Role |
|---|---|---|
| paper | `#E9EBE5` | page; a cool grey-green stock, not cream |
| paper-2 | `#DFE2DA` | figure mats, table stripes, tab backs |
| ink | `#1D2320` | text, rules, callout dots; a green-black |
| ink-2 | `#4A534E` | secondary text, captions (tinted toward the paper) |
| rule | `#B9BFB6` | hairlines in tables only |
| spot | `#22614F` | the one spot colour: links, the open tab, leader lines, verified marks |

No other hues. Pictures bring the colour. Contrast (computed): ink on paper 13.3:1, ink-2 on paper 6.6:1, spot on paper 6.0:1, paper on spot 6.0:1.

### Type

- **Archivo** (variable, `wdth` 62 to 125, `wght` 100 to 900), Omnibus-Type, OFL. One family for everything set in words. Display uses the condensed end (`wdth` 62 to 70, `wght` 800 to 860) like a manual's chapter heads. Text uses `wdth` 100, `wght` 400, 17 to 18 px, line-height 1.55. The width axis is the type treatment: headings are narrow and heavy, body is normal width.
- **B612 Mono** (Airbus, OFL), only for source file paths, commit hashes and file names in the spec tables. Never for headings, labels or decoration.
- Numbers: `font-variant-numeric: tabular-nums` in tables and callout markers.
- Scale (px): 15 caption, 17.5 body, 22 lead, 30 h3, 44 h2, 64 to 120 h1 (clamped). Sentence case everywhere. No all-caps labels and no tracked eyebrows.

### Space and shape

- 4 px base. Section gaps vary by weight: 96 px between chapters, 40 px inside a chapter.
- Radius 2 px on figures only. Tables, tabs and notes are square. No shadows, no blur, no gradients.

### Evidence marks (key to symbols)

Drawn as 11 px squares in one colour, so the meaning survives a black-and-white print:

| Class | Mark |
|---|---|
| verified | solid spot square |
| measured | spot outline square with a centre dot |
| ci | ink outline square with one diagonal |
| documented | ink dotted outline square |
| planned | ink outline square, hatched |

Each mark sits before its word ("verified"), never alone, and the key is on the start page and every chapter.

## Layout

Left-aligned, asymmetric. Desktop grid: 12 columns in a 76 rem frame, plus a 3.25 rem tab strip on the right edge at 75 rem and wider.

Start page:

```
| obelaiquality                                   Contents  GitHub |  tabs
|                                                                   | [1]
| Games and the tools that build them,          (h1, condensed,     | [2]
| with the test records left in                  spans 9 cols)      | [3]
| Lead: 2 sentences, 60ch                                           | [4]
| +-----------------------------------------------+  1 Player buggy | [5]
| | Scrap Bastion capture, 8 cols                 |  2 Crates ...   | [6]
| |   (1)--   (2)--  (3)--                        |  3 AI buggy     |
| +-----------------------------------------------+  4 HUD          |
| Fig. 0.1 caption                                                  |
|                                                                   |
| Contents                         (dot leaders, chapter numbers)   |
| 1  Scrap Bastion ............ game prototype, Unreal 5.9 .. not accepted
| ...                                                               |
| Key to evidence marks                                             |
|                                                                   |
| Chapter spreads, one per project, alternating nothing:            |
| [capture with callouts, 7 cols] [5 cols: "1" big, title,          |
|                                  one paragraph, 3 spec rows,      |
|                                  Not done: one line,              |
|                                  "Open chapter 1"]                |
```

Chapter page:

```
| tabs: current tab pulled out in spot colour                       |
| Chapter 3                                                         |
| Borrowed Trouble (h1)                    Status note (4 cols)     |
| Lead                                                              |
| [Fig. 3.1 hero capture with callouts, full frame]  [callout key]  |
| 3.1 What it is        (7 cols prose)   | Not done (5 cols)        |
| 3.2 Specifications    full-width spec table                       |
| 3.3 Figures           2-column figures, Fig. 3.2 ...              |
| Previous chapter / Next chapter (text links, no boxes)            |
```

Phone: one column. The tab strip becomes a row of six numbered tabs under the header that scrolls sideways. Callout keys go under the figure; the numbered dots stay on the picture.

## Drawn plates

Some chapters have one drawn plate in the right column, above "Not done" (`src/components/Plate.astro`). Rules:

- The caption always says "Drawing", never "Fig.", so nobody reads it as a capture.
- A drawing shows only facts from its own chapter: modules that exist, numbers from `projects.mjs`, parts that are in the real capture.
- Only ink, ink-2, paper-2 and the spot colour. Spot is for leader lines and arrows only.
- Simple shapes, about six segments a shape at most. Numbered discs use the same key list as the captures.
- The capture comes first on a phone: the plate sits after the "What it is" text.

## Motion

One orchestrated moment: on the start page, the leader lines on the cover capture draw from the dot to the label, one after another (stroke-dashoffset, 600 ms each, 90 ms apart, ease-out `cubic-bezier(0.16, 1, 0.3, 1)`), once. Everything else answers the reader: the hovered tab slides out 6 px; a callout dot and its key line highlight together on hover or focus. Content is visible without JavaScript. `prefers-reduced-motion` shows the finished state.

## Copy

- Plain, specific, sentence case. Verb-object links: "Open chapter 2", "See the coming-soon page". No "→" glyphs on links, no "Learn more".
- No middle-dot meta strings. Kind and engine go into the spec table.
- Never invent a number. Every number comes from `src/data/projects.mjs` with its source.

## Review against the generic default

A first plan for "game developer portfolio" lands on a dark page, neon accent, HUD frames and a grid of rounded project cards; the first hub build was a softer version of that (near-black, amber, cards with hover lift, all-caps eyebrow, "→" links, 01/02/03 on rules that are not a sequence). A first plan for "engineer who documents carefully" lands on cream paper, a high-contrast serif and a terracotta accent. This plan avoids both: cool grey-green paper, one green spot colour, a condensed grotesque from one variable family, and structure taken from a real print tradition where every device carries data. The one bold element is the callout layer on real captures. Everything else stays quiet.

Changes made after review: dropped a manila tag colour (a second accent with no job), dropped a planned stencil display face (costume), and limited the mono face to file paths.
