"""Public repository hygiene and English-only distribution gate tests.

Verifies across every file in the repository (and git commit history when .git is present):
1. Zero leaked Linux/macOS host user home paths, private LAN or CGNAT (100.64.0.0/10) IP addresses,
   or secret API key/token patterns.
2. Zero symbolic links inside the skill package.
3. Every text file other than README.ko.md (the localized Korean documentation) contains zero
   Hangul or CJK characters across code, comments, templates, examples, SVGs, and Markdown docs.
"""
from __future__ import annotations

import ipaddress
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", "node_modules", ".qa"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2", ".ttf"}
LOCALIZED_DOC_ALLOWLIST = {"README.ko.md"}

ALLOWED_DUMMY_HOMES = {"/home/alice", "/Users/bob"}

HOST_HOME_RE = re.compile(r"(?:/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+)")
IPV4_CANDIDATE_RE = re.compile(r"\b(?:10|100|172|192)\.(?:\d{1,3}\.){2}\d{1,3}\b")
SECRET_TOKEN_RE = re.compile(
    r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"
)
NON_ENGLISH_CJK_HANGUL_RE = re.compile(
    r"[\u1100-\u11FF\u3040-\u30FF\u3130-\u318F\u4E00-\u9FFF\uA960-\uA97F\uAC00-\uD7AF\uD7B0-\uD7FF]"
)
CGNAT_NET = ipaddress.ip_network("100.64.0.0/10")


def _iter_repo_files() -> list[Path]:
    out: list[Path] = []
    for p in sorted(ROOT.rglob("*")):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file() or p.is_symlink():
            out.append(p)
    return out


def _scan_text_leaks(text: str) -> list[str]:
    reasons: list[str] = []
    for m in HOST_HOME_RE.finditer(text):
        hit = m.group(0)
        if not any(hit == d or hit.startswith(d + "/") for d in ALLOWED_DUMMY_HOMES):
            reasons.append(f"host home path leaked: {hit!r}")
    for m in IPV4_CANDIDATE_RE.finditer(text):
        raw = m.group(0)
        try:
            ip = ipaddress.ip_address(raw)
        except ValueError:
            continue
        if ip in CGNAT_NET:
            reasons.append(f"CGNAT/Tailscale IP leaked: {raw!r}")
        elif ip.is_private:
            reasons.append(f"private RFC1918 IP leaked: {raw!r}")
    for m in SECRET_TOKEN_RE.finditer(text):
        reasons.append(f"secret token pattern leaked: {m.group(0)[:10]!r}")
    return reasons


class PublicHygieneTests(unittest.TestCase):
    def test_no_symlinks_in_repository(self) -> None:
        symlinks = [p.relative_to(ROOT).as_posix() for p in _iter_repo_files() if p.is_symlink()]
        self.assertEqual(symlinks, [], f"Symlinks are forbidden in skill repositories: {symlinks}")

    def test_no_host_paths_private_ips_or_secrets(self) -> None:
        violations: list[str] = []
        for fp in _iter_repo_files():
            rel = fp.relative_to(ROOT).as_posix()
            if rel == "tests/test_public_hygiene.py" or fp.suffix.lower() in BINARY_SUFFIXES:
                continue
            text = fp.read_text(encoding="utf-8", errors="ignore")
            for reason in _scan_text_leaks(text):
                violations.append(f"{rel}: {reason}")
        self.assertEqual(violations, [], "Public hygiene violations:\n" + "\n".join(violations))

    def test_english_only_outside_korean_readme(self) -> None:
        violations: list[str] = []
        for fp in _iter_repo_files():
            rel = fp.relative_to(ROOT).as_posix()
            if rel in LOCALIZED_DOC_ALLOWLIST or fp.suffix.lower() in BINARY_SUFFIXES:
                continue
            text = fp.read_text(encoding="utf-8", errors="ignore")
            for lineno, line in enumerate(text.splitlines(), 1):
                m = NON_ENGLISH_CJK_HANGUL_RE.search(line)
                if m:
                    violations.append(f"{rel}:{lineno}: non-English char {m.group(0)!r} in {line.strip()[:80]!r}")
                    break
        self.assertEqual(violations, [], "Non-English text outside README.ko.md:\n" + "\n".join(violations))

    def test_git_history_contains_no_host_paths_or_private_ips(self) -> None:
        if not (ROOT / ".git").exists():
            return
        proc = subprocess.run(
            ["git", "-C", str(ROOT), "log", "--all", "-p", "--", ".", ":(exclude)tests/test_public_hygiene.py"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            check=False,
        )
        if proc.returncode != 0 or not proc.stdout:
            return
        leaks = _scan_text_leaks(proc.stdout)
        self.assertEqual(leaks, [], "Git history leak detected:\n" + "\n".join(leaks[:20]))


if __name__ == "__main__":
    unittest.main()
