import sys
import time
import json
import hashlib
from pathlib import Path
from dataclasses import dataclass
from collections.abc import Callable

import psycopg
from psycopg import sql
from psycopg.abc import Query
from psycopg.types.json import Jsonb

from settings import settings as get_settings
from embedder import Embedder, EmbedError, to_pg
import corpus

DB = Path(__file__).resolve().parents[1] / "db"
EMBED_GROUP = 128
LOCK_TIMEOUT = "30s"

Log = Callable[[str], None]


class LoadError(RuntimeError):
    pass


@dataclass
class Run:
    doc: str
    run: str
    document: dict
    provisions: list[dict]
    amendments: list[dict]
    chunks: list[dict]
    digest: str


def read_run(processed: Path, doc: str, run: str) -> Run:
    root = processed / run
    report_path = root / "report.json"

    if not report_path.exists():
        raise LoadError(f"{root}: no report.json. Run ingestion first")

    report = json.loads(report_path.read_text())
    if report.get("passed") is not True:
        raise LoadError(
            f"{root}: the ingestion gate failed (report.json). Fix the ingestion before loading.")

    digest = hashlib.sha256()

    rows: dict[str, list[dict]] = {}

    for name in ("provisions", "amendments", "chunks"):
        data = (root / f"{name}.jsonl").read_bytes()
        digest.update(f"{name}\n".encode())
        digest.update(data)
        rows[name] = [json.loads(line)
                      for line in data.splitlines() if line.strip()]
    documents = [p for p in rows["provisions"] if p["kind"] == "document"]

    if (len(documents)) != 1 or documents[0]["doc"] != doc:
        raise LoadError(
            f"{root}: expected exactly one document row, for {doc}")
    if documents[0]["source_sha256"] != report["source"]["sha256"]:
        raise LoadError(
            f"{root}: provisions.jsonl and report.json name different source PDFs")

    return Run(
        doc, run, documents[0], rows["provisions"], rows["amendments"], rows["chunks"], digest.hexdigest()
    )


def sections(provisions: list[dict]) -> dict[str, dict | None]:
    by_id = {p["id"]: p for p in provisions}

    out: dict[str, dict | None] = {}

    for p in provisions:
        q: dict | None = p

        while q is not None and q["kind"] not in corpus.SECTION_KINDS:
            q = by_id.get(q["parent"]) if q["parent"] else None
        out[p["id"]] = q

    return out


def chunk_rows(run: Run, section_of: dict[str, dict | None]) -> list[dict]:
    status = {p["id"]: p["status"] for p in run.provisions}

    rows = []

    for c in run.chunks:
        missing = [p for p in c["provisions"] if p not in status]
        if missing:
            raise LoadError(
                f"{c['id']}: covers provisions that don't exist: {missing}")

        not_law = [p for p in c["provisions"] if status[p] != "in_force"]
        if not_law:
            raise LoadError(
                f"{c["id"]}: covers provisions that aren't in force: {not_law}")

        prefix = c["breadcrumb"] + "\n\n"
        if not c["text"].startswith(prefix):
            raise LoadError(
                f"{c["id"]}: text doesn't start with its breadcrumb")

        first = c["provisions"][0]
        section = section_of[first]

        rows.append({
            **c,
            "doc": run.doc,
            "body": c["text"][len(prefix):],
            "section_id": section["id"] if section else first,
            "in_ai": corpus.in_ai(run.doc, section)
        })
    return rows


def embed_all(conn: psycopg.Connection, embedder: Embedder, model: str, texts: list[str], log: Log) -> tuple[list[str], int]:
    keys = [hashlib.sha256(t.encode()).hexdigest() for t in texts]

    cached: dict[str, str] = dict(conn.execute(
        "SELECT text_sha256, embedding::text FROM embedding_cache WHERE model = %s AND text_sha256 = ANY(%s)",
        (model, sorted(set(keys)))
    ).fetchall())

    todo = sorted({k: t for k, t in zip(keys, texts)
                  if not k in cached}.items())

    started = time.monotonic()
    if todo:
        log(f"embedding {len(todo)} chunks with {model} ({len(set(keys)) - len(todo)} cached)")

    for i in range(0, len(todo), EMBED_GROUP):
        group = todo[i: i + EMBED_GROUP]
        vectors = [to_pg(v) for v in embedder.embed([t for _, t in group])]

        with conn.transaction(), conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO embedding_cache (text_sha256, model, embedding) VALUES (%s, %s, %s::vector) ON CONFLICT DO NOTHING",
                [(k, model, v) for (k, _), v in zip(group, vectors)]
            )

            cached.update((k, v) for (k, _), v in zip(group, vectors))
            done = min(i + EMBED_GROUP, len(todo))

            log(f"  {done}/{len(todo)} ({done / max(time.monotonic() - started, 1e-9):.0f} a second)")
    return [cached[k] for k in keys], len(todo)


