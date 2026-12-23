#!/usr/bin/env -S python3 -B
"""Gate 1 -- Structural, Offline-Bundle, Speaker-Notes/Defense-Memo, and Visual-Brevity Verifier."""
from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True

PRESENTER_WORDS = re.compile(
    r"speaker\s*note|presenter\s*note|presenter\s*mode|presenter\s*view|slide\s*script|"
    r"\ubc1c\ud45c\uc790|\ub300\ubcf8|\ubc1c\ud45c\s*\uba54\ubaa8|\uccad\uc911\uc5d0\uac8c\s*\ub9d0",
    re.I,
)
COVER_ALLOWED_PRESENTER_LABELS = ("Presenter Mode", "Presenter View", "\ubc1c\ud45c\uc790\ubaa8\ub4dc")

DEFAULT_RUNTIME_FILES = (
    "assets/base.css",
    "assets/runtime.js",
    "assets/animations.css",
    "assets/fonts.css",
    "assets/deck.css",
    "assets/widgets.js",
    "assets/results-renderer.js",
    "assets/themes/engineering-whiteprint.css",
    "assets/themes/swiss-grid.css",
    "assets/themes/corporate-clean.css",
    "assets/themes/tokyo-night.css",
    "assets/themes/blueprint.css",
)


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s)


def extract_class_inner(html_fragment: str, target_cls: str) -> str | None:
    class _Ex(HTMLParser):
        VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

        def __init__(self) -> None:
            super().__init__(convert_charrefs=False)
            self.d = 0
            self.out: list[str] = []
            self.found = False

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            t = tag.lower()
            ad = dict(attrs)
            cls = set((ad.get("class") or "").split())
            v = t in self.VOID
            if self.d > 0:
                if not v:
                    self.d += 1
                self.out.append(self.get_starttag_text())
            elif target_cls in cls:
                self.found = True
                if not v:
                    self.d = 1

        def handle_endtag(self, tag: str) -> None:
            t = tag.lower()
            if t in self.VOID or self.d == 0:
                return
            self.d -= 1
            if self.d > 0:
                self.out.append(f"</{t}>")

        def handle_data(self, d: str) -> None:
            if self.d > 0:
                self.out.append(d)

        def handle_entityref(self, n: str) -> None:
            if self.d > 0:
                self.out.append(f"&{n};")

        def handle_charref(self, n: str) -> None:
            if self.d > 0:
                self.out.append(f"&#{n};")

    ex = _Ex()
    ex.feed(html_fragment)
    return "".join(ex.out) if ex.found else None


class _BodyMeter(HTMLParser):
    SKIP_TAGS = {"svg", "pre", "aside", "header", "footer", "script", "style"}
    VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.panel_stack: list[tuple[int, str, str, list[str]]] = []
        self.depth = 0
        self.base_chunks: list[str] = []
        self.panels_by_group: dict[str, dict[str, int]] = {"panel": {}, "variant": {}, "step": {}}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        ad = dict(attrs)
        is_void = t in self.VOID_TAGS
        if not is_void:
            self.depth += 1
        cls = set((ad.get("class") or "").split())
        if self.skip_depth > 0:
            if not is_void:
                self.skip_depth += 1
            return
        if t in self.SKIP_TAGS or {"notes", "s-head", "s-foot", "metric-fn", "domain-fn"} & cls:
            if not is_void:
                self.skip_depth = 1
            return
        if not is_void and not self.panel_stack:
            for g, attr in (("panel", "data-panel"), ("variant", "data-variant"), ("step", "data-step")):
                if attr in ad and ad[attr] is not None and not (t == "button" or {"tab", "stp-dot", "faq-q"} & cls):
                    self.panel_stack.append((self.depth, g, str(ad[attr]), []))
                    break

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in self.VOID_TAGS:
            return
        if self.skip_depth > 0:
            self.skip_depth -= 1
        elif self.panel_stack and self.panel_stack[-1][0] == self.depth:
            _, g, key, chunks = self.panel_stack.pop()
            txt = re.sub(r"\s+", " ", " ".join(chunks)).strip()
            self.panels_by_group[g][key] = self.panels_by_group[g].get(key, 0) + len(txt)
        self.depth = max(0, self.depth - 1)

    def handle_data(self, data: str) -> None:
        if self.skip_depth > 0:
            return
        if self.panel_stack:
            self.panel_stack[-1][3].append(data)
        else:
            self.base_chunks.append(data)


