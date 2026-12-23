<div align="center">

<img src="./assets/hero-banner.svg" alt="deckwright — Compile Interactive, Zero-Overflow 1920x1080 Technical Slide Decks" width="100%"/>

<br/>

<!-- Language Switcher Banner -->
<p align="center">
  <a href="./README.md"><img src="https://img.shields.io/badge/Language-English_(Default)-0284C7?style=for-the-badge" alt="English (Default)"/></a>
  <a href="./README.ko.md"><img src="https://img.shields.io/badge/Language-Korean_(KR)-1E293B?style=for-the-badge" alt="Korean Documentation"/></a>
</p>

<!-- Validation & Runtime Status Badges -->
<p align="center">
  <a href="https://github.com/jimmylegendary/deckwright/actions/workflows/ci.yml"><img src="https://github.com/jimmylegendary/deckwright/actions/workflows/ci.yml/badge.svg" alt="3-Gate QA & Public Hygiene"/></a>
  <a href="./skills/deckwright/SKILL.md"><img src="https://img.shields.io/badge/Agent_Skill-SKILL.md-38BDF8" alt="Agent Skill SKILL.md"/></a>
  <a href="./skills/deckwright/deckwright_lib/browser_qa.js"><img src="https://img.shields.io/badge/Browser_QA-0px_SVG_Overflow-10B981" alt="Browser QA 0px SVG Overflow"/></a>
  <a href="./tests/test_public_hygiene.py"><img src="https://img.shields.io/badge/Offline_Bundle-0_External_CDN-6366F1" alt="Offline Bundle 0 External CDN"/></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/Node.js-20%2B-339933?logo=nodedotjs&logoColor=white" alt="Node.js 20+"/>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-F59E0B" alt="MIT License"/></a>
</p>

<p align="center">
  <a href="#-live-example-gallery">Example Gallery</a> &bull;
  <a href="#-why-deckwright">Why deckwright?</a> &bull;
  <a href="#-architecture">Architecture</a> &bull;
  <a href="#-six-interactive-widgets--2-way-presenter-view">Widgets &amp; Presenter</a> &bull;
  <a href="#-deterministic-3-gate-qa">3-Gate QA</a> &bull;
  <a href="#-quick-start--agent-skill-install">Quick Start</a> &bull;
  <a href="#-cli-reference">CLI Reference</a>
</p>

</div>

---

**`deckwright`** is an AI agent skill and deterministic slide compiler for authoring **interactive, offline `1920x1080` technical presentations, architecture deep-dives, protocol reviews, and research defenses**.

Instead of generating fragile markdown bullet lists or single-use HTML pages with overflowing boxes and dead CDN links, `deckwright` compiles modular slide chapters (`src/slides/ch*.html`), single-source theme-adaptive vector diagrams (`src/diagrams/*.svg`), and declarative benchmark payloads (`data/*.js`) into a **100% self-contained HTML bundle** verified across **three automated quality gates**—including headless Chromium DOM and SVG `<text>` bounding-box checks across every interactive widget state.

> [!TIP]
> **Using `deckwright` with Claude Code, Codex, Gemini CLI, or Cursor?** Point your agent to [`skills/deckwright/SKILL.md`](./skills/deckwright/SKILL.md) (or install via `npx skills add jimmylegendary/deckwright`). Every scaffolded deck ships with its own portable `tools/` scripts and offline `assets/` runtime.

---

## 🖼 Live Example Gallery

All three reference decks under [`examples/`](./examples) are compiled with `deckwright`, pass all three automated QA gates with **`0 px` DOM/SVG overflow**, and switch instantaneously across 5 WCAG-AA themes via the `T` key.

### 1. PostgreSQL 17 MVCC, Heap Tuples & ARIES WAL Recovery (`engineering-whiteprint` theme)
Source: [`examples/postgres-mvcc-storage/`](./examples/postgres-mvcc-storage) — Compares PostgreSQL 17 Heap+HOT+TidStore, MySQL 8.4 InnoDB Undo-Log, RocksDB LSM-Tree, and SQLite WAL across snapshot concurrency, write amplification, and crash recovery.