def load(database_url: str, processed: Path, runs: dict[str, str], embedder: Embedder, model: str, log: Log = print) -> dict:
    loaded = [read_run(processed, doc, run) for doc, run in runs.items()]
    rows = []

    for r in loaded:
        rows += chunk_rows(r, sections(r.provisions))
    version = hashlib.sha256(
        "".join(f"{r.doc}:{r.digest}\n" for r in loaded).encode()
    ).hexdigest()[:12]

    with psycopg.connect(database_url) as conn:
        conn.execute((DB / "cache.sql").read_bytes())
        vectors, embedded = embed_all(conn, embedder, model, [
                                      c["text"] for c in rows], log)

        with conn.transaction(), conn.cursor() as cur:
            cur.execute(f"SET LOCAL lock_timeout = '{LOCK_TIMEOUT}'")
            cur.execute((DB / "corpus.sql").read_bytes())
            for r in loaded:
                _insert_run(cur, r)
            cur.executemany(
                """
                INSERT INTO chunks (id, doc, citation, provisions, section_id, breadcrumb, body, text, pages, as_of, in_force_from, in_ai, embedding)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
                """,
                [(c["id"], c["doc"], c["citation"], c["provisions"], c["section_id"], c["breadcrumb"], c["body"], c["text"], Jsonb(
                    c["pages"]), c["as_of"], c["in_force_from"], c["in_ai"], v) for c, v in zip(rows, vectors)]
            )
            counts = _check_counts(cur, loaded, rows)
    counts.update(version=version, embedded=embedded,
                  cached=len(rows) - embedded)
    return counts


