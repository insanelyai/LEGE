"""Sync extension sources (comparisons, judgements, updates) into Postgres from ingestion/sources.toml.

    cd backend && uv run python ingestion/sources.py

For every [[source]] in the manifest:
  - unchanged since the last sync (same sha256)  -> skipped
  - new or changed                               -> embedded, then replaced in one transaction
Sources in the database that are no longer in the manifest are deleted, with their chunks and mapping rows.

The law corpus (load.py) is not touched: these tables live in db/sources.sql.
"""
import argparse
import hashlib
import json
import sys
import time
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # backend/, so `settings` imports without PYTHONPATH

import psycopg
from psycopg.types.json import Jsonb

from settings import settings as get_settings
from embedder import Embedder, EmbedError
from load import DB, LOCK_TIMEOUT, embed_all

KINDS = {"comparison", "judgement", "update"}
REQUIRED = ("id", "kind", "title", "in_search", "in_ai")


class ManifestError(ValueError):
    pass


def read_manifest(path: Path, base: Path) -> list[dict]:
    """Parse and check the manifest before anything touches the database."""
    if not path.exists():
        raise ManifestError(f"manifest not found: {path}")
    try:
        entries = tomllib.loads(path.read_text()).get("source", [])
    except tomllib.TOMLDecodeError as e:
        raise ManifestError(f"{path.name} is not valid TOML: {e}") from None
    seen = set()
    for i, e in enumerate(entries, 1):
        where = f"{path.name} source #{i} ({e.get('id', 'no id')})"
        missing = [k for k in REQUIRED if k not in e]
        if missing:
            raise ManifestError(f"{where}: missing {', '.join(missing)}")
        if e["kind"] not in KINDS:
            raise ManifestError(f"{where}: kind must be one of {sorted(KINDS)}")
        if e["id"] in seen:
            raise ManifestError(f"{where}: duplicate id")
        seen.add(e["id"])
        for rel in files_of(e):
            if not (base / rel).exists():
                raise ManifestError(f"{where}: file not found: {base / rel}")
    return entries


def files_of(entry: dict) -> list[str]:
    return list(entry.get("chunks", [])) + ([entry["mapping"]] if entry.get("mapping") else [])


def fingerprint(entry: dict, base: Path, model: str) -> str:
    """Changes when the manifest entry, any of its files, or the embedding model changes."""
    h = hashlib.sha256(json.dumps(entry, sort_keys=True, default=str).encode())
    h.update(model.encode())
    for rel in files_of(entry):
        h.update((base / rel).read_bytes())
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def sync_one(conn: psycopg.Connection, embedder: Embedder, model: str, entry: dict, base: Path, digest: str, log) -> dict:
    sid = entry["id"]
    chunks = [c for rel in entry.get("chunks", []) for c in read_jsonl(base / rel)]
    ids = [f"{sid}/{c['id']}" for c in chunks]
    if len(set(ids)) != len(ids):
        raise ManifestError(f"{sid}: chunk ids are not unique")
    mapping = read_jsonl(base / entry["mapping"]) if entry.get("mapping") else []

    # Embed outside the transaction; vectors already in embedding_cache aren't embedded again.
    texts = [f"{c['heading']}\n{c['body']}" if c.get("heading") else c["body"] for c in chunks]
    vectors, embedded = embed_all(conn, embedder, model, texts, log)

    with conn.transaction(), conn.cursor() as cur:
        cur.execute(f"SET LOCAL lock_timeout = '{LOCK_TIMEOUT}'")
        cur.execute("DELETE FROM sources WHERE id = %s", (sid,))  # cascade: old chunks and mapping rows
        cur.execute(
            """INSERT INTO sources (id, kind, title, date, url, summary, in_search, in_ai, sha256)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (sid, entry["kind"], entry["title"], entry.get("date"), entry.get("url"), entry.get("summary"),
             entry["in_search"], entry["in_ai"], digest))
        cur.executemany(
            """INSERT INTO source_chunks (id, source_id, seq, heading, body, pages, refs, embedding)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s::vector)""",
            [(cid, sid, seq, c.get("heading"), c["body"], Jsonb(c.get("pages")), c.get("refs", []), v)
             for seq, (cid, c, v) in enumerate(zip(ids, chunks, vectors), 1)])
        cur.executemany(
            """INSERT INTO law_mapping (source_id, new_act, new_sec, new_heading, old_act, old_sec, old_heading,
                                        kind, text_page, sources)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            [(sid, m["new_act"], m["new_sec"], m["new_heading"], m["old_act"], m["old_sec"], m["old_heading"],
              m["kind"], m.get("text_page"), Jsonb(m.get("sources", []))) for m in mapping])
    return {"chunks": len(chunks), "embedded": embedded, "mapping": len(mapping)}


def main() -> int:
    s = get_settings()
    base = s.processed_dir
    parser = argparse.ArgumentParser(description="Sync extension sources into Postgres")
    parser.add_argument("--manifest", type=Path, default=base.parent / "sources.toml", help="default: ingestion/sources.toml")
    args = parser.parse_args()

    try:
        entries = read_manifest(args.manifest, base)
    except ManifestError as e:
        print(f"Sync failed: {e}. Nothing was changed.", file=sys.stderr)
        return 1

    embedder = Embedder(s.embed_url, s.embed_model, s.embed_dim)
    failed = 0
    try:
        # autocommit: each `with conn.transaction()` below is its own real transaction,
        # so one failed source doesn't undo the others (or the embedding cache).
        with psycopg.connect(s.database_url, autocommit=True) as conn:
            conn.execute((DB / "cache.sql").read_bytes())
            conn.execute((DB / "sources.sql").read_bytes())
            loaded = dict(conn.execute("SELECT id, sha256 FROM sources").fetchall())

            for e in entries:
                digest = fingerprint(e, base, s.embed_model)
                if loaded.get(e["id"]) == digest:
                    print(f"{e['id']}: unchanged, skipped")
                    continue
                started = time.monotonic()
                try:
                    n = sync_one(conn, embedder, s.embed_model, e, base, digest, print)
                except (EmbedError, ManifestError, KeyError, psycopg.errors.LockNotAvailable) as err:
                    failed += 1
                    print(f"{e['id']}: FAILED, left as it was ({type(err).__name__}: {err})", file=sys.stderr)
                    continue
                action = "updated" if e["id"] in loaded else "added"
                print(f"{e['id']}: {action} in {time.monotonic() - started:.1f} s: {n['chunks']} chunks "
                      f"({n['embedded']} newly embedded, {n['chunks'] - n['embedded']} from the cache), "
                      f"{n['mapping']} mapping rows")

            for sid in sorted(set(loaded) - {e["id"] for e in entries}):
                with conn.transaction():
                    conn.execute("DELETE FROM sources WHERE id = %s", (sid,))
                print(f"{sid}: removed (no longer in {args.manifest.name})")
    except psycopg.OperationalError as e:
        print(f"Sync failed: can't reach Postgres ({e}). Is it running? `docker compose up -d`", file=sys.stderr)
        return 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
