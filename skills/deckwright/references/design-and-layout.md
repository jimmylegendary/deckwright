# Design System & Slide Layout Reference (`1920x1080` Engineering Canvas)

## 1. Fixed Canvas & Offline Typography

- **Fixed Design Resolution**: Every slide is authored on a fixed `1920x1080` coordinate canvas (`--pad-x: 88px; --pad-top: 52px; --pad-bot: 84px`, usable content box **`1744x944 px`**). `<deck-dir>/assets/runtime.js` scales `.deck` uniformly (`transform: scale(...)`) so laptops (`1440x900`), 1080p/4K projectors, Presenter Mode `iframe(?preview=N)` cards, `O` overview thumbnails, and `2x2` contact sheets render identically without reflow.
- **Zero External Requests**: `<deck-dir>/assets/fonts.css` binds offline system stacks (`Inter`, `Pretendard`, `Noto Sans KR`, `JetBrains Mono`) with zero Google Fonts `@import` or CDN links.
- **Clean Word-Break Protection**: Wrap hyphenated technical terms in `<span class="nw">Zero-Copy</span>` when preventing mid-term wraps inside tight headers.

## 2. Five Contrast-Audited Themes (`T` Key Cycle)

All five vendored themes lift `--text-3` to **WCAG AA `>= 4.5:1`** contrast and recolor inline `.dg` SVGs and `[data-results]` charts instantaneously via CSS custom properties:

1. **`engineering-whiteprint` (Default)**: Crisp white surface with subtle `40px` engineering grid lines, `0px` architectural corners, deep navy ink (`#0a1e46`), royal blue accent (`#1e5ac4`), and vermilion hot accent (`#c42a10`).
2. **`tokyo-night` (Dark)**: Deep indigo slate (`#1a1b26` / `#24283b`), periwinkle/violet accents (`#7aa2f7` / `#bb9af7`), inverted dark-mode 7-step ordinal grade ramp.
3. **`swiss-grid` (Light)**: 12-column subtle vertical grid rules, high-contrast black borders (`#111111`), Swiss editorial red accent (`#d6001c`).
4. **`blueprint` (Dark)**: Technical blueprint navy (`#0b3a6f`) with `40px` white grid, dashed card strokes, cyan (`#aee1ff`) and amber (`#ffd27a`) inks, plus opaque sticky table headers and tooltips (`#234e7d` / `#14406f`).
5. **`corporate-clean` (Light)**: Soft `6px` radius cards with subtle elevation shadows and slate/blue executive palette.

## 3. Slide Anatomy

### A. Cover Slide (`.slide.cover`)
```html
<section class="slide cover" data-title="Cover">
  <p class="cv-kicker">SYSTEMS ARCHITECTURE DEEP-DIVE</p>
  <h1 class="cv-title">SystemName: <span class="nw">Zero-Copy</span> Storage Pipeline</h1>
  <p class="cv-sub">One-line core thesis -- what mechanism solves which bottleneck under what invariant</p>
  <div class="cv-meta">
    <span class="bd plain mono">Offline Bundle - 5 Themes - 2-Way Presenter Sync</span>
  </div>
  <figure class="fig" style="margin-top:28px"><svg class="dg" viewBox="0 0 1680 184"></svg></figure>
  <nav class="chap-strip" aria-label="Chapters" style="margin-top:32px">
    <a class="chap" href="#/2"><span class="cn">01 - S02-03</span><span class="ct">Framing</span><span class="cs">3-Axis x 3-Lens Matrix</span></a>
  </nav>
  <div class="keys" aria-label="Keyboard Shortcuts">
    <span class="k"><kbd>&larr;</kbd><kbd>&rarr;</kbd> Navigate</span>
    <span class="k"><kbd>S</kbd> Presenter Mode</span>
    <span class="k"><kbd>O</kbd> Overview</span>
    <span class="k"><kbd>T</kbd> Theme</span>
    <span class="k"><kbd>N</kbd> Notes</span>
  </div>
  <aside class="notes">...</aside>
</section>
```

