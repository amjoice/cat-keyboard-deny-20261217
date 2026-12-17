#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Writes the entry picture to <output>/entry.png. The artwork is shipped
pre-rendered as entry.png beside this file (see render.py for its source);
this entrypoint is stdlib-only so it runs in the plain grading sandbox.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(src, "rb") as fsrc, open(dst, "wb") as fdst:
        shutil.copyfileobj(fsrc, fdst)
    os.chmod(dst, 0o644)


if __name__ == "__main__":
    main()
