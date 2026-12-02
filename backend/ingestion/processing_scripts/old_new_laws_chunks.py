"""Cut the OCR'd comparison pages into chunks for AI mode: one chunk per page.

    uv run python ingestion/processing_scripts/old_new_laws_chunks.py

Reads  ingestion/processed/sources/old_vs_new_laws/<book>/pages.jsonl
Writes ingestion/processed/sources/old_vs_new_laws/<book>/chunks.jsonl

Two-column pages become "new law text + old law text" chunks. Table pages are left out
(the vision model and old_new_laws_map.py handle those), and so are covers and blank pages.
"""
import json
import re

from old_new_laws import OUT_DIR

BOOKS = {
    "comparision-for-new-law-24-v1": "Vol. I",
    "comparision-for-new-law-24-v2": "Vol. II",
}

# Full-page (not two-column) pages worth keeping, with the sections they cover;
# every other full page is a cover, table or blank page.
PROSE_PAGES = {
    "comparision-for-new-law-24-v1": {
        39: ("Statement of Objects and Reasons of the BNSS, 2023", []),
        40: ("Statement of Objects and Reasons of the BNSS, 2023", []),
        189: ("Compounding of offences: BNSS 359 and CrPC 320", ["BNSS 359", "CrPC 320"]),
        196: ("Compounding of offences: BNSS 359 and CrPC 320", ["BNSS 359", "CrPC 320"]),
    },
    "comparision-for-new-law-24-v2": {
        37: ("Statement of Objects and Reasons of the BNS, 2023", []),
        38: ("Statement of Objects and Reasons of the BNS, 2023", []),
        174: ("Statement of Objects and Reasons of the BSA, 2023", []),
        175: ("Statement of Objects and Reasons of the BSA, 2023", []),
    },
}

ACTS = {
    "BNSS": "Bharatiya Nagarik Suraksha Sanhita, 2023", "CrPC": "Code of Criminal Procedure, 1973",
    "BNS": "Bharatiya Nyaya Sanhita, 2023", "IPC": "Indian Penal Code, 1860",
    "BSA": "Bharatiya Sakshya Adhiniyam, 2023", "IEA": "Indian Evidence Act, 1872",
}

# A section heading at the start of a line: "S.35.", "35. When police…", "29.“Document”", and OCR's "8.357." for "S.357."
SECTION_START = re.compile(r"(?m)^\s*(?:[S§8]\.\s*)?(\d{1,3}[A-Z]{0,3})\.\s*\S")


def acts(book: str, page: int) -> tuple[str, str]:
    """(new act, old act) for a two-column page."""
    if book.endswith("v1"):
        return "BNSS", "CrPC"
    return ("BNS", "IPC") if page < 150 else ("BSA", "IEA")


def body_of(column: str) -> str:
    """Drop the act-name line at the top of a column and tidy whitespace."""
    lines = column.strip().splitlines()
    if lines and re.search(r"sanhita|code|act|adhiniyam", lines[0], re.I) and len(lines[0]) < 60:
        lines = lines[1:]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def section_numbers(text: str) -> list[str]:
    seen = []
    for n in SECTION_START.findall(text):
        if n not in seen:
            seen.append(n)
    return seen


def chunk_book(book: str) -> list[dict]:
    pages = sorted(map(json.loads, (OUT_DIR / book / "pages.jsonl").open()), key=lambda r: r["page"])
    chunks = []
    last = {"new": None, "old": None}  # section still running on from the previous page
    for r in pages:
        page = r["page"]
        if r["layout"] == "full":
            if page in PROSE_PAGES[book]:
                title, refs = PROSE_PAGES[book][page]
                text = re.sub(r"^\W*\w{0,3}\W*\n", "", r["text"].strip())  # stray OCR junk like "fn" above the text
                chunks.append({"id": f"{book[-2:]}-p{page:03d}",
                               "heading": f"{title} ({BOOKS[book]}, page {page})",
                               "body": text, "pages": {"book": book, "pdf": [page]}, "refs": refs})
            continue

        new_act, old_act = acts(book, page)
        new_body, old_body = body_of(r["new"]), body_of(r["old"])
        labels, refs = [], []
        for side, act, body in (("new", new_act, new_body), ("old", old_act, old_body)):
            nums = section_numbers(body)
            if nums:
                # The page may open with the end of the previous page's section before a new one starts.
                first = SECTION_START.search(body)
                if last[side] and first and len(body[:first.start()].split()) > 15 and last[side] not in nums:
                    refs.append(f"{act} {last[side]}")
                last[side] = nums[-1]
                labels.append(f"{act} {', '.join(nums)}")
                refs += [f"{act} {n}" for n in nums]
            elif last[side]:
                labels.append(f"{act} {last[side]} (contd.)")
                refs.append(f"{act} {last[side]}")
            else:
                labels.append(act)
        if len(re.sub(r"[\W_]+", "", old_body)) < 20:
            old_body = "(no corresponding provision in the old law)"

        chunks.append({
            "id": f"{book[-2:]}-p{page:03d}",
            "heading": f"{labels[0]} ↔ {labels[1]}: what changed ({BOOKS[book]}, page {page})",
            "body": f"New law: {ACTS[new_act]}\n{new_body}\n\nOld law: {ACTS[old_act]}\n{old_body}",
            "pages": {"book": book, "pdf": [page]},
            "refs": refs,  # e.g. ["BNSS 35", "CrPC 41", "CrPC 41A"]: lets AI mode fetch the pages for a section
        })
    return chunks


def main() -> None:
    for book in BOOKS:
        chunks = chunk_book(book)
        out = OUT_DIR / book / "chunks.jsonl"
        with out.open("w") as f:
            for c in chunks:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")
        words = sorted(len(c["body"].split()) for c in chunks)
        print(f"{book}: {len(chunks)} chunks -> {out}  (words per chunk: median {words[len(words) // 2]}, max {words[-1]})")


if __name__ == "__main__":
    main()
