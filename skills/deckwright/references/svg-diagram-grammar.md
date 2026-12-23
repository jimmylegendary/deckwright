# Theme-Adaptive Inline & Standalone SVG Diagram Grammar (`.dg`)

## 1. Authoring Once in `<deck-dir>/src/diagrams/<name>.svg`

Every diagram is authored once as a single root `<svg class="dg" viewBox="0 0 W H" ...>` file in `<deck-dir>/src/diagrams/<name>.svg` without hardcoded hex colors.

In `<deck-dir>/src/slides/ch*.html`, embed a diagram inside `<figure class="fig">` using the directive comment `&lt;!--#svg &lt;name&gt;--&gt;` (for example, `&lt;!--#svg s01-hero-pipeline--&gt;`).

When `deckwright build` (or `<deck-dir>/tools/build_deck.py`) runs, it performs two actions from that single source:
1. **Inlines `<svg class="dg">`** directly into `<deck-dir>/index.html`, inheriting live CSS custom properties (`--bg`, `--surface`, `--text-1..3`, `--accent-2`, `--viz-1..3`) so pressing `T` recolors every box, arrow, pill, and label across all 5 themes instantaneously.
2. **Emits a standalone valid `.svg`** into `<deck-dir>/assets/diagrams/<name>.svg` with an embedded `<style>` block (light-theme fallback variables + `.dg` CSS rules) and arrow `<defs>` so every diagram can also be opened independently or reused in papers and docs.

## 2. Required Root Attributes & Accessibility

Every `<deck-dir>/src/diagrams/<name>.svg` MUST:
- Have `class="dg"` (or `class="dg am-svg"` for clickable architecture maps) on `<svg>`.
- Carry unique `<title id="<slug>-t">` and `<desc id="<slug>-d">` referenced by `aria-labelledby="<slug>-t <slug>-d"`. (`results-renderer.js` automatically strips cloned IDs inside `.overview` thumbnails so `dupIds()` stays `0`.)
- Size `viewBox="0 0 W H"` to fit the slide's available vertical space without triggering `slide-scroll` or `out-of-content-box`:
  - Full-width slide with a 1-row `.strip` below: `viewBox="0 0 1744 450"` to `1744 560`
  - Cover hero pipeline above `.chap-strip`: `viewBox="0 0 1680 180"`
  - Right-hand FAQ panel (`faq-stage`) above a 1-row `.strip`: `viewBox="0 0 1160 360"` to `1160 440`
  - Architecture map left column (`am-wrap`): `viewBox="0 0 1160 660"` to `1200 740`
  - Stepper left column (`stp.wide`) below `.stp-rail`: `viewBox="0 0 1160 520"` to `1160 560`

## 3. Semantic CSS Vocabulary Inside `.dg`

Never hardcode `fill="#..."` or `stroke="#..."`. Always use the theme-aware `.dg` classes:

| Category | Class | Meaning / Visual Role |
|---|---|---|
| **Boxes** | `.bx` | Standard module/step card (`--surface` fill, `--border-strong` 1.5px stroke) |
| | `.bx-soft` | Subtle header/group card (`--surface-2` fill, `--border` stroke) |
| | `.bx-acc` | Highlighted primary/active card (`9% --accent-2` tint, 2px `--accent-2` stroke) |
| | `.bx-hot` | Bottleneck / broken-contract / alert card (`8% --accent-3` tint, 2px `--accent-3` stroke) |
| | `.bx-dash` | Unimplemented / design-contract / fail-closed card (transparent fill, dashed stroke) |
| | `.bx-zone` | Background swimlane / architectural layer band |
| | `.mask` | `--bg` label backing rect placed over connector lines so text never collides with strokes |
| **Lines & Arrows** | `.ln` + `marker-end="url(#dg-ah)"` | Standard flow connector (`--text-2`, 2px) |
| | `.ln-acc` + `marker-end="url(#dg-ah-acc)"` | Primary / critical-path connector (`--accent-2`, 2.5px) |
| | `.ln-dash` + `marker-end="url(#dg-ah-dash)"` | Contract / optional / unimplemented connector (dashed `--text-3`) |
| | `.ln-hot` + `marker-end="url(#dg-ah-hot)"` | Fault / stall / invalidated path (`--accent-3`, 2.5px) |
| **Status Pills** | `.pill-bg` | Neutral pill (`rx="13..15"`) |
| | `.pill-acc` + `.t-inv` | Solid accent pill with inverted high-contrast text |
| | `.pill-good` / `.pill-warn` / `.pill-bad` | Tinted semantic status pills (implemented / partial / degraded) |
| **Bars & Charts** | `.bar-track`, `.bar-1..3`, `.bar-good/warn/bad/muted` | Theme-adaptive bar fills inside custom conceptual SVGs |
| | `.area-1..3`, `.grid-ln`, `.axis-ln` | Curve areas, hairline grid, and axes |
| **Typography** | `.t-k` | `13px` bold monospace uppercase/section kicker (`--accent-2`) |
| | `.t-h` | `21px` bold node/card title (`--text-1`) |
| | `.t-b` | `17px` body label (`--text-2`) |
| | `.t-s` | `14px` caption / sub-label / pill text (`--text-3`) |
| | `.t-m` | `15px` monospace code/identifier (`--text-2`) |
| | `.t-num` | `21px` bold monospace metric (`--text-1`) |
| | `.t-acc` / `.t-warn` / `.t-inv` | Color modifiers (accent, warning/hot, inverted ink on `.pill-acc`) |

## 4. Preventing `svg-text-outside-its-box` (Checked by Gate 3 Browser QA)

Gate 3 (`deckwright qa`) measures the actual rendered `getBoundingClientRect()` of every `<text>` element in headless Chrome against both the enclosing `<svg>` and any sibling `<rect>` inside the same `<g>`. To guarantee `0` clipping failures:

1. **Group Each Box With Its Own Text (`<g><rect .../><text .../></g>`)** and leave generous horizontal and vertical padding:
   - ASCII glyphs at `.t-h` (`21px`) average `11-13px` per character (CJK glyphs average `19-21px`). Add at least **`36px` total horizontal padding** (`18px` left + `18px` right).
   - For pills (`height="28"` or `30`), center text with `text-anchor="middle"` at `x = rect.x + rect.width / 2` and `y = rect.y + rect.height * 0.66`, and size `rect.width >= (char_count * 9.5) + 28`.
2. **Never Put External Labels Inside the Same `<g>` as a Small `<rect>`**:
   - If a `<text>` label sits outside or next to a small swatch/bar `<rect>`, keep the `<rect>` in its own `<g>` so the text center does not fall inside a smaller sibling `<rect>`.
3. **Interactive Stepper & Architecture-Map Hooks Inside SVGs**:
   - Inside `[data-widget="stepper"]`, tag SVG groups with `<g data-steps="1">` or `<g data-steps="2 3">`. `widgets.js` automatically toggles `.on` (thick accent stroke + tint) and `.dim` (`opacity: 0.28`) as the speaker steps through `1..N`.
   - Inside `div.am-wrap[data-widget="select"]`, build clickable nodes as:
     ```xml
     <g class="am-node" data-key="wal" role="button" aria-label="wal-group-appender">
       <rect class="box" x="24" y="182" width="500" height="82" rx="6"/>
       <text class="nm" x="44" y="216">wal-group-appender</text>
       <text class="rl" x="44" y="244">CRC32C ring batching + parallel disk append</text>
     </g>
     ```
     Add `design` (`class="am-node design"`) for unimplemented contract nodes (renders dashed border automatically).
