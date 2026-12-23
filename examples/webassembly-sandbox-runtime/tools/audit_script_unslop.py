#!/usr/bin/env -S python3 -B
"""Gate 2 -- Deterministic Spoken-Script Anti-Slop & Interactive-Action Cue Auditor."""
from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True


class _ScriptExtractor(HTMLParser):
    VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.in_depth = 0
        self.chunks: list[str] = []
        self.found = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        ad = dict(attrs)
        cls = set((ad.get("class") or "").split())
        is_void = t in self.VOID_TAGS
        if self.in_depth > 0:
            if not is_void:
                self.in_depth += 1
            self.chunks.append(self.get_starttag_text())
        elif "script" in cls:
            self.found = True
            if not is_void:
                self.in_depth = 1

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in self.VOID_TAGS or self.in_depth == 0:
            return
        self.in_depth -= 1
        if self.in_depth > 0:
            self.chunks.append(f"</{t}>")

    def handle_data(self, data: str) -> None:
        if self.in_depth > 0:
            self.chunks.append(data)

    def handle_entityref(self, name: str) -> None:
        if self.in_depth > 0:
            self.chunks.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self.in_depth > 0:
            self.chunks.append(f"&#{name};")


def extract_script_inner(notes_html: str) -> str | None:
    ex = _ScriptExtractor()
    ex.feed(notes_html)
    return "".join(ex.chunks) if ex.found else None


BANNED_CLICHES_EN = [
    ("en-cliche-1", r"\bdelve(?:\s+into)?\b|\btapestry\b|\btestament\s+to\b", "AI filler cliche banned"),
    ("en-cliche-2", r"\bthis\s+slide\s+(?:shows|illustrates|demonstrates|explains)\b", "Meta slide self-reference banned -- speak directly"),
    ("en-cliche-3", r"\bgame[- ]changer\b|\bparadigm\s+shift\b|\brevolutionary\b", "Hype adjective banned"),
    ("en-cliche-4", r"\bin\s+conclusion\b|\bto\s+summarize\b|\blet\s+us\s+now\s+turn\s+to\b", "Stiff written transition banned in spoken script"),
    ("en-cliche-5", r"\bit\s+is\s+(?:important|worth)\s+(?:to\s+note|noting)\s+that\b", "Verbose throat-clearing banned"),
]

# Optional Korean spoken Anti-Slop profile (ASCII Unicode-escaped so source stays 100% pure ASCII)
RX_C8_KO = re.compile(
    r"(?:\uac83\uc774|\uac8c|\ubfd0|\ubfd0\ub9cc)\s*\uc544\ub2c8\ub77c|"
    r"[\uac00-\ud7a3A-Za-z0-9\)\]](?:\uc774|\uac00)\s+\uc544\ub2c8\ub77c\s+[\uac00-\ud7a3A-Za-z0-9]|"
    r"\ub2e8\uc21c\ud788\s+[^.?!]{1,35}\uc544\ub2c8"
)
RX_C11_KO = re.compile(r"[\uac00-\ud7a3]{2,}(?:\uace0|\uba70|\uc9c0\ub9cc|\uba74\uc11c|\uc544\uc11c|\uc5b4\uc11c|\ub294\ub370),\s")
RX_FORMAL_KO = re.compile(r"(?:\uc785\ub2c8\ub2e4|\ud569\ub2c8\ub2e4|\ub429\ub2c8\ub2e4|\uc788\uc2b5\ub2c8\ub2e4|\uc5c6\uc2b5\ub2c8\ub2e4|\uc54a\uc2b5\ub2c8\ub2e4)[.?!]$")
RX_PREACHY_KO = re.compile(r"\ud574\uc57c\s*(?:\ud569\ub2c8\ub2e4|\ud55c\ub2e4|\ud558\uc8e0|\ud574\uc694)[.?!]$")
RX_ABSTRACT_KO = re.compile(r"[\uac00-\ud7a3]{2,}\uc801(?:\uc778)?\s+[\uac00-\ud7a3]{2,}")

