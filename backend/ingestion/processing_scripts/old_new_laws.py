import argparse
import json
import re
import time
from pathlib import Path

import pytesseract
from PIL import Image
from pdf2image import convert_from_path, pdfinfo_from_path

REPO = Path(__file__).resolve().parents[3]
SOURCE_DIR = REPO / "ingestion" / "data" / "old_vs_new_laws"
OUT_DIR = REPO / "ingestion" / "processed" / "sources" / "old_vs_new_laws"

PAD = 8     # stay this many pixels clear of each ruled line
MERGE = 20  # ruled lines closer than this many pixels are one line drawn twice
INK = [255] * 128 + [0] * 128  # grey level -> 255 for dark pixels (ink), 0 for paper


def render_page(pdf, page: int) -> Image.Image:
    [img] = convert_from_path(
        pdf, dpi=300, first_page=page, last_page=page, grayscale=True)
    return img


def _ruled_lines(profile: bytes, min_fill: float) -> list[int]:
    """Positions where a row/column of pixels is mostly ink, i.e. a ruled table line."""
    hits = [i for i, v in enumerate(profile) if v > min_fill * 255]
    runs: list[list[int]] = []
    for i in hits:
        if runs and i - runs[-1][-1] <= MERGE:
            runs[-1].append(i)
        else:
            runs.append([i])
    return [(run[0] + run[-1]) // 2 for run in runs]


def split_columns(img: Image.Image) -> tuple[Image.Image, Image.Image] | None:
    ink = img.convert("L").point(INK)
    w, h = ink.size
    ys = _ruled_lines(ink.resize((1, h), Image.Resampling.BOX).tobytes(),
                      0.5)  # horizontal lines
    if len(ys) < 2:
        return None
    top, bottom = ys[0], ys[-1]
    # Measure vertical lines inside the table only, so a table that fills just
    # part of the page (the last page of a section) is still recognised.
    table = ink.crop((0, top, w, bottom))
    xs = _ruled_lines(table.resize((w, 1), Image.Resampling.BOX).tobytes(),
                      0.4)  # vertical lines
    if len(xs) != 3:
        return None
    left, mid, right = xs
    # Comparison pages split down the centre. The "list of provisions added/omitted"
    # pages also have 3 lines, but their middle line sits next to a narrow
    # section-number column, far left of centre.
    if abs(mid - (left + right) / 2) > 0.1 * (right - left):
        return None
    new = img.crop((left + PAD, top + PAD, mid - PAD, bottom - PAD))
    old = img.crop((mid + PAD, top + PAD, right - PAD, bottom - PAD))
    return new, old


def ocr(img: Image.Image) -> str:
    text = pytesseract.image_to_string(img, lang="eng", config="--psm 6")
    return re.sub(r"(?m)^\W*[S§]\.\s*(\d+[A-Z]?)\.", r"S.\1.", text).strip()


def read_page(pdf, page: int) -> dict:
    img = render_page(pdf, page)
    cols = split_columns(img)
    if cols:
        new, old = cols
        return {"page": page, "layout": "two_column", "new": ocr(new), "old": ocr(old)}
    return {"page": page, "layout": "full", "text": ocr(img)}


def slug(pdf: Path) -> str:
    """'comparision for new law 24 v1.pdf' -> 'comparision-for-new-law-24-v1'"""
    return re.sub(r"[^a-z0-9]+", "-", pdf.stem.lower()).strip("-")


def done_pages(out: Path) -> set[int]:
    """Pages already in pages.jsonl, so a re-run continues where it stopped."""
    if not out.exists():
        return set()
    with out.open() as f:
        return {json.loads(line)["page"] for line in f if line.strip()}


def process(pdf: Path, pages: range | None = None) -> None:
    total = pdfinfo_from_path(str(pdf))["Pages"]
    pages = pages or range(1, total + 1)
    out = OUT_DIR / slug(pdf) / "pages.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)

    skip = done_pages(out)
    todo = [p for p in pages if p not in skip and 1 <= p <= total]
    print(f"{pdf.name}: {total} pages, {len(todo)} to do, {len(skip)} already done -> {out}")

    started = time.monotonic()
    with out.open("a") as f:
        for n, page in enumerate(todo, 1):
            row = read_page(pdf, page)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()  # each finished page is saved, even if the run is stopped
            rate = (time.monotonic() - started) / n
            print(
                f"  page {page:>3} {row['layout']:<10} {n}/{len(todo)}  ~{rate * (len(todo) - n) / 60:.1f} min left")


def page_range(text: str) -> range:
    """'41-45' -> range(41, 46); '42' -> range(42, 43)"""
    first, _, last = text.partition("-")
    return range(int(first), int(last or first) + 1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="OCR the old-vs-new law comparison books into pages.jsonl")
    parser.add_argument(
        "files", nargs="*", help="PDF names in ingestion/data/old_vs_new_laws (default: all)")
    parser.add_argument("--pages", type=page_range,
                        help="only these pages, e.g. 41-45 (for testing)")
    args = parser.parse_args()

    pdfs = [SOURCE_DIR /
            f for f in args.files] or sorted(SOURCE_DIR.glob("*.pdf"))
    for pdf in pdfs:
        if not pdf.exists():
            raise SystemExit(f"not found: {pdf}")
        process(pdf, args.pages)


if __name__ == "__main__":
    main()
