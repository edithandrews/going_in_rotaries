"""
Extracts text from the MA Driver's Manual PDF and writes data/pages.json.
Each record is one page with cleaned text and structural metadata.
"""

import json
import re
import sys
from pathlib import Path
from pypdf import PdfReader

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PDF_PATH = PROJECT_ROOT / "Drivers_Manual_0426.pdf"
OUTPUT_PATH = PROJECT_ROOT / "data" / "pages.json"

# Matches "CHAPTER 1" only when it appears as a standalone heading line (all-caps, own line).
# Using re.MULTILINE so ^ anchors to line starts, not just start-of-string.
# Excludes inline law citations like "Chapter 90, Section 10".
CHAPTER_HEADING = re.compile(r"^CHAPTER\s+([1-9])\s*$", re.MULTILINE)


def clean_text(raw: str) -> str:
    """Normalize whitespace artifacts introduced by pypdf's PDF-to-text extraction."""
    # Collapse runs of spaces/tabs (but not newlines) to a single space
    text = re.sub(r"[ \t]+", " ", raw)
    # Strip trailing space on each line
    text = re.sub(r" +\n", "\n", text)
    # Collapse 3+ consecutive newlines to a paragraph break
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def detect_chapter(text: str, previous_chapter: int | None) -> int | None:
    """Return the chapter number visible on this page, or inherit from previous page."""
    match = CHAPTER_HEADING.search(text)
    if match:
        return int(match.group(1))
    return previous_chapter


def extract_pages(pdf_path: Path) -> list[dict]:
    reader = PdfReader(str(pdf_path))
    pages = []
    current_chapter: int | None = None

    for i, page in enumerate(reader.pages):
        raw = page.extract_text() or ""
        text = clean_text(raw)

        current_chapter = detect_chapter(text, current_chapter)

        pages.append({
            "page_num": i + 1,
            "chapter": current_chapter,
            "source": pdf_path.name,
            "text": text,
        })

    return pages


def main():
    print(f"Reading {PDF_PATH.name} …")
    pages = extract_pages(PDF_PATH)

    # Drop cover/blank pages that have almost no text
    non_empty = [p for p in pages if len(p["text"]) > 50]
    dropped = len(pages) - len(non_empty)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(non_empty, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(non_empty)} pages to {OUTPUT_PATH}  ({dropped} blank pages dropped)")

    # Quick sanity check — chapter distribution
    from collections import Counter
    ch_counts = Counter(p["chapter"] for p in non_empty)
    for ch, count in sorted(ch_counts.items(), key=lambda x: (x[0] is None, x[0])):
        label = f"Chapter {ch}" if ch else "Pre-chapter (intro/TOC)"
        print(f"  {label}: {count} pages")


if __name__ == "__main__":
    sys.exit(main())
