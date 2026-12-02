"""Transcribe the table pages of the comparison books with a vision model on OpenRouter.

Tesseract handles the two-column text pages (old_new_laws.py). The section-mapping
charts and the added/omitted lists are tables where every section number must be
exact, so those pages go to a vision model instead.

    export OPENROUTER_API_KEY=...
    uv run python ingestion/processing_scripts/old_new_laws_vl.py --pages 12      # try one page
    uv run python ingestion/processing_scripts/old_new_laws_vl.py                 # all table pages
"""
import argparse
import base64
import io
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import httpx
from PIL import Image, ImageOps

from old_new_laws import OUT_DIR, SOURCE_DIR, done_pages, page_range, render_page, slug

API_URL = os.environ.get("OPENROUTER_URL", "https://openrouter.ai/api/v1")
DEFAULT_MODEL = os.environ.get("VL_MODEL", "qwen/qwen3-vl-30b-a3b-instruct")
LONG_EDGE = 2000  # px; big enough for small print, small enough that providers don't shrink it much

# Which pages hold tables, per book. "index" (subject-wise index) is optional: --kinds chart,list,index
TABLE_PAGES = {
    "comparision-for-new-law-24-v1": {
        "chart": [*range(6, 26)],
        "list": [36, 37, 38],
        "index": [*range(26, 36)],
    },
    "comparision-for-new-law-24-v2": {
        "chart": [*range(4, 24), *range(159, 167)],
        "list": [35, 36, 172, 173],
        "index": [*range(24, 35), *range(167, 172)],
    },
}

PROMPT = """This is a page from an Indian law reference book comparing the old criminal laws \
(IPC, CrPC, Indian Evidence Act) with the new ones (BNS, BNSS, BSA).

Transcribe the table on this page exactly, as JSON:

{"title": "<text printed above the table, or null>",
 "headers": ["<one name per column; join stacked headers with ' / ', e.g. 'Bharatiya Nagarik Suraksha Sanhita, 2023 / Sec.'>"],
 "rows": [["<one string per column, in the same order as headers>"]]}

Rules:
- Copy text exactly as printed. Do not fix spelling, expand abbreviations or reword anything.
- Section numbers must be exactly as printed, e.g. "265B", "2(1)(a)", "438(1-A)".
- One array per printed row. A cell that wraps over several lines is still one cell: join its lines with a space.
- Use null for an empty cell, and "-" where the cell shows a dash.
- If a cell cannot be read, write "[?]". Never guess.
- Do not add rows that are not on the page. Leave out the page number and anything outside the table.
- If the table has no header row on this page (it continues from the previous page), use an empty headers list.

Return only the JSON."""


def page_image(pdf: Path, page: int) -> bytes:
    """Render the page, trim the white margins, scale it down and return PNG bytes."""
    img = render_page(pdf, page)
    box = ImageOps.invert(img.convert("L")).getbbox()  # bounding box of everything that isn't white paper
    if box:
        img = img.crop(box)
    img.thumbnail((LONG_EDGE, LONG_EDGE))
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def close_brackets(s: str) -> str:
    """Add the closing brackets a reply forgot: '{"rows": [["a"]}' -> '{"rows": [["a"]]}'.
    Only adds brackets, never removes text; anything inside strings is left alone."""
    out, stack, in_str, escaped = [], [], False, False
    for ch in s:
        if in_str:
            if escaped:
                escaped = False      # this character is escaped, e.g. the quote in \"
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in "[{":
            stack.append("]" if ch == "[" else "}")
        elif ch in "]}":
            while stack and stack[-1] != ch and ch in stack:  # a closer was skipped: add it
                out.append(stack.pop())
            if stack and stack[-1] == ch:
                stack.pop()
        out.append(ch)
    return "".join(out + stack[::-1])


def parse_json(text: str) -> tuple[dict, bool]:
    """Models sometimes wrap JSON in ```json fences or add a sentence; keep just the object.
    Returns (table, repaired): repaired is True when missing brackets had to be added."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("no JSON object in the reply")
    raw = text[start:end + 1]
    try:
        return json.loads(raw), False
    except json.JSONDecodeError:
        return json.loads(close_brackets(raw)), True  # still broken: raises, and the raw reply is saved


def ask(client: httpx.Client, model: str, png: bytes) -> tuple[str, dict]:
    """Send one page image; return the model's raw reply text and the token usage."""
    body = {
        "model": model,
        "temperature": 0,
        "max_tokens": 8000,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": PROMPT},
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(png).decode()}},
            ],
        }],
    }
    for attempt in range(1, 4):
        r = client.post(f"{API_URL}/chat/completions", json=body)
        if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
            time.sleep(5 * attempt)  # rate limited or provider hiccup: wait and retry
            continue
        r.raise_for_status()
        reply = r.json()
        if "choices" not in reply:  # OpenRouter reports some provider errors inside a 200 response
            raise RuntimeError(f"OpenRouter error: {reply.get('error', reply)}")
        choice = reply["choices"][0]
        text = choice["message"]["content"] or ""
        if choice.get("finish_reason") == "length":  # hit max_tokens: the JSON is cut off
            text += "\n[reply cut off at max_tokens]"
        return text, reply.get("usage", {})
    raise RuntimeError("unreachable")


