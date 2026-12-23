# Speaker Scripts, Anti-Slop Rules, Parallel Authoring & 3-Gate QA

## 1. `<aside class="notes">` Anatomy (Mandatory on Every Slide)

Every `<section class="slide ...">` MUST contain an `<aside class="notes">` block with **two required sections**:

1. **`<div class="script">`** -- Natural spoken talk track divided into `<div class="script-step">` beats:
   - **On interactive slides**: Start each beat with one or more clickable green remote-action buttons:
     ```html
     <button type="button" class="act-cue" data-act="select:q2">Click: Q2 Joint Consensus</button>
     ```
     Clicking `.act-cue` inside the `S` Presenter popup (or `N` drawer) remotely triggers the widget on **both** the audience projector window and the presenter's `CURRENT` preview iframe. Every widget state listed in `<deck-dir>/deck.config.json` `required_acts` (or auto-discovered on the slide) must appear in `.act-cue`.
   - **On non-interactive slides**: Include **at least 2** visual pointer/gaze cues across the steps:
     ```html
     <span class="stage-cue">Gaze: Left 3x3 evaluation grid (Panel A)</span>
     ```
   - Highlight key spoken anchor phrases with `<strong>...</strong>` (rendered in `7.1:1` high-contrast orange `#f0883e` in both Presenter Mode and the `N` drawer).
2. **`<div class="qa">`** -- **Defense Memo**:
   - Anticipates sharp technical critiques, corner cases, and evaluation boundaries, answering them directly with mechanism-level facts.

---

## 2. Passing Gate 2 -- Spoken Anti-Slop Rules (`deckwright audit-script`)

`deckwright audit-script` enforces natural spoken presentation rhythm and blocks stiff AI-generated prose (default profile `"language": "en"` in `<deck-dir>/deck.config.json`, plus built-in `"ko"` support):

| Check | English (`"en"`, default) | Korean (`"ko"`) |
|---|---|---|
| **Sentence Count & Budget** | `>= 5` sentences; `340-1450` chars static, `500-2300` chars interactive | `>= 5` sentences; `260-950` chars static, `420-1650` chars interactive |
| **Interactive Action Cues** | `100%` of `required_acts` covered by `.act-cue` (`>= 2` `.stage-cue` on static slides) | Same (`100%` `.act-cue` / `>= 2` `.stage-cue`) |
| **Antithesis Cap** | `"not just/only/merely X, but Y"` `<= 1` per slide & `<= 1.5 / 1k chars` | `"A-ga anira B"` `<= 1` per slide & `<= 1.3 / 1k chars` |
| **Sentence Rhythm** | `>= 1` flowing walkthrough sentence (`>= 110` chars) AND `>= 1` punchy sentence (`<= 60` chars) | `>= 1` flowing sentence (`>= 85` chars) AND `>= 1` punchy sentence (`<= 38` chars) |
| **Banned Cliches & Slop** | `0` hits of `delve`, `tapestry`, `testament to`, `this slide shows/illustrates`, `game-changer`, `paradigm shift`, `revolutionary`, `in conclusion`, `to summarize`, `it is important to note that` | `0` connective-comma hits (`C-11`), formal ending ratio `<= 48%` & `< 3` streak (`E-2`), `0` meta/hype cliches |

---

## 3. Scaling to 30-50+ Slides with Parallel Chapter Workers

Because `<deck-dir>/index.html` is compiled from `<deck-dir>/src/slides/ch0.html` .. `chN.html` + `<deck-dir>/src/diagrams/*.svg`, large decks can be authored in parallel across workers without merge conflicts:

1. Lock `<deck-dir>/deck.config.json`, `<deck-dir>/data/matrix-data.js`, `<deck-dir>/data/experiment-results.js`, and the slide numbering assignment per chapter (`ch0`: S01, `ch1`: S02-S06, `ch2`: S07-S12, ...).
2. Assign disjoint chapter files (`<deck-dir>/src/slides/chK.html`) and diagram prefixes (`<deck-dir>/src/diagrams/chK-*.svg`) to each worker.
3. Each worker builds and verifies its assigned chapter slice in isolation before returning:
   ```bash
   <skill-dir>/scripts/deckwright build --deck <deck-dir> --chapters ch2,ch3 --base-slide 7 --out /tmp/slice-w2.html
   <skill-dir>/scripts/deckwright verify --deck <deck-dir> --html /tmp/slice-w2.html --base-slide 7 --expect 10 --skip-global
   <skill-dir>/scripts/deckwright audit-script --deck <deck-dir> --html /tmp/slice-w2.html --base-slide 7 --expect 10
   ```
4. Once all chapters land, run full assembly and all 3 gates + contact sheets:
   ```bash
   <skill-dir>/scripts/deckwright check-all --deck <deck-dir> --screenshots
   <skill-dir>/scripts/deckwright contact-sheet --deck <deck-dir>
   <skill-dir>/scripts/deckwright contact-sheet --deck <deck-dir> --theme tokyo-night
   ```

---

## 4. Gate 3 Browser QA (`deckwright qa`)

- Serves `<deck-dir>` on a random ephemeral localhost port (`41000-48999`) and terminates its own child PID cleanly on exit.
- Validates **every slide and every interactive widget state** at both **`1440x900`** and **`1920x1080`**:
  - `console_errors == 0`, `page_errors == 0`, `broken_requests == 0`, `external_requests == 0`, `duplicate_ids == 0`
  - `overflow == 0` (`slide-scroll`, `out-of-content-box`, `clipped`, `child-overflow`, `text-outside-box`, `svg-text-outside-svg`, `svg-text-outside-its-box`, `footer-source-truncated`)
  - Exercises keyboard navigation, `matrix` lenses/views, `select` tabs/FAQs/SVG `am-node` clicks, `cf` switches, `stepper` steps, `pview` Pareto views, `T` 5-theme cycle, `N` drawer contrast (`>= 4.5:1`), `O` overview grid, and `S` Presenter popup remote `.act-cue` synchronization.
- Always visually inspect the rendered `2x2` PNG sheets from `deckwright contact-sheet` in both light and dark themes before final delivery.
