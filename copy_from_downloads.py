"""
copy_from_downloads.py
──────────────────────
Fallback: when Chrome saves the note to the Downloads folder,
this script finds it (including Chrome's (1), (2) suffixes) and
copies it to the Obsidian trunk.

Usage: python copy_from_downloads.py "Lichen Sclerosus et Atrophicus"
"""

import os
import shutil
import sys
import glob
from config import DOWNLOADS, TRUNK


def find_in_downloads(topic: str) -> str | None:
    """Find a downloaded note by topic name, handling Chrome's (N) suffix."""
    base = topic
    # Try exact match first
    candidates = [
        os.path.join(DOWNLOADS, f"{base}.md"),
        *sorted(
            glob.glob(os.path.join(DOWNLOADS, f"{base} (*).md")),
            key=os.path.getmtime,
            reverse=True,
        ),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def copy_to_trunk(topic: str) -> str:
    src = find_in_downloads(topic)
    if not src:
        raise FileNotFoundError(f"'{topic}.md' not found in Downloads: {DOWNLOADS}")
    dst = os.path.join(TRUNK, f"{topic}.md")
    os.makedirs(TRUNK, exist_ok=True)
    shutil.copy2(src, dst)
    print(f"✅ Copied: {dst} ({os.path.getsize(dst)} bytes)")
    return dst


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python copy_from_downloads.py <topic name>")
        sys.exit(1)
    copy_to_trunk(sys.argv[1])
