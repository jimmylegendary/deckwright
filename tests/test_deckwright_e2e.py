"""End-to-end verification tests for the deckwright CLI, starter scaffold, assets, and public examples."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "deckwright"
CLI = SKILL_DIR / "scripts" / "deckwright"
EXAMPLES_DIR = ROOT / "examples"


def _browser_qa_available() -> bool:
    if shutil.which("node") is None:
        return False
    probe = (
        "const c=[process.env.PLAYWRIGHT_MODULE_PATH,'playwright-core','playwright'].filter(Boolean);"
        "let ok=false;for(const x of c){try{require(x);ok=true;break;}catch(_){}}process.exit(ok?0:1);"
    )
    rc = subprocess.run(["node", "-e", probe], capture_output=True).returncode
    return rc == 0


class DeckwrightEndToEndTests(unittest.TestCase):
    def test_all_scripts_support_help_flag(self) -> None:
        py_targets = [CLI] + sorted((SKILL_DIR / "deckwright_lib").glob("*.py"))
        for target in py_targets:
            res = subprocess.run([sys.executable, "-B", str(target), "--help"], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"{target} --help failed: {res.stderr}")

        js_targets = sorted((SKILL_DIR / "deckwright_lib").glob("*.js")) + sorted(
            (SKILL_DIR / "assets_bundle").glob("*.js")
        )
        for target in js_targets:
            res = subprocess.run(["node", str(target), "--help"], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"{target} --help failed: {res.stderr}")

    def test_skill_markdown_and_references_structure(self) -> None:
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_md.startswith("---\nname: deckwright\n"), "SKILL.md missing frontmatter name")
        for md_file in [SKILL_DIR / "SKILL.md"] + sorted((SKILL_DIR / "references").glob("*.md")):
            txt = md_file.read_text(encoding="utf-8")
            self.assertNotIn("<!--", txt, f"{md_file} must not contain HTML comments")
        for rel_link in re.findall(r"\]\(\./([^)]+)\)", skill_md):
            self.assertTrue((SKILL_DIR / rel_link).exists(), f"Broken SKILL.md relative link: {rel_link}")

    def test_branding_svgs_and_showcase_screenshots_exist(self) -> None:
        for svg_name in ("logo.svg", "hero-banner.svg", "architecture.svg"):
            p = ROOT / "assets" / svg_name
            self.assertTrue(p.exists(), f"Missing branding SVG: {p}")
            ET.parse(p)

        expected_pngs = (
            "postgres-whiteprint-grid.png",
            "postgres-archmap-s04.png",
            "http3-quic-tokyonight-grid.png",
            "http3-quic-matrix-s03.png",
            "wasm-wasi-blueprint-grid.png",
            "wasm-wasi-pareto-s07.png",
            "presenter-mode-2way.png",
        )
        for png_name in expected_pngs:
            p = ROOT / "assets" / "examples" / png_name
            self.assertTrue(p.exists(), f"Missing README showcase PNG: {p}")
            raw = p.read_bytes()
            self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"), f"Invalid PNG header in {p}")
            self.assertGreater(len(raw), 15_000, f"Suspiciously small PNG {p} ({len(raw)} bytes)")

    def test_scaffold_starter_deck_passes_all_gates(self) -> None:
        skip_browser = os.environ.get("DECKWRIGHT_SKIP_BROWSER") == "1" or not _browser_qa_available()
        with tempfile.TemporaryDirectory(prefix="deckwright-e2e-") as tmp:
            deck_dir = Path(tmp) / "starter"
            r_init = subprocess.run([sys.executable, "-B", str(CLI), "init", str(deck_dir)], capture_output=True, text=True)
            self.assertEqual(r_init.returncode, 0, r_init.stderr)

            cmd = [sys.executable, "-B", str(CLI), "check-all", "--deck", str(deck_dir)]
            if skip_browser:
                cmd.append("--skip-browser")
            r_chk = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(r_chk.returncode, 0, f"Starter check-all failed:\n{r_chk.stdout}\n{r_chk.stderr}")

    def test_all_public_examples_pass_all_gates(self) -> None:
        skip_browser = os.environ.get("DECKWRIGHT_SKIP_BROWSER") == "1" or not _browser_qa_available()
        example_dirs = sorted(p for p in EXAMPLES_DIR.iterdir() if p.is_dir())
        self.assertGreaterEqual(len(example_dirs), 3, "Expected at least 3 example decks in examples/")

        for ex in example_dirs:
            with tempfile.TemporaryDirectory(prefix=f"dw-qa-{ex.name}-") as qa_out:
                r_ver = subprocess.run([sys.executable, "-B", str(CLI), "verify", "--deck", str(ex)], capture_output=True, text=True)
                self.assertEqual(r_ver.returncode, 0, f"{ex.name} Gate 1 failed:\n{r_ver.stdout}\n{r_ver.stderr}")

                r_aud = subprocess.run([sys.executable, "-B", str(CLI), "audit-script", "--deck", str(ex)], capture_output=True, text=True)
                self.assertEqual(r_aud.returncode, 0, f"{ex.name} Gate 2 failed:\n{r_aud.stdout}\n{r_aud.stderr}")

                if not skip_browser:
                    r_qa = subprocess.run(
                        [sys.executable, "-B", str(CLI), "qa", "--deck", str(ex), "--out", qa_out],
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(r_qa.returncode, 0, f"{ex.name} Gate 3 failed:\n{r_qa.stdout}\n{r_qa.stderr}")


if __name__ == "__main__":
    unittest.main()
