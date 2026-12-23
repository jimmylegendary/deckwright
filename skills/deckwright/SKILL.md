---
name: deckwright
description: "Compile interactive, zero-overflow 1920x1080 technical presentation HTML decks featuring 5 WCAG-AA themes (engineering-whiteprint, tokyo-night, swiss-grid, blueprint, corporate-clean), dual-target theme-adaptive .dg inline/standalone SVG diagrams, 6 interactive widgets (multi-lens comparison matrix + inspector, clickable SVG architecture map, counterfactual switches, sequence steppers, hot-swappable benchmark/Log-Log Pareto charts, and visual FAQs), 2-way remote action-cue synced 4-card Presenter Mode with spoken scripts and Q&A defense memos, spoken Anti-Slop verification, and headless Chrome DOM/SVG-bbox QA."
---

# deckwright: Interactive Technical Presentation Compiler & 3-Gate QA Studio

Use `deckwright` whenever authoring a **technical seminar, architecture deep-dive, protocol review, paper defense, or interactive engineering briefing** where static bullet slides fall short. `deckwright` compiles modular HTML chapters and semantic SVGs into a self-contained offline bundle (`0` CDN requests, `0` external fonts), pairs live interactive widgets with two-way Presenter Mode remote cues, and enforces deterministic 3-gate quality assurance including headless Chrome DOM and SVG bounding-box checks.

CLI entry point: `<skill-dir>/scripts/deckwright` (`--help` for all options).

---

## Core Architecture & Signature Capabilities

1. **Offline `1920x1080` Engineering Design System (`engineering-whiteprint` + 4 Themes)**:
   - Fixed `1920x1080` coordinate canvas (`1744x944 px` usable content box) scaled uniformly by `runtime.js` across laptops, projectors, Presenter Mode preview iframes, `O` overview thumbnails, and `2x2` contact sheets without layout reflow.
   - Five contrast-audited (`--text-3 >= 4.5:1` WCAG AA) themes cycled live with `T`: **`engineering-whiteprint`** (default 40px architectural grid, sharp corners, navy/royal-blue/vermilion inks), **`tokyo-night`**, **`swiss-grid`**, **`blueprint`**, and **`corporate-clean`**.
2. **Single-Source Theme-Adaptive `.dg` SVG Diagrams (`<deck-dir>/src/diagrams/*.svg`)**:
   - Authored once with semantic CSS classes (`.bx`, `.bx-acc`, `.bx-hot`, `.bx-dash`, `.bx-zone`, `.ln*`, `.pill-*`, `.t-*`), then compiled by `deckwright build` into **both** inline theme-reactive `<svg>` inside `<deck-dir>/index.html` and standalone valid `.svg` files under `<deck-dir>/assets/diagrams/*.svg`.
3. **Six Interactive Widgets + Hot-Swappable Data Engine**:
   - **Multi-Lens Comparison Matrix (`[data-widget="matrix"]` + `<deck-dir>/data/matrix-data.js`)**: `T1/T2/T3` lens tabs, `Core/Full` cohort toggle, 7-step ordinal `.gr` chips (`Lowest..Highest`, `Target` hatch, `N/A`, `Impossible`), and live `.insp` SVG bar profile + primary-source inspector.
   - **Interactive SVG Architecture Map (`.am-wrap[data-widget="select"]`)**: Clickable `g.am-node[data-key]` boxes (solid implemented + dashed fail-closed design contracts) paired with `.kv-row` contract inspector cards.
   - **Counterfactual Switchboard (`[data-widget="cf"]`)**: `role="switch"` `.sw` toggles disabling one mechanism at a time to expose broken contracts and measured KPI losses.
   - **Sequence Flow Stepper (`[data-widget="stepper"]`)**: Step rail + `Prev/Next` controls synchronized with `[data-steps]` live SVG highlighting and `.eq` invariant cards.
   - **Declarative Results & Multi-View Log-Log Pareto (`<deck-dir>/data/experiment-results.js`)**: Update benchmark KPIs, bar/scatter/line charts, status badges, and 3-view (`[data-pview]`) small-multiple Pareto frontiers without editing slide HTML.
   - **End-of-Chapter Visual FAQ (`.faq-grid[data-widget="select"]`)**: `Q1..Q4` buttons swapping dedicated visual answer `.dg` SVGs + takeaway strips.
4. **Two-Way Synced 4-Card Presenter Mode (`S`) & Defense Memos**:
   - Every slide carries `<aside class="notes">` with `<div class="script">` (`.script-step` beats, clickable green `<button class="act-cue" data-act="...">` remote widget triggers, blue `<span class="stage-cue">` gaze pointers, and `7.1:1` orange `<strong>` anchor terms) plus `<div class="qa">` **Defense Memos** for tough technical Q&A.
   - Pressing `S` opens the draggable 4-card Presenter Window (`CURRENT`, `NEXT`, `SPEAKER SCRIPT`, `TIMER`). Clicking any green `.act-cue` chip in Presenter View remotely switches the active widget state on **both** the audience projector window (`BroadcastChannel`) and the presenter preview (`postMessage`).

