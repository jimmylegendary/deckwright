#!/usr/bin/env -S python3 -B
"""deckwright library package: offline interactive technical presentation compiler and 3-gate QA suite."""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

__version__ = "0.1.0"

if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("deckwright_lib package v0.1.0")
    raise SystemExit(0)
