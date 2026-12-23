#!/usr/bin/env -S python3 -B
"""Export all slides' production speaker scripts, interactive action cues, and Q&A defense memos to SPEAKER_SCRIPT.md."""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True


def extract_blocks_by_class(html_fragment: str, target_cls: str) -> list[str]:
    class _Ex(HTMLParser):
        VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

        def __init__(self) -> None:
            super().__init__(convert_charrefs=False)
            self.d = 0
            self.cur: list[str] = []
            self.blocks: list[str] = []

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            t = tag.lower()
            ad = dict(attrs)
            cls = set((ad.get("class") or "").split())
            v = t in self.VOID
            if self.d > 0:
                if not v:
                    self.d += 1
                self.cur.append(self.get_starttag_text())
            elif target_cls in cls:
                self.cur = []
                if v:
                    self.blocks.append("")
                else:
                    self.d = 1

        def handle_endtag(self, tag: str) -> None:
            t = tag.lower()
            if t in self.VOID or self.d == 0:
                return
            self.d -= 1
            if self.d == 0:
                self.blocks.append("".join(self.cur))
            else:
                self.cur.append(f"</{t}>")

        def handle_data(self, d: str) -> None:
            if self.d > 0:
                self.cur.append(d)

        def handle_entityref(self, n: str) -> None:
            if self.d > 0:
                self.cur.append(f"&{n};")

        def handle_charref(self, n: str) -> None:
            if self.d > 0:
                self.cur.append(f"&#{n};")

    ex = _Ex()
    ex.feed(html_fragment)
    return ex.blocks


def clean_inline(s: str) -> str:
    s = re.sub(r"<strong\b[^>]*>(.*?)</strong>", r"**\1**", s, flags=re.S)
    s = re.sub(r"<em\b[^>]*>(.*?)</em>", r"*\1*", s, flags=re.S)
    s = re.sub(r"<code\b[^>]*>(.*?)</code>", r"`\1`", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(re.sub(r"\s+", " ", s)).strip()


def export_script_md(deck_dir: Path, html_path: Path | None = None, out_path: Path | None = None) -> dict:
    root = deck_dir.resolve()
    cfg_path = root / "deck.config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    idx_file = html_path.resolve() if html_path else (root / "index.html")
    out_file = out_path.resolve() if out_path else (root / "SPEAKER_SCRIPT.md")

    page = idx_file.read_text(encoding="utf-8")
    slides = [c for c in re.split(r'(?=<section class="slide\b)', page) if c.startswith('<section class="slide')]
    deck_title = cfg.get("title") or "Technical Presentation"

    lines = [
        f"# {deck_title} -- Production Speaker Script & Interactive Demo Cues ({len(slides)} Slides)",
        "",
        "- **Launch Presenter View**: Press `S` on the deck to open the 4-card Presenter Window (or press `N` to toggle the bottom notes drawer).",
        "- **Two-Way Remote Widget Control**: Clicking any green action chip (`Click: ...`) in Presenter View simultaneously switches the active widget state (tabs, matrix rows, counterfactual toggles, sequence steps, Pareto views, and chapter FAQs) on both the audience projector window and the presenter preview.",
        "",
        "---",
        "",
    ]
    for idx, s in enumerate(slides, 1):
        tm = re.search(r'data-title="([^"]+)"', s)
        title = html.unescape(tm.group(1)) if tm else f"Slide {idx:02d}"
        hm = re.search(r"<h[12][^>]*>(.*?)</h[12]>", s, re.S)
        headline = clean_inline(hm.group(1)) if hm else title
        nm = re.search(r'<aside class="notes">(.*?)</aside>', s, re.S)
        notes = nm.group(1) if nm else ""

        lines.append(f"## Slide {idx:02d} - {title}")
        lines.append(f"> **Slide Headline**: {headline}")
        lines.append("")

        steps = extract_blocks_by_class(notes, "script-step")
        if steps:
            for si, st in enumerate(steps, 1):
                cues = []
                for act, lbl in re.findall(r'<button\b[^>]*data-act="([^"]+)"[^>]*>(.*?)</button>', st, re.S):
                    cues.append(f"`[{clean_inline(lbl)}]` (`{act}`)")
                for sc in re.findall(r'<span\b[^>]*class="[^"]*stage-cue[^"]*"[^>]*>(.*?)</span>', st, re.S):
                    cues.append(f"`[{clean_inline(sc)}]`")
                st_body = re.sub(r'<button\b[^>]*class="[^"]*act-cue[^"]*"[^>]*>.*?</button>', "", st, flags=re.S)
                st_body = re.sub(r'<span\b[^>]*class="[^"]*stage-cue[^"]*"[^>]*>.*?</span>', "", st_body, flags=re.S)
                paras = [clean_inline(p) for p in re.findall(r"<p\b[^>]*>(.*?)</p>", st_body, re.S)]
                paras = [p for p in paras if p]
                lines.append(f"- **Step {si}** - " + " ".join(cues) if cues else f"- **Step {si}**")
                for p in paras:
                    lines.append(f"  {p}")
                lines.append("")
        else:
            for p in re.findall(r"<p\b[^>]*>(.*?)</p>", notes, re.S):
                lines.append(clean_inline(p))
                lines.append("")

        qas = extract_blocks_by_class(notes, "qa")
        if qas:
            for q in qas:
                items = [clean_inline(x) for x in re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", q, re.S)]
                items = [x for x in items if x]
                q_txt = " / ".join(items) if len(items) > 1 else clean_inline(q)
                if q_txt:
                    lines.append(f"- **Q&A Defense**: {q_txt}")
            lines.append("")
        lines.append("---")
        lines.append("")

    out_file.write_text("\n".join(lines), encoding="utf-8")
    return {"out_path": str(out_file), "slides": len(slides), "bytes": out_file.stat().st_size}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Export speaker scripts and Q&A defense memos to SPEAKER_SCRIPT.md.")
    ap.add_argument("--deck", default=".", help="Deck root directory")
    ap.add_argument("--html", help="Input HTML path (default: <deck>/index.html)")
    ap.add_argument("--out", help="Output Markdown path (default: <deck>/SPEAKER_SCRIPT.md)")
    ap.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = ap.parse_args(argv)

    res = export_script_md(
        deck_dir=Path(args.deck),
        html_path=Path(args.html) if args.html else None,
        out_path=Path(args.out) if args.out else None,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"exported {res['out_path']} | slides: {res['slides']} | bytes: {res['bytes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