BANNED_CLICHES_KO = [
    ("ko-cliche-1", r"\ub9d0\uc500\ub4dc\ub9ac\uaca0\uc2b5\ub2c8\ub2e4|\ub9d0\uc500\ub4dc\ub9b4\uac8c\uc694", "Meta announcement cliche banned"),
    ("ko-cliche-2", r"\uc0b4\ud3b4\ubcf4\uaca0\uc2b5\ub2c8\ub2e4|\uc54c\uc544\ubcf4\uaca0\uc2b5\ub2c8\ub2e4|\ubcf4\uaca0\uc2b5\ub2c8\ub2e4(?=[.?!])", "Meta preview cliche banned"),
    ("ko-cliche-3", r"\uc815\ub9ac\ud558\uaca0\uc2b5\ub2c8\ub2e4|\uc694\uc57d\ud558\uaca0\uc2b5\ub2c8\ub2e4", "Meta wrap-up cliche banned"),
    ("ko-cliche-4", r"\ubcf4\uc5ec\s*\ub4dc\ub9ac\ub824\ub294\s*\uc7a5|\uc124\uba85\ud558\ub294\s*\uc2ac\ub77c\uc774\ub4dc|\ub2e4\ub8e8\ub294\s*\uc7a5\uc785\ub2c8\ub2e4", "Slide self-reference banned"),
    ("ko-cliche-5", r"(?:^|\s)(?:\ub530\ub77c\uc11c|\uadf8\ub7ec\ubbc0\ub85c|\uc774\ub85c\uc368|\uacb0\uacfc\uc801\uc73c\ub85c)\s", "Stiff written conjunction banned"),
    ("ko-cliche-6", r"(?:^|\s)\ud574\ub2f9\s+[\uac00-\ud7a3A-Za-z]", "Translationese determiner banned"),
    ("ko-cliche-7", r"\uc218\ud589\ud569\ub2c8\ub2e4|\uc218\ud589\ud558\uace0|\uc81c\uacf5\ud569\ub2c8\ub2e4|\uc81c\uacf5\ud558\uba70|\uae30\ub2a5\ud569\ub2c8\ub2e4", "Translationese light-verb banned"),
    ("ko-cliche-8", r"\ud575\uc2ec\uc801\uc778|\ud601\uc2e0\uc801\uc778|\uad04\ubaa9\ud560|\uc8fc\ubaa9\ud560\s*\ub9cc\ud55c|\ud68d\uae30\uc801\uc778", "Hype modifier banned"),
    ("ko-cliche-9", r"\uad00\ucc30\ud560\s*\uc218\s*\uc788\uc2b5\ub2c8\ub2e4|\ud655\uc778\ud558\uc2e4\s*\uc218\s*\uc788\uc2b5\ub2c8\ub2e4|\ubcfc\s*\uc218\s*\uc788\uc2b5\ub2c8\ub2e4", "Passive observation phrasing banned"),
]


def strip_cues_and_tags(script_html: str) -> str:
    s = re.sub(r'<button\b[^>]*class="[^"]*act-cue[^"]*"[^>]*>.*?</button>', " ", script_html, flags=re.S)
    s = re.sub(r'<span\b[^>]*class="[^"]*stage-cue[^"]*"[^>]*>.*?</span>', " ", s, flags=re.S)
    return s


def plain(html_s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_s)).strip()


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.?!])\s+", text.strip())
    return [p.strip() for p in parts if len(p.strip()) >= 3]


def auto_required_acts_for_slide(slide_html: str) -> list[str]:
    """Infer interactive actions on a slide when deck.config.json omits explicit required_acts."""
    vis = re.sub(r'<aside class="notes">.*?</aside>', "", slide_html, flags=re.S)
    acts: list[str] = []
    if 'data-widget="matrix"' in vis:
        for l in re.findall(r'button[^>]*data-lens="([^"]+)"', vis):
            acts.append(f"lens:{l}")
    if 'data-widget="select"' in vis:
        for m in re.findall(r'data-key="([^"]+)"', vis):
            if f"select:{m}" not in acts:
                acts.append(f"select:{m}")
    if 'data-widget="cf"' in vis:
        for m in re.findall(r'data-cf="([^"]+)"', vis):
            acts.append(f"cf:{m}")
        if acts:
            acts.append("cf:all")
    if 'data-widget="stepper"' in vis:
        for m in re.findall(r'class="[^"]*stp-dot[^"]*"[^>]*data-step="([^"]+)"|data-step="([^"]+)"[^>]*class="[^"]*stp-dot[^"]*"', vis):
            step = m[0] or m[1]
            acts.append(f"step:{step}")
    for pv in re.findall(r'data-pview="([^"]+)"', vis):
        acts.append(f"pview:{pv}")
    return acts