<p align="center">
  <img src="./assets/examples/postgres-whiteprint-grid.png" alt="PostgreSQL 17 MVCC & ARIES WAL 2x2 contact sheet in engineering-whiteprint theme" width="100%"/>
</p>
<p align="center">
  <img src="./assets/examples/postgres-archmap-s04.png" alt="Interactive clickable SVG Architecture Map of PostgreSQL 17 storage subsystems" width="100%"/>
</p>

---

### 2. HTTP/3 & QUIC Transport Protocol Deep-Dive (`tokyo-night` theme)
Source: [`examples/http3-quic-transport/`](./examples/http3-quic-transport) — Dissects IETF RFC 9000 / RFC 9114 / RFC 9204 stream loss isolation, 1-RTT/0-RTT TLS 1.3 handshakes, Connection ID cellular roaming, QPACK headers, and Linux `UDP_SEGMENT` (GSO) + eBPF CPU scaling.

<p align="center">
  <img src="./assets/examples/http3-quic-tokyonight-grid.png" alt="HTTP/3 & QUIC Transport 2x2 contact sheet in tokyo-night theme" width="100%"/>
</p>
<p align="center">
  <img src="./assets/examples/http3-quic-matrix-s03.png" alt="Multi-Lens Transport Comparison Matrix with live SVG bar profile inspector" width="100%"/>
</p>

---

### 3. WebAssembly Component Model & WASI 0.2 Sandboxing (`blueprint` theme)
Source: [`examples/webassembly-sandbox-runtime/`](./examples/webassembly-sandbox-runtime) — Evaluates Wasmtime Cranelift AOT, 6 GiB virtual `PROT_NONE` guard arenas, 18.4-microsecond pooling CoW resets, shared-nothing WIT Canonical ABI, and WASI capability handles against Firecracker MicroVMs and V8 Isolates.

<p align="center">
  <img src="./assets/examples/wasm-wasi-blueprint-grid.png" alt="WebAssembly & WASI 0.2 Sandboxing 2x2 contact sheet in blueprint theme" width="100%"/>
</p>
<p align="center">
  <img src="./assets/examples/wasm-wasi-pareto-s07.png" alt="Declarative KPIs and 3-View Log-Log Pareto Frontier Explorer in blueprint theme" width="100%"/>
</p>

---

### 4. Two-Way Remote-Synced 4-Card Presenter View (Press `S`)
Pressing `S` on any deck opens a magnetic 4-card Presenter Window (`CURRENT`, `NEXT`, `SPEAKER SCRIPT`, `TIMER`). Clicking any green **`.act-cue`** button inside your speaker script remotely drives the interactive widget on **both** the audience projector screen (`BroadcastChannel`) and your live presenter preview (`postMessage`).

<p align="center">
  <img src="./assets/examples/presenter-mode-2way.png" alt="deckwright 4-card Presenter View with clickable green remote widget action chips and Q&A defense memos" width="100%"/>
</p>

---

## ✨ Why `deckwright`?

