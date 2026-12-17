#!/usr/bin/env python3
"""The owner's contact details (the Instagram handle, the phone and WhatsApp number), kept out of this public repo
(owner, 2026-12-17: "Yes move it to private repo"). They live in brand-private.json in the private reels repo:

    {"handle": "@...", "phone": "+91 ...", "whatsapp": "..."}

found at $NH_PRIVATE, else /home/user/nutrition-hub-reels/brand-private.json. render.cjs passes the same file to every
template as window.NH_PRIVATE. Without the file, the tools leave the handle and number out (no placeholder on screen).

    python3 private_brand.py handle        # prints one value
"""
import json
import os
import sys
from pathlib import Path

PATH = Path(os.environ.get("NH_PRIVATE", "/home/user/nutrition-hub-reels/brand-private.json"))


def load():
    try:
        return json.loads(PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def get(key, default=""):
    return load().get(key) or default


if __name__ == "__main__":
    print(get(sys.argv[1] if len(sys.argv) > 1 else "handle"))