def _insert_run(cur: psycopg.Cursor, r: Run) -> None:
    d = r.document
    cur.execute(
        "INSERT INTO documents (doc, title, as_of, source_sha256, run) VALUES (%s, %s, %s, %s, %s)",
        (r.doc, d["heading"], d["as_of"], d["source_sha256"], r.run)
    )
    section_id = {k: s["id"] if s else None for k,
                  s in sections(r.provisions).items()}
    cur.executemany(
        """INSERT INTO provisions (id, doc, kind, parent, seq, number, heading, citation, citation_key, section_id,
                                   path, text, text_marked, status, markers, footnotes, pending_notes, pages, as_of,
                                   in_force_from)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        [(p["id"], r.doc, p["kind"], p["parent"], p["seq"], p["number"], p["heading"], p["citation"],
          corpus.citation_key(p["citation"]) if p["citation"] else None,
          section_id[p["id"]],
          Jsonb(p["path"]), p["text"], p["text_marked"], p["status"], Jsonb(
              p["markers"]), p["footnotes"],
          Jsonb(p["pending_notes"]), Jsonb(p["pages"]), p["as_of"], p["in_force_from"])
         for p in r.provisions],
    )
    cur.executemany(
        "INSERT INTO amendments (id, doc, provisions, data) VALUES (%s, %s, %s, %s)",
        [(a["id"], r.doc, a["provisions"], Jsonb(a)) for a in r.amendments],
    )


def _check_counts(cur: psycopg.Cursor, loaded: list[Run], rows: list[dict]) -> dict:
    expected = {
        "documents": len(loaded),
        "provisions": sum(len(r.provisions) for r in loaded),
        "amendments": sum(len(r.amendments) for r in loaded),
        "chunks": len(rows)
    }
    counts = {}
    for table, want in expected.items():
        got = _count(cur, sql.SQL(
            "SELECT count(*) FROM {}").format(sql.Identifier(table)))
        if got != want:
            raise LoadError(
                f"{table}: loaded {got} rows, the files have {want}"
            )
        counts[table] = got

    counts["chunks_in_ai"] = _count(
        cur, "SELECT count(*) FROM chunks WHERE in_ai")
    counts["per_doc"] = dict(cur.execute(
        "SELECT doc, count(*) FROM chunks GROUP BY doc"
    ).fetchall())
    return counts


def _count(cur: psycopg.Cursor, query: Query) -> int:
    row = cur.execute(query).fetchone()
    assert row is not None  # count(*) always returns exactly one row
    return row[0]


def main() -> int:
    s = get_settings()
    embedder = Embedder(s.embed_url, s.embed_model, s.embed_dim)

    started = time.monotonic()

    try:
        counts = load(s.database_url, s.processed_dir,
                      corpus.RUNS, embedder, s.embed_model)
    except (LoadError, EmbedError) as e:
        print(f"Load failed: {e}", file=sys.stderr)
        return 1
    except psycopg.errors.LockNotAvailable:
        print(f"Load failed: another session kept the corpus tables busy for {LOCK_TIMEOUT}. Nothing was changed; "
              f"stop it (or wait for it) and load again", file=sys.stderr)
        return 1
    except psycopg.OperationalError as e:
        print(
            f"load failed: can't reach Postgres ({e}). Is it running? `docker compose up -d`", file=sys.stderr
        )
        return 1
    print(
        f"corpus {counts['version']} loaded in {time.monotonic() - started:.1f} s")
    print(
        f"  documents {counts['documents']}, provisions {counts['provisions']}, amendments {counts['amendments']}")
    print(f"  chunks {counts['chunks']} ({counts['chunks_in_ai']} in AI mode; "
          f"{counts['embedded']} newly embedded, {counts['cached']} from the cache)")
    print("  chunks per document: " +
          ", ".join(f"{d} {n}" for d, n in counts["per_doc"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())


# Claude explaination for the three errors that we got go _check_counts() queries
# Pylance now shows no errors in load.py. Here's what was causing each one and what I changed.

# 1. _insert_run: "Object of type None is not subscriptable"
# section_of[...] can hold None. You checked if section_of[p["id"]], but Pylance only narrows plain variable names, not dictionary lookups, so it still thought the value could be None. I now build the section ids up front:
# section_id = {k: s["id"] if s else None for k, s in sections(r.provisions).items()}
# Then the insert uses section_id[p["id"]]. The behaviour is the same.

# 2. _check_counts: execute(f"SELECT count(*) FROM {table}")
# This is the same psycopg rule as on line 166: it won't accept a query built from a runtime string, and table is one. Table names can't be passed as %s parameters, so the psycopg way is to compose the query:
# sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table))

# 3. _check_counts: .fetchone()[0] may be None
# fetchone() returns None when there are no rows. count(*) always returns one row, but Pylance can't know that. I added a small _count() helper that asserts the row exists and returns the number.

# 4. _check_counts: "must return value on all code paths"
# This one was a real bug. return counts was indented inside the for loop, so the function returned after checking only documents. provisions, amendments and chunks were never checked, and main() would have crashed with a KeyError on counts['provisions']. I moved the last three statements out of the loop.

# While rewriting _check_counts I also fixed two typos there: the table name chinks → chunks, and the key chunk_in_ai → chunks_in_ai, which is the name main() reads.

# Bugs Pylance can't see. I haven't touched these, but each one will make the load fail:
# - sections(), line 77: p[id] uses Python's built-in id function as the key, so it raises a KeyError immediately. It should be p["id"].
# - Chunk insert in load(), around line 179: this doesn't match db/corpus.sql.
#   - It inserts into corpus, which is the one-row version table; chunks belong in chunks.
#   - budy should be body, and embeddings should be embedding.
#   - There are 13 columns but 14 placeholders plus a trailing comma. It should be 12 %s followed by %s::vector.
# - db/corpus.sql won't parse:
#   - There's a stray comma in documents,CASCADE.
#   - CREATE TABLE corpus (...) is missing its closing ;.
#   - run text NOT NULL, has a trailing comma.
#   - UNQIUE should be UNIQUE.
# - Smaller typos: {done}t/ on line 153, dokcer, and a missing space in "changed;stop".

# Also, nothing writes the corpus row (version and embed_model) yet. That may just be for later.