| Failure Mode in Ad-Hoc AI Slide Generators | How `deckwright` Solves It Deterministically |
|---|---|
| **Clipped SVG Labels & Overflowing Cards** — Generated diagrams spill outside boxes or trigger scrollbars on 1440p laptops. | **Fixed `1920x1080` Canvas + Gate 3 SVG-BBox QA** — Uniform viewport scaling paired with headless Chrome `getBoundingClientRect()` checks across every `<text>` and `<rect>`. |
| **Hardcoded Hex Diagrams Break Dark Mode** — Static SVGs turn illegible when switching between light and dark themes. | **Dual-Target `.dg` SVG Compiler** — Diagrams use semantic CSS tokens (`.bx`, `.bx-acc`, `.ln-acc`) compiled into both live theme-reactive inline SVGs and standalone `.svg` files. |
| **Static Bullet Walls Fail Deep Q&A** — Reviewers ask `"what happens if module X is disabled?"` or `"how does baseline Y compare on ops?"` | **6 Synchronized Interactive Widgets** — Multi-lens matrix + inspector, clickable SVG architecture maps, counterfactual switches, steppers, 3-view Log-Log Pareto, and visual FAQs. |
| **Benchmark Updates Require Rewriting HTML** — Re-running experiments breaks hand-edited slide markup. | **Hot-Swappable `data/experiment-results.js`** — Update one declarative JS payload to refresh all KPIs, frontiers, ranking tables, and status badges. |
| **Robotic AI Speaker Notes & Unsynced Demos** — Notes read like generic essays and force presenters to alt-tab to click tabs. | **2-Way `.act-cue` Remote Sync + Spoken Anti-Slop Gate** — Gate 2 requires 100% widget cue coverage, natural long/short spoken sentence rhythm, Q&A defense memos, and zero AI cliches. |

---

## 🏗 Architecture

<div align="center">
  <img src="./assets/architecture.svg" alt="deckwright compilation, dual-window runtime, and 3-gate verification architecture" width="100%"/>
</div>

1. **Modular Authoring Workspace (`src/`, `data/`, `deck.config.json`)**:
   - Slides are split into chapter fragments (`src/slides/ch0.html` .. `chN.html`) so multiple parallel agent workers can author 30–50+ slide decks concurrently without merge conflicts.
   - Vector diagrams live once under `src/diagrams/*.svg` using semantic `.dg` classes (`0` hardcoded hex literals).
2. **Dual-Target Compiler (`deckwright build`)**:
   - Resolves `<!--#svg name-->` directives into inline `<svg class="dg">` elements inside `index.html` AND emits standalone valid `assets/diagrams/<name>.svg` files with embedded CSS variables and arrow markers.
   - Extracts every slide's `.script-step` beats, `.act-cue` triggers, `.stage-cue` gaze pointers, and `.qa` defense memos into `SPEAKER_SCRIPT.md`.
3. **Offline Dual-Window Runtime (`assets/*.js`, `assets/themes/*.css`)**:
   - Zero CDN links, zero Google Fonts `@import`, zero external runtime requests.
   - Five contrast-audited (`--text-3 >= 4.5:1` WCAG AA) themes cycled with `T`: `engineering-whiteprint`, `tokyo-night`, `swiss-grid`, `blueprint`, and `corporate-clean`.

---

## 🎛 Six Interactive Widgets & 2-Way Presenter View

| Widget | Selector / Data Source | Presenter Remote `data-act` Cues |
|---|---|---|
| **1. Multi-Lens Comparison Matrix** | `[data-widget="matrix"]` + `data/matrix-data.js` | `lens:t1..t3`, `view:core\|full`, `tool:<id>` |
| **2. Clickable SVG Architecture Map** | `.am-wrap[data-widget="select"]` + `g.am-node[data-key]` | `select:<node_key>` |
| **3. Counterfactual Switchboard** | `[data-widget="cf"]` + `button.sw[data-cf]` | `cf:<switch_id>`, `cf:all` |
| **4. Sequence Lifecycle Stepper** | `.stp[data-widget="stepper"]` + SVG `<g data-steps="1 2">` | `step:1` .. `step:N` |
| **5. Declarative Charts & 3-View Pareto** | `[data-results="<slot>"]` + `data/experiment-results.js` | `pview:<view_key>` |
| **6. End-of-Chapter Visual FAQ** | `.faq-grid[data-widget="select"]` + `button.faq-q` | `select:q1` .. `select:q4` |

### Keyboard Shortcuts in Any Compiled Deck

