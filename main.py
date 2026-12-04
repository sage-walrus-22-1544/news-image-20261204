#!/usr/bin/env python3
"""Entrypoint: write the 4 December 2026 world-news front page.

Run:  python3 main.py
Writes entry.png (1024x1024) to the grader output dir
($MAKEFUN_OUTPUT_DIR, else /output when it exists, else this folder).
Deterministic: same bytes on every run, no network.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import generate


def output_dir(here):
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    return here


def main():
    img = generate.build()
    here = os.path.dirname(os.path.abspath(__file__))
    outdir = output_dir(here)
    os.makedirs(outdir, exist_ok=True)
    img.save(os.path.join(outdir, "entry.png"), format="PNG")
    os.chmod(os.path.join(outdir, "entry.png"), 0o644)
    if outdir != here:
        try:
            img.save(os.path.join(here, "entry.png"), format="PNG")
        except OSError:
            pass  # the grader mounts the repository read-only; /output is the entry
    print("wrote entry.png (1024x1024)")


if __name__ == "__main__":
    main()
