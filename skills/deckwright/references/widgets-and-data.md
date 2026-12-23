# Interactive Widgets & Hot-Swappable Data Reference

All interactive widgets initialize synchronously via `<deck-dir>/assets/widgets.js` and `<deck-dir>/assets/results-renderer.js` **before** `<deck-dir>/assets/runtime.js`. Never rely on element `id` attributes inside slides (because `O` overview clones every slide); scope everything inside `[data-widget="..."]` or `[data-results="..."]`.

Every interactive widget automatically synchronizes two-way with Presenter Mode (`S`) and the Notes Drawer (`N`) via `<button type="button" class="act-cue" data-act="<kind>:<value>">`.

---

## 1. Multi-Lens Comparison Matrix (`[data-widget="matrix"]` + `<deck-dir>/data/matrix-data.js`)

Compares prior-art baselines against shipped capabilities and explicit roadmap targets across multiple orthogonal lenses (`T1`, `T2`, `T3`) and `core` vs. `full` cohorts, with a live right-hand evidence inspector (`.insp`).

- **HTML Shell**:
  ```html
  <div class="mx-wrap" data-widget="matrix">
    <div class="mx-left">
      <div class="mx-bar">
        <div class="tabs" role="tablist" aria-label="Lens selector">
          <button class="tab" type="button" role="tab" data-lens="t1">T1 Safety &amp; Latency</button>
          <button class="tab" type="button" role="tab" data-lens="t2">T2 Operability</button>
          <button class="tab" type="button" role="tab" data-lens="t3">T3 Flexibility</button>
        </div>
        <div class="tabs" aria-label="Cohort scope">
          <button class="tab sm" type="button" data-view="core">Core Cohort</button>
          <button class="tab sm" type="button" data-view="full">Full View</button>
        </div>
      </div>
      <div class="mx-scroll tscroll" aria-live="polite"></div>
      <div class="hstack" style="justify-content:space-between">
        <p class="mx-foot fn"></p>
        <div class="glegend"><span class="gr" data-g="1">Lowest</span><span class="gr" data-g="2">Low</span><span class="gr" data-g="3">Low-Mid</span><span class="gr" data-g="4">Mid</span><span class="gr" data-g="5">Mid-High</span><span class="gr" data-g="6">High</span><span class="gr" data-g="7">Highest</span><span class="gr goal">Target</span><span class="gr na">N/A</span></div>
      </div>
    </div>
    <div class="insp c" aria-live="polite"></div>
  </div>
  ```
- **Presenter `data-act` tokens**: `lens:t1`, `lens:t2`, `lens:t3`, `view:core`, `view:full`, `tool:<tool_id>`.
- **Dataset (`window.DECK_MATRIX` in `<deck-dir>/data/matrix-data.js`)**:
  - `classes`: `[{ id, name, sub }]` (rowspans recompute dynamically whenever `core`/`full` toggles)
  - `lenses`: `{ t1: { short, text, foot, grades: [[colKey, label, subLabel], ...] }, ... }`
  - `tools`: `[{ id, cls, core: true|false, primary?: true, goal?: true, ref?: true, name, when, t1: { m, acc?, <colKey>: "High" | {goal:"Highest"} | {na:"N/A"} | [["High","Local"],["Mid","WAN"]], n?: {w,k,s} }, insp: { facts:[], trade, caveat:[], src } }]`

---

## 2. Generic Selector (`[data-widget="select"]`) -- Tabs, Architecture Map, & Chapter FAQs

Pairs any `[data-key="<k>"]` triggers with `[data-panel="<k>"]` panels inside the same `[data-widget="select"]` container (`data-initial="<k>"` sets initial active key).
- **Presenter `data-act` token**: `select:<k>`.
- **Three Signature Layouts Powered by `[data-widget="select"]`**:
  1. **Code / Level / Cohort Tabs**: `.tabs` bar of `button.tab[role="tab"][data-key="..."]` above `.lv-panels` > `.lv-panel[data-panel="..."]`.
  2. **Interactive SVG Architecture Map (`.am-wrap`)**: Left `<figure class="fig">` inline `.dg.am-svg` containing `<g class="am-node" data-key="...">` nodes + Right `.vstack` of `<div class="c acc" data-panel="...">` `.kv-row` specification cards (`Input`, `Role`, `Output`, `Boundary`, status `.bd`).
  3. **End-of-Chapter Visual FAQ (`.faq-grid`)**: Left `.faq-list` of 4 `button.faq-q[data-key="q1..q4"]` questions + Right `.faq-stage` of 4 `.faq-panel[data-panel="q1..q4"]` blocks, each showing a dedicated visual answer diagram (`.dg` SVG) and compact 2-3 card `.strip`.