| Key | Action |
|---|---|
| `←` / `→` (`Space`, `PageDown`, `Enter`) | Navigate slides (`#/N` URL hash deep-linking supported) |
| `S` | Open **4-Card Presenter View** (`CURRENT`, `NEXT`, `SPEAKER SCRIPT` with green remote `.act-cue` chips, `TIMER`) |
| `N` | Toggle bottom high-contrast (`>= 4.5:1`) speaker notes & remote-cue drawer |
| `O` | Toggle full-deck `16:9` scaled thumbnail overview grid (`Esc` to close) |
| `T` | Cycle live across all 5 WCAG-AA themes (recolors inline `.dg` SVGs and Pareto charts instantaneously) |
| `F` | Toggle fullscreen presentation mode |

---

## 🛡 Deterministic 3-Gate QA

`deckwright check-all --deck <dir>` blocks delivery unless all three deterministic gates pass:

1. **Gate 1 — Offline Bundle, Structural Honesty & Visual Brevity (`deckwright verify`)**:
   - `0` external URLs, `0` CDN scripts/stylesheets, `0` CSS `@import`, `0` parent `../` path escapes.
   - `100%` slide `<aside class="notes">` presence with `.script`, `<strong>` anchor terms, and `.qa` Q&A defense memos.
   - `0` leaked presenter-meta words on audience surfaces, `0` `.s-lede`/`.quote` prose walls, `>= 1` visual media per slide, and active visible body text `<= 620` characters (`<= 860` on declared `dense_slides`).
2. **Gate 2 — Remote Action-Cue Sync & Spoken Anti-Slop (`deckwright audit-script`)**:
   - Verifies `100%` of interactive widget actions (`required_acts` or auto-discovered states) have matching `.act-cue` buttons in the speaker script (`>= 2` `.stage-cue` gaze pointers on static slides).
   - Enforces natural spoken rhythm (both `>= 110`-char walkthrough sentences and `<= 60`-char punchy anchor sentences in `"en"`; full 6-signal spoken cadence in `"ko"`), caps `"not just X, but Y"` antithesis, and blocks AI filler cliches.
3. **Gate 3 — Headless Chromium Multi-Viewport & SVG-BBox QA (`deckwright qa`)**:
   - Launches an ephemeral localhost HTTP server, opens headless Chrome at both **`1440x900`** and **`1920x1080`**, walks every slide, clicks **every matrix lens, SVG node, counterfactual switch, stepper button, FAQ tab, and Pareto view**, cycles all **5 themes**, verifies `N` drawer contrast (`>= 4.5:1`), `O` overview thumbnails, and **live `S` Presenter popup remote `.act-cue` synchronization**—asserting `0` console/page/network errors and `0 px` DOM or SVG text-outside-box overflow.

---

## 🚀 Quick Start & Agent Skill Install

### Prerequisites
- **Python `3.10+`** (stdlib only — zero pip dependencies required)
- **Node.js `20+`** + **`playwright-core` / `playwright`** with Chromium (used by Gate 3 `qa` and `contact-sheet`)

### Install as an AI Coding Agent Skill

```bash
# Install via skills CLI (Claude Code, Codex, Gemini CLI, Cursor, etc.)
npx skills add jimmylegendary/deckwright

# Or clone directly
git clone https://github.com/jimmylegendary/deckwright.git
cd deckwright
```

### Scaffold, Compile & Verify a New Deck in 30 Seconds

```bash
# 1. Scaffold a self-contained 8-slide interactive starter deck
./skills/deckwright/scripts/deckwright init /tmp/my-arch-talk \
  --title "Zero-Copy Storage Engine Deep-Dive" \
  --subtitle "Separating Control-Plane Metadata from NVMe DMA Ring Buffers" \
  --kicker "SYSTEMS ARCHITECTURE SEMINAR" \
  --theme engineering-whiteprint

# 2. Run build + SPEAKER_SCRIPT.md export + Gates 1, 2, and 3 (headless Chrome QA)
./skills/deckwright/scripts/deckwright check-all --deck /tmp/my-arch-talk --screenshots

# 3. Render 2x2 visual contact sheets in light and dark themes
./skills/deckwright/scripts/deckwright contact-sheet --deck /tmp/my-arch-talk
./skills/deckwright/scripts/deckwright contact-sheet --deck /tmp/my-arch-talk --theme tokyo-night

# 4. Serve locally and open http://127.0.0.1:8731 (press S for Presenter View, T for themes)
python3 -B -m http.server 8731 --bind 127.0.0.1 --directory /tmp/my-arch-talk
```

