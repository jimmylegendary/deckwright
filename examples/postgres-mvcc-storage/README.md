# PostgreSQL MVCC, Heap Tuples & ARIES WAL Recovery -- Interactive Technical Presentation Deck

Self-contained offline `1920x1080` fixed-canvas technical presentation compiled with **deckwright** (`0` CDN requests, `0` external fonts, `0` parent `../` paths).

## 1. Serve Locally

```bash
python3 -B -m http.server 8731 --bind 127.0.0.1
```

## 2. Keyboard Shortcuts

| Key | Action |
|---|---|
| `ArrowLeft` / `ArrowRight` (`Space`, `PageDown`, `Enter`) | Previous / Next slide (`#/N` hash deep-linking supported) |
| `S` | **4-Card Presenter View** -- live `CURRENT` & `NEXT` previews, spoken script + Q&A defense memos, and timer. Green `.act-cue` chips remotely drive audience widgets in real time |
| `N` | Toggle high-contrast bottom notes drawer (`>= 4.5:1` WCAG AA) |
| `O` | Toggle full-deck thumbnail overview grid (`Esc` to close) |
| `T` | Cycle 5 contrast-audited themes (`engineering-whiteprint`, `tokyo-night`, `swiss-grid`, `blueprint`, `corporate-clean`) |
| `F` | Toggle fullscreen |

## 3. Rebuild & Run Verification Gates

```bash
python3 -B tools/build_deck.py
python3 -B tools/export_script_md.py
python3 -B tools/verify_deck.py
python3 -B tools/audit_script_unslop.py
```