### B. Content Slide (`.slide.s`)
```html
<section class="slide s" data-title="Short Outline Title">
  <header class="s-head">
    <div class="s-kicker"><span class="chip">Ch 1 - Framing</span><span>Section or interaction hint</span></div>
    <h2 class="s-title">Conclusion-Driven Headline -- Link Claim Directly to Mechanism</h2>
  </header>
  <div class="s-body">
    <figure class="fig"><svg class="dg" viewBox="0 0 1744 450"></svg></figure>
    <div class="strip">
      <div class="c primary compact"><p class="c-k">Takeaway 1</p><p class="big-p"><strong>Concise keyword summary</strong> -- no prose walls</p></div>
      <div class="c compact"><p class="c-k">Takeaway 2</p><p class="big-p">Metric, invariant, and boundary</p></div>
    </div>
  </div>
  <footer class="s-foot"><span class="s-src">Source: Specification Section, RFC, or Benchmark Cohort</span><span class="s-pg">{{PG}}</span></footer>
  <aside class="notes">...</aside>
</section>
```

## 4. Visual-First Density Budget (Enforced by Gate 1 `verify`)

1. **No `.s-lede` or `.quote` Prose Blocks**: Never put a multi-line subtitle paragraph under `.s-title` or a prose `blockquote.quote` on a slide. Keep narrative explanation inside `<aside class="notes">` and keep slide surfaces visual + compact keyword strips.
2. **Every Slide Must Carry Visual Media**: At least one `<svg>`, `[data-results="..."]` chart slot, or `[data-widget="matrix"]` per slide.
3. **Active Visible Body Character Cap**:
   - Standard slides: **`<= 620` visible body characters** (excluding `<svg>`, `<pre>`, `<header>`, `<footer>`, `.metric-fn`/`.domain-fn`, and inactive hidden widget tabs/steps).
   - Dense slides listed in `<deck-dir>/deck.config.json` `dense_slides` (e.g., Cover or master contract table): **`<= 860` characters**.
4. **Footer Provenance Must Fit One Line**: `.s-foot .s-src` is checked by headless Chrome QA for `scrollWidth <= clientWidth + 1` (`0` `footer-source-truncated`).

## 5. Layout, Card, Badge, Grade & Table Primitives

- **Grids & Strips**:
  - `.strip`: Single-row equal-width horizontal card strip (`grid-auto-flow: column; grid-auto-columns: minmax(0,1fr)`).
  - `.cols.c2` .. `.cols.c6`: Equal 2..6 columns.
  - `.cols.r-7-5`, `.r-5-7`, `.r-8-4`, `.r-3-2`, `.r-2-3`: Asymmetric two-column splits.
  - `.vstack` / `.hstack` / `.sp` (flex spacer).
- **Cards (`.c`)**:
  - `.c` (standard surface), `.c.compact` (`13px 18px` tight padding), `.c.soft` (`--surface-2`), `.c.primary` (4px left accent bar + tinted fill for primary takeaways), `.c.acc` (3px top accent bar for inspector cards), `.c.warn` (4px amber warning bar for limitations/broken contracts), `.c.muted` (dashed border for unimplemented design contracts).
  - Typography inside cards: `.c-k` (14px mono kicker), `.c-h` (23px bold heading), `.big-p` (20px concise takeaway), `.fn` (15px secondary note), `.eq` (monospace formula box), `.kv-row` (key-value specification row).
- **Status Badges (`.bd` -- shape + dot, never color alone)**:
  - `.bd.impl` / `.bd.fin` (solid green dot -- implemented / verified)
  - `.bd.part` / `.bd.prev` (solid amber dot -- partial / preview)
  - `.bd.design` (dashed border + hollow ring -- design contract / fail-closed)
  - `.bd.next` (hollow accent ring -- next milestone)
  - `.bd.bad` (solid red dot -- failed / degraded)
  - `.bd.hyp` (accent dot + mono -- analytical model)
  - `.bd.plain` / `.bd.plain.mono` (dotless pill tag)
- **7-Step Ordinal Grade Chips (`.gr`)**:
  - `<span class="gr" data-g="1..7">Lowest..Highest</span>` (`data-g="0"` for `Impossible`, `.gr.goal` diagonal hatch for unshipped target, `.gr.na` for `N/A`), plus `.glegend` legend strip.
- **Tables & KPIs**:
  - `.tb` (`.tb.lg` 19px, `.tb.sm` 15px), sticky `<th>`, `.r` right-aligned tabular numbers, `.c` centered, `tr.primary` highlighted row, `tr.sum` bold total row, wrapped in `.tscroll` when scrollable.
  - `.c.kpi.compact` (`.kl` label, `.kv` 44px value + `<small>` unit, `.ks` subtext, `.bd.kn` badge).