---

## 🛠 CLI Reference

Entry point: [`skills/deckwright/scripts/deckwright`](./skills/deckwright/scripts/deckwright)

| Subcommand | Key Flags | Description |
|---|---|---|
| `init <dir>` | `--title` `--subtitle` `--kicker` `--theme` `--force` | Scaffold an offline 8-slide interactive starter deck with vendored `assets/` and `tools/`. |
| `build` | `--deck` `--chapters` `--base-slide` `--out` | Compile `src/slides/ch*.html` + `src/diagrams/*.svg` into `index.html`, `assets/diagrams/*.svg`, and `SPEAKER_SCRIPT.md`. |
| `export-script` | `--deck` `--html` `--out` | Export spoken `.script-step` beats, `.act-cue` chips, and `.qa` defense memos to `SPEAKER_SCRIPT.md`. |
| `verify` | `--deck` `--slides` `--skip-global` `--json-out` | Run **Gate 1** (offline bundle, notes + `.qa` completeness, forbidden patterns, visual character caps). |
| `audit-script` | `--deck` `--lang {en,ko}` `--slides` `--json-out` | Run **Gate 2** (`100%` `.act-cue` widget coverage + spoken Anti-Slop rhythm & cliche audit). |
| `qa` | `--deck` `--out` `--expect` `--screenshots` | Run **Gate 3** (`1440x900` & `1920x1080` headless Chrome DOM/SVG-bbox, all widgets, 5 themes, 2-way `S` Presenter sync). |
| `contact-sheet` | `--deck` `--out` `--theme` `--slides 1,3,4,7` | Render `2x2` (4 slides per `1920x1080` PNG) visual contact sheets via `?preview=N`. |
| `check-all` | `--deck` `--out` `--skip-browser` `--screenshots` | Execute `build` + `export-script` + Gate 1 + Gate 2 + Gate 3 end-to-end. |

---

## 📁 Repository Layout

```text
deckwright/
├── assets/
│   ├── hero-banner.svg                     # Repository hero banner
│   ├── logo.svg                            # deckwright emblem icon
│   ├── architecture.svg                    # 4-stage compiler & 3-gate QA schematic
│   └── examples/                           # Rendered 1920x1080 & 2x2 showcase screenshots
├── skills/
│   └── deckwright/                         # Distributable AI agent skill package
│       ├── SKILL.md                        # Core operational workflow & instructions
│       ├── scripts/deckwright              # Unified CLI entry point
│       ├── deckwright_lib/                 # Builder, exporter, Gate 1/2/3 verifiers, & scaffold
│       ├── assets_bundle/                  # Offline CSS, 5 WCAG-AA themes, widgets, Pareto, runtime
│       └── references/                     # Progressive layout, .dg SVG, widget, & QA guides
├── examples/
│   ├── postgres-mvcc-storage/              # Example 1: PostgreSQL 17 MVCC & ARIES WAL (whiteprint)
│   ├── http3-quic-transport/               # Example 2: HTTP/3 & QUIC RFC 9000 (tokyo-night)
│   └── webassembly-sandbox-runtime/        # Example 3: WebAssembly & WASI 0.2 (blueprint)
├── tests/
│   ├── test_public_hygiene.py              # Zero-leak & English-only distribution gate
│   └── test_deckwright_e2e.py              # CLI, scaffold, & 3-example browser QA test suite
├── README.md                               # English documentation (default)
├── README.ko.md                            # Korean localized documentation
├── LICENSE                                 # MIT License
└── NOTICE                                  # Third-party MIT attribution notices
```

---

## 📄 License

Released under the [MIT License](./LICENSE). See [NOTICE](./NOTICE) for third-party MIT runtime attributions.