def audit_script(
    deck_dir: Path,
    html_path: Path | None = None,
    base_slide: int = 1,
    expect_count: int | None = None,
    slide_range_arg: tuple[int, int] | None = None,
    lang_override: str | None = None,
) -> dict:
    root = deck_dir.resolve()
    cfg_path = root / "deck.config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    lang = (lang_override or cfg.get("language") or "en").lower()

    target_html = html_path.resolve() if html_path else (root / "index.html")
    page = target_html.read_text(encoding="utf-8")
    slides = [c for c in re.split(r'(?=<section class="slide\b)', page) if c.startswith('<section class="slide')]

    expected = expect_count or cfg.get("expected_slides") or len(slides)
    slide_range = slide_range_arg or (base_slide, base_slide + expected - 1)

    cfg_req_acts: dict[int, list[str]] = {int(k): list(v) for k, v in (cfg.get("required_acts") or {}).items()}
    tech_allow = set(cfg.get("tech_allow_abstract_nouns", []))

    issues: list[dict] = []
    if expect_count is not None and len(slides) != expect_count:
        issues.append({"slide": 0, "code": "slide-count", "msg": f"slide count mismatch ({len(slides)} != expected {expect_count})"})

    stats: dict = {"language": lang, "slides_checked": 0, "total_script_chars": 0, "total_antithesis": 0, "per_slide": []}

    for k, s in enumerate(slides):
        idx = base_slide + k
        if not (slide_range[0] <= idx <= slide_range[1]):
            continue
        stats["slides_checked"] += 1
        nm = re.search(r'<aside class="notes">(.*?)</aside>', s, re.S)
        if not nm:
            issues.append({"slide": idx, "code": "no-notes", "msg": "missing aside.notes"})
            continue
        notes = nm.group(1)

        script_html = extract_script_inner(notes)
        if script_html is None:
            issues.append({"slide": idx, "code": "no-script", "msg": "missing .script block"})
            continue

        acts_found = re.findall(
            r'class="[^"]*act-cue[^"]*"[^>]*data-act="([^"]+)"|data-act="([^"]+)"[^>]*class="[^"]*act-cue[^"]*"',
            notes,
        )
        acts = [a or b for a, b in acts_found]
        stage_cues = re.findall(r'class="[^"]*stage-cue[^"]*"', notes)

        req_for_slide = cfg_req_acts.get(idx) if idx in cfg_req_acts else auto_required_acts_for_slide(s)
        is_interactive = bool(req_for_slide)
        if is_interactive:
            missing = [req for req in req_for_slide if req not in acts]
            if missing:
                issues.append({"slide": idx, "code": "missing-act", "msg": "missing required interactive act-cue: " + ", ".join(missing)})
        else:
            if len(stage_cues) + len(acts) < 2:
                issues.append({
                    "slide": idx,
                    "code": "missing-stage-cue",
                    "msg": f"static slide needs >= 2 .stage-cue gaze pointers (found {len(stage_cues) + len(acts)})",
                })

        spoken_only_html = strip_cues_and_tags(script_html)
        paras = [plain(p) for p in re.findall(r"<p\b[^>]*>(.*?)</p>", spoken_only_html, re.S)]
        if not paras:
            paras = [plain(spoken_only_html)]
        paras = [p for p in paras if p]
        full_text = " ".join(paras)
        sents = split_sentences(full_text)

        n_chars = len(full_text)
        stats["total_script_chars"] += n_chars

        if lang == "ko":
            min_chars = 420 if is_interactive else 260
            max_chars = 1650 if is_interactive else 950
        else:
            min_chars = 500 if is_interactive else 340
            max_chars = 2300 if is_interactive else 1450

        if n_chars < min_chars:
            issues.append({"slide": idx, "code": "too-short", "msg": f"speaker script too short ({n_chars} < {min_chars} chars)"})
        if n_chars > max_chars:
            issues.append({"slide": idx, "code": "too-long", "msg": f"speaker script too long ({n_chars} > {max_chars} chars)"})
        if len(sents) < 5:
            issues.append({"slide": idx, "code": "few-sents", "msg": f"too few spoken sentences ({len(sents)} < 5)"})

        lengths = [len(st) for st in sents]
        formal_ratio = 0.0
        anti_count = 0

        if lang == "ko":
            c8_hits = [m.group(0) for m in RX_C8_KO.finditer(full_text)]
            anti_count = len(c8_hits)
            stats["total_antithesis"] += anti_count
            if anti_count > 1:
                issues.append({"slide": idx, "code": "C-8", "msg": f"antithesis count > 1 ({anti_count})"})

            c11_hits = [m.group(0).strip() for m in RX_C11_KO.finditer(full_text)]
            if c11_hits:
                issues.append({"slide": idx, "code": "C-11", "msg": f"comma immediately after connective ending ({len(c11_hits)})"})

            formal_flags = [bool(RX_FORMAL_KO.search(st)) for st in sents]
            streak = 0
            max_streak = 0
            for fl in formal_flags:
                streak = streak + 1 if fl else 0
                max_streak = max(max_streak, streak)
            formal_ratio = (sum(formal_flags) / len(sents)) if sents else 0.0
            if max_streak >= 3:
                issues.append({"slide": idx, "code": "E-2-streak", "msg": f"consecutive formal endings >= 3 ({max_streak})"})
            if formal_ratio > 0.48:
                issues.append({"slide": idx, "code": "E-2-ratio", "msg": f"formal ending ratio > 48% ({formal_ratio * 100:.0f}%)"})

            if lengths and max(lengths) < 85:
                issues.append({"slide": idx, "code": "E-1-long", "msg": f"need >= 1 flowing sentence >= 85 chars (max {max(lengths)})"})
            if lengths and min(lengths) > 38:
                issues.append({"slide": idx, "code": "E-1-short", "msg": f"need >= 1 punchy sentence <= 38 chars (min {min(lengths)})"})

            i4_count = sum(1 for p in paras if RX_PREACHY_KO.search(p))
            if i4_count > 1:
                issues.append({"slide": idx, "code": "I-4", "msg": f"preachy paragraph endings > 1 ({i4_count})"})

            f5_hits = RX_ABSTRACT_KO.findall(full_text)
            f5_bad = [h for h in f5_hits if h not in tech_allow]
            if len(f5_bad) >= 3:
                issues.append({"slide": idx, "code": "F-5", "msg": f"abstract noun modifier chain >= 3 ({len(f5_bad)})"})

            for cid, rx, why in BANNED_CLICHES_KO:
                for m in re.finditer(rx, full_text):
                    issues.append({"slide": idx, "code": cid, "msg": f"{why} -> {full_text[max(0, m.start() - 12):m.end() + 18]!r}"})
        else:
            anti_hits = [m.group(0) for m in re.finditer(r"\bnot\s+(?:just|only|merely)\b[^.?!]{1,65}\bbut\b", full_text, re.I)]
            anti_count = len(anti_hits)
            stats["total_antithesis"] += anti_count
            if anti_count > 1:
                issues.append({"slide": idx, "code": "EN-antithesis", "msg": f"'not just X, but Y' antithesis > 1 ({anti_count})"})
            if lengths and max(lengths) < 110:
                issues.append({"slide": idx, "code": "EN-long", "msg": f"need >= 1 flowing walkthrough sentence >= 110 chars (max {max(lengths)})"})
            if lengths and min(lengths) > 60:
                issues.append({"slide": idx, "code": "EN-short", "msg": f"need >= 1 short punchy sentence <= 60 chars (min {min(lengths)})"})
            for cid, rx, why in BANNED_CLICHES_EN:
                for m in re.finditer(rx, full_text, re.I):
                    issues.append({"slide": idx, "code": cid, "msg": f"{why} -> {full_text[max(0, m.start() - 12):m.end() + 18]!r}"})

        stats["per_slide"].append({
            "slide": idx,
            "chars": n_chars,
            "sents": len(sents),
            "acts": len(acts),
            "stage_cues": len(stage_cues),
            "antithesis": anti_count,
            "formal_ratio": round(formal_ratio, 2),
            "min_len": min(lengths) if lengths else 0,
            "max_len": max(lengths) if lengths else 0,
        })

    anti_density = (stats["total_antithesis"] / max(1, stats["total_script_chars"])) * 1000.0
    stats["antithesis_per_1k"] = round(anti_density, 2)
    cap = 1.3 if lang == "ko" else 1.5
    if anti_density > cap:
        issues.append({"slide": 0, "code": "antithesis-density", "msg": f"deck antithesis density too high ({anti_density:.2f} / 1k > {cap})"})

    ok = len(issues) == 0
    return {"pass": ok, "stats": stats, "issues": issues}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gate 2 -- Spoken speaker-script Anti-Slop & interactive action cue auditor.")
    ap.add_argument("--deck", default=".", help="Deck root directory")
    ap.add_argument("--html", help="Input HTML path (default: <deck>/index.html)")
    ap.add_argument("--base-slide", type=int, default=1, help="1-based starting slide index")
    ap.add_argument("--expect", type=int, help="Expected slide count")
    ap.add_argument("--slides", help="Slide range A-B")
    ap.add_argument("--lang", choices=["en", "ko"], help="Override language profile (default: deck.config.json or en)")
    ap.add_argument("--json", help="Write JSON report to path")
    args = ap.parse_args(argv)

    sr = None
    if args.slides:
        a, b = args.slides.split("-")
        sr = (int(a), int(b))

    res = audit_script(
        deck_dir=Path(args.deck),
        html_path=Path(args.html) if args.html else None,
        base_slide=args.base_slide,
        expect_count=args.expect,
        slide_range_arg=sr,
        lang_override=args.lang,
    )
    st = res["stats"]
    print(
        f"audit_script: lang={st['language']} | slides {st['slides_checked']} | "
        f"chars {st['total_script_chars']} | antithesis {st['antithesis_per_1k']:.2f}/1k | issues {len(res['issues'])}"
    )
    for it in res["issues"][:60]:
        print(f"  slide {it['slide']:02d} [{it['code']}] {it['msg']}")
    print("RESULT:", "PASS" if res["pass"] else "FAIL")

    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
