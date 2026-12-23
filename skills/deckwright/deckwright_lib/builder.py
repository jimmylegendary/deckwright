#!/usr/bin/env -S python3 -B
"""Assemble index.html and standalone assets/diagrams/*.svg from src/slides/ch*.html + src/diagrams/*.svg."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

MARKERS = """<defs>
<marker id="dg-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path class="ah" d="M0,1 L10,5 L0,9 z"/></marker>
<marker id="dg-ah-acc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path class="ah-acc" d="M0,1 L10,5 L0,9 z"/></marker>
<marker id="dg-ah-dash" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path class="ah-dash" d="M0,1 L10,5 L0,9 z"/></marker>
<marker id="dg-ah-hot" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path class="ah-hot" d="M0,1 L10,5 L0,9 z"/></marker>
</defs>"""

LIGHT_FALLBACK = (
    ":root,svg{--bg:#ffffff;--surface:#ffffff;--surface-2:#f4f7fb;--border:rgba(10,30,70,.22);"
    "--border-strong:#0a1e46;--text-1:#0a1e46;--text-2:#3a4a6a;--text-3:#5c6b85;--accent:#0a1e46;"
    "--accent-2:#1e5ac4;--accent-3:#c42a10;--accent-ink:#ffffff;--hl-strong:rgba(30,90,196,.16);"
    "--viz-1:#257de0;--viz-2:#f47230;--viz-3:#00b894;--viz-good:#0aac23;--viz-warn:#fbb315;--viz-bad:#dc3c3d;"
    "--viz-grid:#e7e7e7;--viz-axis:#c2c2c2;"
    "--font-sans:Inter,-apple-system,BlinkMacSystemFont,\"Segoe UI\",system-ui,sans-serif;"
    "--font-mono:\"JetBrains Mono\",ui-monospace,monospace}"
    "svg{background:var(--bg)}"
)


def load_deck_config(root: Path) -> dict:
    cfg_path = root / "deck.config.json"
    if cfg_path.exists():
        return json.loads(cfg_path.read_text(encoding="utf-8"))
    return {}


def diagram_css(root: Path) -> str:
    css = (root / "assets" / "deck.css").read_text(encoding="utf-8")
    a = css.index("/* ---------- diagrams")
    b = css.index("/* ---------- data-viz")
    block = css[a:b]
    block = re.sub(r"\.fig[^{]*\{[^}]*\}", "", block)
    return LIGHT_FALLBACK + block.replace("\n", " ")


def load_diagram(root: Path, name: str, write_standalone: bool = True, cache: dict | None = None) -> str:
    if cache is not None and name in cache:
        return cache[name]
    p = root / "src" / "diagrams" / f"{name}.svg"
    if not p.exists():
        raise FileNotFoundError(f"missing diagram: {p}")
    body = p.read_text(encoding="utf-8").strip()
    m = re.match(r"<svg\b([^>]*)>(.*)</svg>\s*$", body, re.S)
    if not m:
        raise ValueError(f"diagram must be a single <svg> element: {name}")
    attrs, inner = m.group(1), m.group(2)
    if "class=" not in attrs:
        raise ValueError(f'diagram root needs class="dg ...": {name}')
    if write_standalone:
        diag_dir = root / "assets" / "diagrams"
        diag_dir.mkdir(parents=True, exist_ok=True)
        clean_attrs = attrs.replace(' xmlns="http://www.w3.org/2000/svg"', "")
        standalone = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg"{clean_attrs}>\n'
            f"<style>{diagram_css(root)}</style>\n{MARKERS}\n{inner.strip()}\n</svg>\n"
        )
        (diag_dir / f"{name}.svg").write_text(standalone, encoding="utf-8")
    inline = f"<svg{attrs}>{inner}</svg>"
    if cache is not None:
        cache[name] = inline
    return inline


def build_deck(
    deck_dir: Path,
    out_path: Path | None = None,
    chapters: list[str] | None = None,
    base_slide: int = 1,
    total_override: int | None = None,
) -> dict:
    root = deck_dir.resolve()
    src = root / "src"
    cfg = load_deck_config(root)
    expected = cfg.get("expected_slides")
    default_out = root / "index.html"
    target_out = out_path.resolve() if out_path else default_out
    write_standalone = target_out == default_out
    target_out.parent.mkdir(parents=True, exist_ok=True)

    if chapters:
        parts = [src / "slides" / (c if c.endswith(".html") else f"{c}.html") for c in chapters]
        for p in parts:
            if not p.exists():
                raise FileNotFoundError(f"missing chapter file: {p}")
    else:
        parts = sorted((src / "slides").glob("ch*.html"))
    if not parts:
        raise FileNotFoundError(f"no slide sources in {src / 'slides'}")

    cache: dict[str, str] = {}
    html = "\n".join(p.read_text(encoding="utf-8") for p in parts)
    html = re.sub(
        r"<!--#svg ([a-z0-9_\-]+)-->",
        lambda m: load_diagram(root, m.group(1), write_standalone=write_standalone, cache=cache),
        html,
    )
    sections = re.findall(r'<section class="slide\b', html)
    n = len(sections)
    if not chapters and expected and n != expected:
        print(f"WARNING: {n} slides assembled (deck.config.json expected_slides={expected})", file=sys.stderr)

    total_display = total_override or (expected if (chapters and expected) else n)
    chunks = re.split(r'(?=<section class="slide\b)', html)
    out_chunks = []
    k = 0
    for ch in chunks:
        if ch.startswith('<section class="slide'):
            g_idx = base_slide + k
            k += 1
            ch = ch.replace("{{PG}}", f"{g_idx:02d} / {total_display}")
            if '<aside class="notes">' not in ch:
                raise ValueError(f'slide {g_idx} has no <aside class="notes">')
        out_chunks.append(ch)

    head = (src / "head.html").read_text(encoding="utf-8")
    tail = (src / "tail.html").read_text(encoding="utf-8")
    page = head.replace("<!--MARKERS-->", MARKERS) + "".join(out_chunks) + tail
    target_out.write_text(page, encoding="utf-8")
    return {
        "out_path": str(target_out),
        "slides": n,
        "diagrams_inlined": len(cache),
        "standalone_diagrams_written": len(cache) if write_standalone else 0,
        "bytes": target_out.stat().st_size,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build deckwright index.html + standalone SVG diagrams.")
    ap.add_argument("--deck", default=".", help="Deck root directory (default: current directory)")
    ap.add_argument("--out", help="Output HTML path (default: <deck>/index.html)")
    ap.add_argument("--chapters", help="Comma-separated chapter names for partial build (e.g. ch0,ch1)")
    ap.add_argument("--base-slide", type=int, default=1, help="1-based starting slide index for partial builds")
    ap.add_argument("--total", type=int, help="Override total slide denominator in {{PG}}")
    ap.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = ap.parse_args(argv)

    ch_list = [x.strip() for x in args.chapters.split(",") if x.strip()] if args.chapters else None
    res = build_deck(
        deck_dir=Path(args.deck),
        out_path=Path(args.out) if args.out else None,
        chapters=ch_list,
        base_slide=args.base_slide,
        total_override=args.total,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"built {res['out_path']} | slides: {res['slides']} | diagrams: {res['diagrams_inlined']} | bytes: {res['bytes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
