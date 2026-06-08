"""
Reads data/pages.json, applies text cleaning, writes data/pages_clean.json.

Run with:  python3 src/rag/clean.py
"""

import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_PATH = PROJECT_ROOT / "data" / "pages.json"
OUTPUT_PATH = PROJECT_ROOT / "data" / "pages_clean.json"


def remove_trailing_page_number(text: str) -> str:
    """Remove the printed manual page number that pypdf pulls in at the end of each page."""
    return re.sub(r"\n\d{1,3}\s*$", "", text).rstrip()


def rejoin_orphan_letters(text: str) -> str:
    """
    Fix single-letter lines caused by PDF drop-cap / decorative-initial rendering.

    Pattern: a line that is exactly one letter, sandwiched between content lines.
    e.g.  "...Motorists\nf\nrom the Registry..."  →  "...Motorists\nfrom the Registry..."
    """
    # A lone letter on its own line, followed immediately by lowercase continuation
    text = re.sub(r"\n([A-Za-z])\n([a-z])", lambda m: "\n" + m.group(1) + m.group(2), text)
    return text


def fix_spaced_letters(text: str) -> str:
    """
    Fix kerning artifacts like "o f" → "of", "a nd" → "and".

    Only targets 1-char + space + 1-to-3-char sequences that form common short words,
    to avoid false-positives on intentional spacing.
    """
    SHORT_WORDS = {"of", "or", "an", "in", "to", "at", "as", "by", "on",
                   "and", "the", "for", "not", "but", "nor", "yet", "so"}

    def _fix(m: re.Match) -> str:
        joined = m.group(1) + m.group(2)
        return joined if joined.lower() in SHORT_WORDS else m.group(0)

    return re.sub(r"\b([a-z])\s([a-z]{1,3})\b", _fix, text)


def clean(text: str) -> str:
    text = remove_trailing_page_number(text)
    text = rejoin_orphan_letters(text)
    text = fix_spaced_letters(text)
    return text


def main():
    with open(INPUT_PATH, encoding="utf-8") as f:
        pages = json.load(f)

    cleaned = [{**p, "text": clean(p["text"])} for p in pages if p["chapter"] is not None]

    dropped_toc = len(pages) - len(cleaned)
    print(f"TOC/cover pages dropped: {dropped_toc}")

    changed = sum(
        1 for orig, fixed in zip(
            [p for p in pages if p["chapter"] is not None], cleaned
        ) if orig["text"] != fixed["text"]
    )
    print(f"Pages modified by cleaning: {changed} / {len(cleaned)}")

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, ensure_ascii=False, indent=2)
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    sys.exit(main())
