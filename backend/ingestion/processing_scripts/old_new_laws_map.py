"""Turn the vision model's chart and list tables into clean old <-> new section mapping rows.

    uv run python ingestion/processing_scripts/old_new_laws_map.py

Reads  ingestion/processed/sources/old_vs_new_laws/<book>/tables_<model>.jsonl
Writes ingestion/processed/sources/old_vs_new_laws/mapping.jsonl   one row per old <-> new pair
       ingestion/processed/sources/old_vs_new_laws/mapping_review.json   rows a human should look at
"""
import argparse
import json
import re
from collections import defaultdict

from old_new_laws import OUT_DIR
from old_new_laws_vl import DEFAULT_MODEL

# Which side of each chart page is the new law. Chart I lists new -> old, Chart II old -> new.
# The model's own headers are unreliable, so the book's page ranges decide (see its contents page).
CHARTS = {
    "comparision-for-new-law-24-v1": [
        (range(6, 16), "BNSS", "CrPC", "I"),
        (range(16, 26), "BNSS", "CrPC", "II"),
    ],
    "comparision-for-new-law-24-v2": [
        (range(4, 14), "BNS", "IPC", "I"),
        (range(14, 24), "BNS", "IPC", "II"),
        (range(159, 163), "BSA", "IEA", "I"),
        (range(163, 167), "BSA", "IEA", "II"),
    ],
}

# Lists of provisions added to the new law, or omitted from the old one.
LISTS = {
    "comparision-for-new-law-24-v1": {36: ("added", "BNSS", "CrPC"), 37: ("added", "BNSS", "CrPC"),
                                      38: ("omitted", "BNSS", "CrPC")},
    "comparision-for-new-law-24-v2": {35: ("added", "BNS", "IPC"), 36: ("omitted", "BNS", "IPC"),
                                      172: ("added", "BSA", "IEA"), 173: ("omitted", "BSA", "IEA")},
}

SECTION = re.compile(r"^\d+(-?[A-Z]{1,3})?(\([^)]*\))*$")    # 41, 25A, 153-AA, 2(1)(a), 438(1-A)
TITLE_WORDS = re.compile(r"^(sec\.?|section|heading|offence|page( no\.?)?|pg\.? no\.?|.*(code|sanhita|act|adhiniyam).*)$", re.I)


def clean(cell) -> str:
    return re.sub(r"\s+", " ", str(cell or "")).strip()


def is_section_cell(cell: str) -> bool:
    """Section cells start with a digit ('41A', '3,para 8'), or are a dash or blank."""
    return cell == "" or cell in ("-", "—", "–") or cell[0].isdigit()


def sections(cell: str) -> list[str] | None:
    """'233,234, 235' -> ['233','234','235'];  '-' -> [] (no equivalent);  '' -> None (merged cell).
    Anything that isn't a plain list of section numbers ('3,para 8', '23(2) Proviso') stays as one value."""
    if cell == "":
        return None
    if cell in ("-", "—", "–"):
        return []
    # '342 to 348' -> 342, 343, ..., 348
    cell = re.sub(r"\b(\d+)\s+to\s+(\d+)\b",
                  lambda m: ",".join(map(str, range(int(m[1]), int(m[2]) + 1))) if 0 < int(m[2]) - int(m[1]) < 50 else m[0],
                  cell, flags=re.I)
    parts = [p for p in re.split(r"[,\s]+", cell) if p]
    return parts if all(SECTION.match(p) for p in parts) else [cell]


def page_rows(table: dict, width: int) -> list[list[str]]:
    """All rows on the page, with the model's layout mistakes undone."""
    rows = []
    # The model sometimes puts the first data row, or the whole table, into "headers".
    for row in [table.get("headers") or []] + (table.get("rows") or []):
        row = [clean(c) for c in row]
        if len(row) > width and len(row) % width == 0:      # a whole table flattened into one list
            rows += [row[i:i + width] for i in range(0, len(row), width)]
        elif width == 5 and len(row) == 7 and not row[0] and not row[3]:
            rows.append([row[1], row[2], row[4], row[5], row[6]])  # empty act-name columns
        else:
            rows.append(row)
    return rows


def is_title(row: list[str]) -> bool:
    return all(not c or TITLE_WORDS.match(c) for c in row)


def chart_pairs(book: str, page: int, table: dict, new_act: str, old_act: str, chart: str, review: list) -> list[dict]:
    out, above = [], None
    for row in page_rows(table, 5):
        if is_title(row):
            continue
        if len(row) != 5:
            review.append({"book": book, "page": page, "problem": f"row has {len(row)} cells, expected 5", "row": row})
            continue
        first, second = (row[0], row[1]), (row[2], row[3])
        (new_sec, new_head), (old_sec, old_head) = (first, second) if chart == "I" else (second, first)
        if not (is_section_cell(new_sec) and is_section_cell(old_sec)):
            review.append({"book": book, "page": page, "problem": "section cell isn't a section number", "row": row})
            continue
        new_secs, old_secs = sections(new_sec), sections(old_sec)
        if new_secs is None and old_secs is None:
            review.append({"book": book, "page": page, "problem": "no section number on either side", "row": row})
            continue
        # A blank section cell is a merged cell: it belongs to the row above (BNS 61 -> IPC 120A and 120B).
        if new_secs is None:
            if not above:
                review.append({"book": book, "page": page, "problem": "blank new section on first row", "row": row})
                continue
            new_secs, new_head = above["new_secs"], new_head or above["new_head"]
        if old_secs is None:
            if not above:
                review.append({"book": book, "page": page, "problem": "blank old section on first row", "row": row})
                continue
            old_secs, old_head = above["old_secs"], old_head or above["old_head"]
        text_page = row[4] or (above["text_page"] if above else "")
        above = {"new_secs": new_secs, "new_head": new_head, "old_secs": old_secs, "old_head": old_head, "text_page": text_page}

        for n in new_secs or [None]:
            for o in old_secs or [None]:
                if n is None and o is None:
                    continue
                out.append({"new_act": new_act, "new_sec": n, "new_heading": new_head if n else None,
                            "old_act": old_act, "old_sec": o, "old_heading": old_head if o else None,
                            "kind": "mapped" if n and o else ("added" if n else "omitted"),
                            "source": f"{book} p{page} chart {chart}", "text_page": text_page, "chart": chart})
    return out