---

## 3. Counterfactual Component Toggle (`[data-widget="cf"]`)

Proves why every subsystem/invariant earns its complexity by turning one mechanism `OFF` at a time and showing the broken circuit path + measured KPI degradation.
- **HTML Shell**: Left column of `button.sw[role="switch"][data-cf="<id>"]` + Right column of `[data-variant="all"]` and `[data-variant="<id>" hidden]`.
- **Presenter `data-act` tokens**: `cf:<id>` (turns `<id>` OFF) and `cf:all` (restores all ON).

---

## 4. Multi-Step Sequence Stepper (`[data-widget="stepper"]`)

Walks through a 4-6 step protocol or algorithm while simultaneously highlighting the active stage inside the accompanying `.dg` SVG (`<g data-steps="1 3">`).
- **HTML Shell**: `.stp.wide[data-widget="stepper"]` > `.stp-flow` (`.stp-rail` of `button.stp-dot[data-step="1..N"]` + `<figure class="fig">` SVG) + `.stp-panel.c` (`.stp-card[data-step="1..N"]` + `.stp-nav` with `[data-nav="prev"]` / `[data-nav="next"]` / `.cnt`).
- **Presenter `data-act` tokens**: `step:1` .. `step:N`.

---

## 5. Declarative Hot-Swappable Results & Multi-View Pareto (`<deck-dir>/data/experiment-results.js`)

Keep benchmark metrics in `<deck-dir>/data/experiment-results.js` (`window.DECK_RESULTS`) and reference `<div data-results="<slot-name>"></div>` on slides:

- **Built-in Top Slots**:
  - `data-results="status"` <- renders `R.status` (`campaign_preview` / `campaign_partial` / `campaign_final`) + `R.generated_at`
  - `data-results="baseline-note"` <- renders `R.baseline_label` + `R.provenance[]` hover chips
- **Declarative `R.slots["<slot-name>"]` Kinds**:
  - `kind: "kpis"` -- `{ items: [{ label, value, unit, sub, badge, tooltip }], compact: true }`
  - `kind: "chips"` -- `{ items: [{ text, tooltip, tone }] }`
  - `kind: "hbars"` -- `{ rows: [{ label, sub?, value, note? }], options: { w, labelW, rowH, unit, dec, max, refs: [{ v, label }] } }`
  - `kind: "gbars"` -- `{ groups: [{ label, sub?, vals: [v1, v2], note? }], series: [{ name, n: 1 }, { name, n: 2 }], options: { w, labelW, unit, max, refs } }`
  - `kind: "tiers"` -- `{ title, segments: [{ label, count, tone: "good"|"primary"|"accent"|"dashed" }] }`
  - `kind: "lines"` -- `{ categories: ["16","64","256"], series: [{ name, short, n: 1, vals: [...] }], options: { w, h, ymin, ymax, step, refY: 0, refLabel } }`
  - `kind: "scatter"` -- `{ points: [{ x, y, series: 1, t: ["title","line2"] }], options: { w, h, lo, hi, log: true, title, xl, yl } }`
  - `kind: "table"` -- `{ size: "sm", columns: [{ label, align: "l"|"r"|"c" }], rows: [{ tone?: "primary"|"sum", bold_first?: true, cells: [...] }] }`
  - `kind: "combo"` -- `{ layout: "cols r-7-5", children: [ <chartSpec>, <tableOrVstackSpec> ] }`
  - `kind: "pareto"` -- Multi-view (`button[data-pview="<view>"]`, remote `pview:<view>`) small-multiple Log-Log Pareto explorer (`candidates`, `points` with `views: { mixed: [x,y], ... }`, automatic per-candidate & global Pareto frontier computation, ringed peak-efficiency point, live `.pv-table` ranking, `.pv-ratio` headline ratio, and `.pv-lim` limitations list).
