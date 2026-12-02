"""Old <-> new criminal law lookup: what a section became, and what the comparison book says changed.

AI mode calls this as a tool when a question involves IPC/CrPC/IEA or asks what changed in BNS/BNSS/BSA.

    uv run python -m api.services.compare IPC 302
    uv run python -m api.services.compare "CrPC" 41A
"""
import re
import sys

import psycopg
from psycopg.rows import dict_row

from settings import settings as get_settings

# How people write each act -> the short name used in law_mapping, chunks and refs
ACT_NAMES = {
    "IPC": "IPC", "INDIAN PENAL CODE": "IPC",
    "CRPC": "CrPC", "CR.P.C": "CrPC", "CODE OF CRIMINAL PROCEDURE": "CrPC",
    "IEA": "IEA", "EVIDENCE ACT": "IEA", "INDIAN EVIDENCE ACT": "IEA",
    "BNS": "BNS", "BHARATIYA NYAYA SANHITA": "BNS",
    "BNSS": "BNSS", "BHARATIYA NAGARIK SURAKSHA SANHITA": "BNSS",
    "BSA": "BSA", "BHARATIYA SAKSHYA ADHINIYAM": "BSA",
}
OLD_ACTS = {"IPC", "CrPC", "IEA"}
MAX_PAGES = 4        # book pages returned per lookup; each is ~300-500 words
MAX_NEW_SECTIONS = 5  # an old section can split into several new ones

NOT_LISTED = ("{q} is not in the comparison book's charts, which list only provisions that were amended, "
              "added or omitted. Don't guess its new number; look it up by subject instead.")


def normalise(act: str, section: str) -> tuple[str, str]:
    """('Indian Penal Code, 1860', 's. 302') -> ('IPC', '302');  ('bnss', '35(3)') -> ('BNSS', '35')."""
    name = re.sub(r"^THE\s+|[\s,]*(\d{4})?\.?$", "", act.strip().upper())
    if name not in ACT_NAMES:
        raise ValueError(f"unknown act {act!r}; use one of IPC, CrPC, IEA, BNS, BNSS, BSA")
    m = re.search(r"\d+[A-Z]*", section.upper().replace("-", ""))  # 376-DA and 376DA are the same section
    if not m:
        raise ValueError(f"no section number in {section!r}")
    return ACT_NAMES[name], m[0]  # the base section: sub-sections and clauses are covered by it


def mapping_rows(cur, act: str, sec: str) -> list[dict]:
    side = "old" if act in OLD_ACTS else "new"  # one of two fixed strings, safe to put in the SQL
    cur.execute(f"""
        SELECT m.new_act, m.new_sec, m.new_heading, m.old_act, m.old_sec, m.old_heading, m.kind
        FROM law_mapping m JOIN sources s ON s.id = m.source_id
        WHERE s.in_ai AND m.{side}_act = %(act)s
          AND replace(upper(m.{side}_sec), '-', '') ~ %(pattern)s  -- '35' matches 35, 35(3), '35 Proviso'; not 350 or 35A
        ORDER BY m.new_sec, m.old_sec""",
        {"act": act, "pattern": f"^{sec}([^0-9A-Z]|$)"})
    return cur.fetchall()


def base_section(sec: str | None) -> str | None:
    m = re.match(r"\d+[A-Z]*", (sec or "").upper().replace("-", ""))
    return m[0] if m else None


def new_law_text(cur, sections: list[tuple[str, str]]) -> list[dict]:
    """Current text of the new sections, from the law corpus (not the OCR'd book)."""
    out = []
    for act, sec in sections[:MAX_NEW_SECTIONS]:
        cur.execute("""
            SELECT c.citation, c.body AS text
            FROM chunks c
            WHERE c.section_id = %s AND c.in_ai
            ORDER BY (SELECT min(p.seq) FROM provisions p WHERE p.id = ANY(c.provisions))""",
            (f"{act}/s/{sec}",))
        out += cur.fetchall()
    return out


def book_pages(cur, refs: list[str]) -> list[dict]:
    """The book's side-by-side pages for these sections: pages matching more of the refs first, then book order."""
    cur.execute("""
        SELECT c.source_id, c.seq, c.heading, c.body AS text, c.pages, s.title AS source
        FROM source_chunks c JOIN sources s ON s.id = c.source_id
        WHERE s.in_ai AND s.kind = 'comparison' AND c.refs && %(refs)s
        ORDER BY cardinality(ARRAY(SELECT unnest(c.refs) INTERSECT SELECT unnest(%(refs)s::text[]))) DESC, c.seq
        LIMIT %(n)s""",
        {"refs": refs, "n": MAX_PAGES})
    return sorted(cur.fetchall(), key=lambda r: (r["source_id"], r["seq"]))


def compare(conn: psycopg.Connection, act: str, section: str) -> dict:
    """Everything AI mode needs to explain how one section changed between the old and new criminal laws."""
    act, sec = normalise(act, section)
    query = f"{act} {sec}"
    with conn.cursor(row_factory=dict_row) as cur:
        rows = mapping_rows(cur, act, sec)

        mapping = [{
            "new": f"{r['new_act']} {r['new_sec']}" if r["new_sec"] else None, "new_heading": r["new_heading"] or None,
            "old": f"{r['old_act']} {r['old_sec']}" if r["old_sec"] else None, "old_heading": r["old_heading"] or None,
            "change": r["kind"],  # mapped: carried over (often amended) | added: new, no old equivalent | omitted: dropped
        } for r in rows]

        # The new sections to quote, and every section (old and new) whose book pages to fetch
        new_secs = list(dict.fromkeys(
            (r["new_act"], base_section(r["new_sec"])) for r in rows if base_section(r["new_sec"])))
        if act not in OLD_ACTS and (act, sec) not in new_secs:
            new_secs.insert(0, (act, sec))
        refs = list(dict.fromkeys([query] + [f"{a} {s}" for a, s in new_secs] +
                                  [f"{r['old_act']} {base_section(r['old_sec'])}" for r in rows if base_section(r["old_sec"])]))

        pages = book_pages(cur, refs)
        result = {
            "query": query,
            "mapping": mapping,
            "new_law": new_law_text(cur, new_secs),
            "book_pages": [{"heading": p["heading"], "text": p["text"], "pdf_page": p["pages"]["pdf"][0]}
                           for p in pages],
            "source": pages[0]["source"] if pages else None,
        }
    if not mapping:
        result["note"] = NOT_LISTED.format(q=query)
    return result


if __name__ == "__main__":
    import json
    if len(sys.argv) == 2:   # "IPC 302" as one argument
        sys.argv[1:] = sys.argv[1].split(maxsplit=1)
    with psycopg.connect(get_settings().database_url) as conn:
        r = compare(conn, sys.argv[1], sys.argv[2])
    for p in r["book_pages"]:
        p["text"] = p["text"][:120].replace("\n", " ") + " …"
    for t in r["new_law"]:
        t["text"] = t["text"][:80].replace("\n", " ") + " …"
    print(json.dumps(r, ensure_ascii=False, indent=2))