def active_body_chars(slide_html: str) -> tuple[int, int]:
    m = _BodyMeter()
    m.feed(slide_html)
    base = len(re.sub(r"\s+", " ", " ".join(m.base_chunks)).strip())
    add = sum((max(d.values()) if d else 0) for d in m.panels_by_group.values())
    max_panel = max([v for d in m.panels_by_group.values() for v in d.values()], default=0)
    return base + add, max_panel


def collect_targets(root: Path) -> list[Path]:
    out = [root / "index.html"]
    for md in ("README.md", "SPEAKER_SCRIPT.md"):
        if (root / md).exists():
            out.append(root / md)
    for pat in ("assets/*.js", "data/*.js", "assets/diagrams/*.svg", "assets/*.css", "assets/themes/*.css"):
        out += sorted(root.glob(pat))
    return out


def verify_deck(
    deck_dir: Path,
    html_path: Path | None = None,
    base_slide: int = 1,
    expect_count: int | None = None,
    slide_range_arg: tuple[int, int] | None = None,
    skip_global: bool = False,
    extra_files: list[Path] | None = None,
) -> dict:
    root = deck_dir.resolve()
    cfg_path = root / "deck.config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}

    target_html = html_path.resolve() if html_path else (root / "index.html")
    page = target_html.read_text(encoding="utf-8")
    chunks = re.split(r'(?=<section class="slide\b)', page)
    slides = [c for c in chunks if c.startswith('<section class="slide')]

    expected = expect_count or cfg.get("expected_slides") or len(slides)
    slide_range = slide_range_arg or (base_slide, base_slide + expected - 1)
    partial = skip_global or (slide_range_arg is not None)

    dense_slides = set(cfg.get("dense_slides", [1]))
    body_limit = int(cfg.get("body_char_limit", 620))
    dense_limit = int(cfg.get("dense_body_char_limit", 860))
    min_diags = int(cfg.get("min_diagrams", max(1, expected // 2)))
    forbidden_rules = cfg.get("forbidden_patterns", [])
    footnote_rules: dict[str, list[int]] = cfg.get("footnote_slides", {})

    report: dict = {"forbidden": [], "notes": {}, "bundle": [], "audience": [], "visual_brevity": [], "pass": False}
    if skip_global:
        files = [target_html] + [p if p.is_absolute() else (root / p) for p in (extra_files or [])]
    else:
        files = [target_html] + [f for f in collect_targets(root) if f.name != "index.html"]

    # 1. Configurable forbidden expressions
    for f in files:
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8")
        rel_name = str(f.relative_to(root)) if str(f).startswith(str(root)) else str(f)
        for rule in forbidden_rules:
            fid = rule.get("id", "rule")
            rx = rule["pattern"]
            why = rule.get("reason", fid)
            allow_files = set(rule.get("allow_files", []))
            if f.name in allow_files or rel_name in allow_files:
                continue
            for m in re.finditer(rx, text, re.I):
                report["forbidden"].append({
                    "file": rel_name,
                    "line": line_of(text, m.start()),
                    "id": fid,
                    "rule": why,
                    "hit": text[max(0, m.start() - 25):m.end() + 25].replace("\n", " "),
                })

    # 2. Notes & Defense Memos (.qa)
    bad_notes = []
    for k, s in enumerate(slides):
        g_idx = base_slide + k
        if not (slide_range[0] <= g_idx <= slide_range[1]):
            continue
        m = re.search(r'<aside class="notes">(.*?)</aside>', s, re.S)
        if not m:
            bad_notes.append({"slide": g_idx, "why": "missing aside.notes"})
            continue
        notes = m.group(1)
        script = extract_class_inner(notes, "script")
        if script is None:
            bad_notes.append({"slide": g_idx, "why": "missing .script block"})
            continue
        plain = strip_tags(script).strip()
        n_sent = len(re.findall(r"[.?!](?=\s|$)", plain))
        if not (4 <= n_sent <= 45):
            bad_notes.append({"slide": g_idx, "why": f"sentence count {n_sent} (expected 4-45)"})
        if "<strong>" not in script:
            bad_notes.append({"slide": g_idx, "why": "missing <strong> highlight anchor"})
        if 'class="qa"' not in notes:
            bad_notes.append({"slide": g_idx, "why": "missing Q&A defense memo (.qa)"})
    report["notes"] = {
        "slides": len(slides),
        "with_notes": sum(1 for s in slides if '<aside class="notes">' in s),
        "problems": bad_notes,
    }

    # 3. Self-contained offline bundle
    bundle_rx = [
        (r"""(?:src|href)\s*=\s*["']\s*(?:https?:)?//""", "external URL attribute"),
        (r"""url\(\s*["']?\s*(?:https?:)?//""", "external CSS url()"),
        (r"@import", "CSS @import"),
        (r"""(?:fetch|import)\s*\(\s*["'](?:https?:)?//""", "external JS request"),
        (r"fonts\.googleapis|fonts\.gstatic|cdn\.jsdelivr|unpkg\.com|cdnjs", "external CDN host"),
        (r"""(?:src|href)\s*=\s*["']\s*\.\./|url\(\s*["']?\s*\.\./""", "parent traversal ../"),
    ]
    for f in files:
        if not f.exists() or f.suffix == ".md":
            continue
        text = f.read_text(encoding="utf-8")
        rel_name = str(f.relative_to(root)) if str(f).startswith(str(root)) else str(f)
        for rx, why in bundle_rx:
            for m in re.finditer(rx, text, re.I):
                report["bundle"].append({
                    "file": rel_name,
                    "line": line_of(text, m.start()),
                    "rule": why,
                    "hit": text[max(0, m.start() - 20):m.end() + 40].replace("\n", " "),
                })
    if not skip_global:
        req_files = cfg.get("required_runtime_files", list(DEFAULT_RUNTIME_FILES))
        for p in req_files:
            if not (root / p).exists():
                report["bundle"].append({"file": p, "line": 0, "rule": "missing required runtime file", "hit": ""})

    # 4. Audience-only visible text
    visible = re.sub(r'<aside class="notes">.*?</aside>', "", page, flags=re.S)
    visible = re.sub(r"<script\b.*?</script>", "", visible, flags=re.S)
    vis_slides = [c for c in re.split(r'(?=<section class="slide\b)', visible) if c.startswith('<section class="slide')]
    for k, s in enumerate(vis_slides):
        g_idx = base_slide + k
        if not (slide_range[0] <= g_idx <= slide_range[1]):
            continue
        txt = strip_tags(s)
        allowed = txt
        if g_idx == 1:
            for lbl in COVER_ALLOWED_PRESENTER_LABELS:
                allowed = re.sub(re.escape(lbl), "", allowed, flags=re.I)
        for m in PRESENTER_WORDS.finditer(allowed):
            report["audience"].append({"slide": g_idx, "rule": "leaked presenter-meta word on slide surface", "hit": allowed[max(0, m.start() - 20):m.end() + 20]})
        if "{{PG}}" in s:
            report["audience"].append({"slide": g_idx, "rule": "unreplaced {{PG}} page placeholder", "hit": "{{PG}}"})
        for m in re.finditer(r"\b(?:TODO|FIXME|TBD)\b|lorem ipsum", txt, re.I):
            report["audience"].append({"slide": g_idx, "rule": "unfinished placeholder token", "hit": m.group(0)})

    # 5. Visual-first density & brevity gate
    diag_dir = root / "src" / "diagrams"
    n_diag_files = len(list(diag_dir.glob("*.svg"))) if diag_dir.exists() else 0
    if not partial and n_diag_files < min_diags:
        report["visual_brevity"].append({"slide": 0, "rule": f"insufficient SVG diagram count (<{min_diags})", "hit": f"{n_diag_files} svg files"})

    for k, raw_s in enumerate(slides):
        g_idx = base_slide + k
        if not (slide_range[0] <= g_idx <= slide_range[1]):
            continue
        vis_s = re.sub(r'<aside class="notes">.*?</aside>', "", raw_s, flags=re.S)
        if 'class="s-lede"' in vis_s:
            report["visual_brevity"].append({"slide": g_idx, "rule": "verbose subtitle (.s-lede) forbidden", "hit": "s-lede"})
        if 'class="quote"' in vis_s:
            report["visual_brevity"].append({"slide": g_idx, "rule": "prose blockquote (.quote) forbidden -- use visual card/diagram", "hit": "blockquote.quote"})
        has_visual = bool(re.search(r'<svg\b|data-results=|data-widget="matrix"', vis_s))
        if not has_visual:
            report["visual_brevity"].append({"slide": g_idx, "rule": "zero visual media (SVG diagram, chart slot, or matrix)", "hit": "no svg/chart"})
        for fn_cls, fn_slides in footnote_rules.items():
            if g_idx in set(fn_slides) and fn_cls not in vis_s:
                report["visual_brevity"].append({"slide": g_idx, "rule": f"missing required footnote (.{fn_cls})", "hit": f"missing .{fn_cls}"})
        body_chars, _ = active_body_chars(raw_s)
        limit = dense_limit if g_idx in dense_slides else body_limit
        if body_chars > limit:
            report["visual_brevity"].append({"slide": g_idx, "rule": f"visible slide body exceeds character budget ({body_chars} > {limit})", "hit": f"{body_chars} chars"})

    ok = (
        not report["forbidden"]
        and not bad_notes
        and report["notes"]["slides"] == expected
        and report["notes"]["with_notes"] == expected
        and not report["bundle"]
        and not report["audience"]
        and not report["visual_brevity"]
    )
    report["pass"] = ok
    report["diagrams_count"] = n_diag_files
    report["expected_slides"] = expected
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gate 1 -- Verify deckwright structure, offline bundle, notes, and visual brevity.")
    ap.add_argument("--deck", default=".", help="Deck root directory")
    ap.add_argument("--html", help="HTML file to verify (default: <deck>/index.html)")
    ap.add_argument("--base-slide", type=int, default=1, help="1-based starting slide index")
    ap.add_argument("--expect", type=int, help="Expected slide count")
    ap.add_argument("--slides", help="Slide range A-B to verify")
    ap.add_argument("--skip-global", action="store_true", help="Verify only --html and --extra files")
    ap.add_argument("--extra", action="append", default=[], help="Extra files to include when --skip-global is set")
    ap.add_argument("--json", help="Write JSON report to path")
    args = ap.parse_args(argv)

    sr = None
    if args.slides:
        a, b = args.slides.split("-")
        sr = (int(a), int(b))

    report = verify_deck(
        deck_dir=Path(args.deck),
        html_path=Path(args.html) if args.html else None,
        base_slide=args.base_slide,
        expect_count=args.expect,
        slide_range_arg=sr,
        skip_global=args.skip_global,
        extra_files=[Path(x) for x in args.extra],
    )
    exp = report["expected_slides"]
    print(
        f"verify_deck: slides {report['notes']['slides']}/{exp} | "
        f"notes {report['notes']['with_notes']}/{exp} | diagrams {report['diagrams_count']}"
    )
    for key, label in (
        ("forbidden", "forbidden expressions"),
        ("bundle", "bundle problems"),
        ("audience", "audience problems"),
        ("visual_brevity", "visual/brevity problems"),
    ):
        items = report[key]
        print(f"  {label}: {len(items)}")
        for h in items[:30]:
            loc = f"{h['file']}:{h['line']}" if "file" in h else f"slide {h['slide']}"
            print(f"    {loc} -- {h['rule']} ... {h['hit']}")
    bad_notes = report["notes"]["problems"]
    print(f"  notes problems: {len(bad_notes)}")
    for h in bad_notes[:30]:
        print(f"    slide {h['slide']} -- {h['why']}")
    print("RESULT:", "PASS" if report["pass"] else "FAIL")

    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