def check(table: dict) -> list[str]:
    """Cheap shape checks; the content checks against the database come later."""
    warnings = []
    headers, rows = table.get("headers") or [], table.get("rows") or []
    if not rows:
        warnings.append("no rows")
    if headers:
        bad = [i for i, row in enumerate(rows) if len(row) != len(headers)]
        if bad:
            warnings.append(f"{len(bad)} rows don't have {len(headers)} cells (rows {bad[:5]})")
    unreadable = sum(str(cell).count("[?]") for row in rows for cell in row)
    if unreadable:
        warnings.append(f"{unreadable} unreadable cells")
    return warnings


def process(pdf: Path, model: str, kinds: list[str], pages: range | None, workers: int) -> None:
    book = slug(pdf)
    if book not in TABLE_PAGES:
        print(f"{pdf.name}: no table pages listed in TABLE_PAGES, skipping")
        return
    wanted = {p: kind for kind in kinds for p in TABLE_PAGES[book].get(kind, [])}
    if pages:
        wanted = {p: k for p, k in wanted.items() if p in pages}

    out = OUT_DIR / book / f"tables_{re.sub(r'[^a-z0-9]+', '-', model.lower())}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    skip = done_pages(out)
    todo = sorted(p for p in wanted if p not in skip)
    print(f"{pdf.name}: {len(todo)} table pages to do, {len(skip)} already done, model {model} -> {out}")

    key = os.environ.get("OPENROUTER_API_KEY")
    if todo and not key:
        raise SystemExit("OPENROUTER_API_KEY is not set. Run: export OPENROUTER_API_KEY=sk-or-...")

    def one(page: int) -> dict:
        text, usage = ask(client, model, page_image(pdf, page))
        try:
            table, repaired = parse_json(text)
        except ValueError as e:  # json.JSONDecodeError is a ValueError too
            raw = out.parent / "failed" / f"{out.stem}_p{page}.txt"
            raw.parent.mkdir(exist_ok=True)
            raw.write_text(text)
            raise ValueError(f"{e} (raw reply saved to {raw})") from None
        warnings = check(table) + (["missing brackets added to the reply"] if repaired else [])
        return {"page": page, "kind": wanted[page], "model": model,
                "title": table.get("title"), "headers": table.get("headers") or [],
                "rows": table.get("rows") or [], "warnings": warnings, "usage": usage}

    failed = []
    with httpx.Client(timeout=300, headers={"Authorization": f"Bearer {key}"}) as client, \
            ThreadPoolExecutor(workers) as pool, out.open("a") as f:
        futures = {pool.submit(one, p): p for p in todo}
        for n, fut in enumerate(as_completed(futures), 1):
            page = futures[fut]
            try:
                row = fut.result()
            except Exception as e:  # one bad page shouldn't stop the others; a re-run retries it
                failed.append(page)
                print(f"  page {page:>3} FAILED: {e}")
                continue
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            u = row["usage"]
            note = f"  ! {'; '.join(row['warnings'])}" if row["warnings"] else ""
            print(f"  page {page:>3} {row['kind']:<5} {len(row['rows']):>3} rows  "
                  f"{u.get('prompt_tokens', '?')}+{u.get('completion_tokens', '?')} tokens  {n}/{len(todo)}{note}")
    if failed:
        print(f"{len(failed)} pages failed: {sorted(failed)}. Run the same command again to retry them.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcribe the comparison books' table pages with a vision model")
    parser.add_argument("files", nargs="*", help="PDF names in ingestion/data/old_vs_new_laws (default: all)")
    parser.add_argument("--pages", type=page_range, help="only these pages, e.g. 6-8")
    parser.add_argument("--kinds", default="chart,list", help="which table pages: chart,list,index (default: chart,list)")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"OpenRouter model id (default: {DEFAULT_MODEL})")
    parser.add_argument("--workers", type=int, default=4, help="pages sent at the same time (default: 4)")
    args = parser.parse_args()

    pdfs = [SOURCE_DIR / f for f in args.files] or sorted(SOURCE_DIR.glob("*.pdf"))
    for pdf in pdfs:
        if not pdf.exists():
            raise SystemExit(f"not found: {pdf}")
        process(pdf, args.model, args.kinds.split(","), args.pages, args.workers)


if __name__ == "__main__":
    main()
