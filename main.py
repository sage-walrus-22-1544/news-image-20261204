#!/usr/bin/env python3
"""Entrypoint: write the 4 December 2026 world-news front page.

Run:  python3 main.py
Writes entry.png (1024x1024) next to this file and to /output/entry.png.
Deterministic: same bytes on every run, no network.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import generate


def main():
    img = generate.build()
    here = os.path.dirname(os.path.abspath(__file__))
    img.save(os.path.join(here, "entry.png"), format="PNG")
    try:
        os.makedirs("/output", exist_ok=True)
        img.save("/output/entry.png", format="PNG")
    except OSError:
        pass
    print("wrote entry.png (1024x1024)")


if __name__ == "__main__":
    main()