---

## Step-by-Step Workflow

### Step 1. Plan Chapters, Visuals, and Explicit Scope Boundaries
- Divide the talk into logical chapters (`ch0` Cover, `ch1` Framing & Multi-Lens Matrix, `ch2..chN` Core Architecture / Lifecycles / Evaluation, closing with a 4-question `.faq-grid` visual FAQ slide).
- Configure `<deck-dir>/deck.config.json` with `title`, `language` (`"en"` default or `"ko"`), `expected_slides`, `dense_slides`, `required_acts` per interactive slide, and any domain-specific `forbidden_patterns` or `footnote_slides`.

### Step 2. Scaffold the Self-Contained Deck Workspace
```bash
<skill-dir>/scripts/deckwright init <target-deck-dir> \
  --title "Deck Title" \
  --subtitle "One-line core architectural thesis" \
  --kicker "SYSTEMS ARCHITECTURE DEEP-DIVE"
```
`init` vendors the offline runtime (`<deck-dir>/assets/`), portable build/audit tools (`<deck-dir>/tools/`), `<deck-dir>/deck.config.json`, `<deck-dir>/data/matrix-data.js`, `<deck-dir>/data/experiment-results.js`, and an immediately passing **8-slide canonical starter deck** (`<deck-dir>/src/slides/ch0..ch3.html` + `<deck-dir>/src/diagrams/*.svg`) demonstrating all 8 slide archetypes. Adapt directly from these working slide and SVG structures rather than writing untokenized HTML/CSS from scratch.

### Step 3. Author Slides, `.dg` SVGs, Datasets, and Spoken Scripts
Read the progressive reference guides before authoring each layer:
- Slide anatomy, CSS tokens, card/badge/grade/table classes, and visual-first character budgets: [design-and-layout.md](./references/design-and-layout.md)
- Theme-adaptive `.dg` SVG classes, arrow markers, `viewBox` budgets, and zero-clipping box geometry: [svg-diagram-grammar.md](./references/svg-diagram-grammar.md)
- HTML markup and JS schemas for all 6 interactive widgets and `window.DECK_RESULTS` charts/Pareto: [widgets-and-data.md](./references/widgets-and-data.md)
- Spoken `<aside class="notes">` authoring, `.act-cue` / `.stage-cue` / `.qa` rules, spoken Anti-Slop gate (`en` and `ko`), and parallel multi-worker `--chapters` builds: [script-and-qa-gates.md](./references/script-and-qa-gates.md)

### Step 4. Compile and Run All Three Deterministic QA Gates (Mandatory Before Delivery)
Never deliver a deck without `PASS` on all three gates and visual inspection of contact sheets:

```bash
# Run full assembly (index.html + standalone SVGs + SPEAKER_SCRIPT.md) + Gates 1, 2, and 3:
<skill-dir>/scripts/deckwright check-all --deck <target-deck-dir> --screenshots

# Render 2x2 (4 slides per 1920x1080 PNG) contact sheets in light & dark themes and inspect them:
<skill-dir>/scripts/deckwright contact-sheet --deck <target-deck-dir>
<skill-dir>/scripts/deckwright contact-sheet --deck <target-deck-dir> --theme tokyo-night
```

Individual gate commands during iteration:
- **`deckwright build --deck <dir>`**: Compiles `<deck-dir>/src/slides/ch*.html` + `<deck-dir>/src/diagrams/*.svg` into `<deck-dir>/index.html`, `<deck-dir>/assets/diagrams/*.svg`, and `<deck-dir>/SPEAKER_SCRIPT.md` (supports `--chapters ch1,ch2 --base-slide N --out <slice-html>` for parallel chapter workers).
- **`deckwright verify --deck <dir>` (Gate 1)**: Verifies `0` external URLs/CDNs/`@import`/`../` paths, `100%` `<aside class="notes">` with `.script` + `<strong>` + `.qa` defense memos, `0` leaked presenter-meta words or `.s-lede`/`.quote` prose blocks, `>= 1` visual media per slide, and active visible body text `<= 620` chars (`<= 860` on `dense_slides`).
- **`deckwright audit-script --deck <dir>` (Gate 2)**: Verifies `100%` `.act-cue` interactive action coverage (`>= 2` `.stage-cue` on static slides) and enforces spoken Anti-Slop rules (sentence rhythm with both flowing walkthrough and short punchy sentences, antithesis cap, and `0` AI/meta cliches).
- **`deckwright qa --deck <dir>` (Gate 3)**: Headless Chrome QA across `1440x900` and `1920x1080` checking `0` console/page/network/external errors, `0` DOM/text/SVG-text-outside-box overflow across every widget state and all 5 themes, `N` drawer contrast `>= 4.5:1`, `O` overview thumbnails, and `S` Presenter popup remote `.act-cue` widget synchronization.