def list_pairs(book: str, page: int, table: dict, kind: str, new_act: str, old_act: str, review: list) -> list[dict]:
    out = []
    for row in page_rows(table, 3 if len((table.get("rows") or [[]])[0]) == 3 else 2):
        if is_title(row):
            continue
        sec, head = row[0], row[1] if len(row) > 1 else ""
        if not sec or not sec[0].isdigit():
            review.append({"book": book, "page": page, "problem": "list row without a section number", "row": row})
            continue
        new = kind == "added"
        out.append({"new_act": new_act, "new_sec": sec if new else None, "new_heading": head if new else None,
                    "old_act": old_act, "old_sec": None if new else sec, "old_heading": None if new else head,
                    "kind": kind, "source": f"{book} p{page} list", "text_page": row[2] if len(row) > 2 else "",
                    "chart": None})
    return out


def key(sec: str | None) -> str:
    return re.sub(r"\s+", "", sec or "").upper()


def merge(rows: list[dict]) -> list[dict]:
    """The same pair appears in Chart I and Chart II (and sometimes on a list page): keep one row."""
    merged: dict[tuple, dict] = {}
    for r in rows:
        k = (r["new_act"], key(r["new_sec"]), key(r["old_sec"]))
        if k not in merged:
            merged[k] = {**{f: r[f] for f in ("new_act", "new_sec", "new_heading", "old_act", "old_sec", "old_heading", "kind", "text_page")},
                         "sources": []}
        m = merged[k]
        if r["source"] not in m["sources"]:  # a page the model transcribed twice (headers + rows) counts once
            m["sources"].append(r["source"])
        for f in ("new_heading", "old_heading", "text_page"):
            m[f] = m[f] or r[f]
    return list(merged.values())


def cross_check(rows: list[dict]) -> list[dict]:
    """Chart I and Chart II hold the same mapping in opposite directions; a pair in only one is suspicious."""
    seen = defaultdict(set)
    for r in rows:
        if r["chart"] and r["kind"] == "mapped":
            seen[(r["new_act"], key(r["new_sec"]), key(r["old_sec"]))].add(r["chart"])
    return [{"problem": f"only in chart {''.join(sorted(charts))}", "new": f"{k[0]} {k[1]}", "old": k[2]}
            for k, charts in sorted(seen.items()) if len(charts) == 1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the old <-> new section mapping from the table pages")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"which tables_<model>.jsonl to read (default: {DEFAULT_MODEL})")
    args = parser.parse_args()
    model_slug = re.sub(r"[^a-z0-9]+", "-", args.model.lower())

    rows, review, missing = [], [], []
    for book, charts in CHARTS.items():
        path = OUT_DIR / book / f"tables_{model_slug}.jsonl"
        if not path.exists():
            raise SystemExit(f"not found: {path}. Run old_new_laws_vl.py first.")
        tables = {t["page"]: t for t in map(json.loads, path.open())}
        for pages, new_act, old_act, chart in charts:
            for page in pages:
                if page not in tables:
                    missing.append(f"{book} p{page}")
                    continue
                rows += chart_pairs(book, page, tables[page], new_act, old_act, chart, review)
        for page, (kind, new_act, old_act) in LISTS[book].items():
            if page not in tables:
                missing.append(f"{book} p{page}")
                continue
            rows += list_pairs(book, page, tables[page], kind, new_act, old_act, review)

    mismatches = cross_check(rows)
    mapping = merge(rows)
    with (OUT_DIR / "mapping.jsonl").open("w") as f:
        for m in mapping:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    (OUT_DIR / "mapping_review.json").write_text(json.dumps(
        {"missing_pages": missing, "row_problems": review, "chart_I_vs_II": mismatches}, ensure_ascii=False, indent=2))

    kinds = defaultdict(lambda: defaultdict(int))
    for m in mapping:
        kinds[m["new_act"]][m["kind"]] += 1
    print(f"{len(mapping)} mapping rows -> {OUT_DIR / 'mapping.jsonl'}")
    for act, c in sorted(kinds.items()):
        print(f"  {act}: " + ", ".join(f"{n} {k}" for k, n in sorted(c.items())))
    print(f"review -> {OUT_DIR / 'mapping_review.json'}")
    print(f"  {len(missing)} pages missing: {missing}")
    print(f"  {len(review)} rows the script couldn't use")
    print(f"  {len(mismatches)} pairs found in only one of Chart I / Chart II")


if __name__ == "__main__":
    main()
