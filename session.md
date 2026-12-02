9

# Session log

What each working session did. At the end of every session, add a new entry **at the top**: what was built, what was decided, and anything left half-done. What comes next lives in [task.md](task.md).

---

## 2026-11-25 → 2026-12-01: search, the old vs new law books, the comparison lookup

### Built

- **`/search`** (`backend/main.py`, `backend/api/services/search.py`)
  - Hybrid search: bge-m3 vectors (Ollama) plus Postgres keyword search (`websearch_to_tsquery`). The two rankings are merged with RRF (k = 60, 50 candidates from each side).
  - Input checks: the query must be 1–500 characters and `limit` 1–50. Uses a psycopg connection pool. Returns a 503 when Ollama or Postgres is down.
- **One git repo at the root**, with a root `.gitignore`: PDFs, processed `.json`/`.jsonl`, `.env`, and failed vision-model replies.
- **Extension sources:** a way to add and remove extra documents over time.
  - `ingestion/sources.toml`: the list of sources.
  - `backend/ingestion/sources.py`: the sync. It skips unchanged sources (sha256), replaces changed ones, deletes removed ones, and reuses cached embeddings.
  - `backend/db/sources.sql`: the `sources`, `source_chunks` (with `refs`) and `law_mapping` tables. Kept separate from `corpus.sql`, so reloading the law corpus doesn't wipe them.
- **Old vs new laws:** the Allahabad High Court Ready Reckoner, 2 volumes. Scripts are in `backend/ingestion/processing_scripts/`.
  - `old_new_laws.py`: tesseract OCR, splitting the pages into new-law and old-law columns along the ruled line. Vol. I has 251 pages, Vol. II 236.
  - `old_new_laws_vl.py`: the 55 chart and list pages, read by `qwen/qwen3-vl-30b-a3b-instruct` on OpenRouter (about $0.04). Repairs replies with missing closing brackets.
  - `old_new_laws_map.py`: 544 old ↔ new section pairs. It cross-checks Chart I against Chart II and writes problems to `mapping_review.json`.
  - `old_new_laws_chunks.py`: 350 page chunks, each with `refs` (the sections on that page).
  - Loaded into Postgres as one source: 350 chunks and 544 mapping rows. AI-only (`in_search = false`).
- **Comparison lookup** (`backend/api/services/compare.py`): `compare(conn, act, section)` returns the old ↔ new pair, the current new-law text from the corpus, and up to 4 of the book's pages. This is the tool AI mode will call.

### Decided

- The comparison text is AI-only; the AI reaches it through a tool. `/search` will only get the old → new number lookup (still to confirm).
- AI mode will use OpenRouter tool calling, not an MCP server. An MCP server is a later nice-to-have.
- No LangChain: generic text splitters lose section citations, and our search depends on our own tables.
- Supreme Court judgements come after AI mode: the AWS open dataset (CC-BY-4.0), one `[[feed]]` entry in the manifest, and a weekly cron job.

### Known issues

- **Searching by section number doesn't work.** "BNS 103" doesn't return BNS 103, because the keyword index never contains the abbreviation "BNS".
- **The comparison book only covers changed sections** (amended, added or omitted). IPC 498A, for example, isn't in it.
- **3 of 409 mapped pairs have no book page**, because OCR missed their section numbers.
- **What's left in `mapping_review.json`:**
  - Vol. I page 16 couldn't be cut back into rows (one row of 61 cells). Its 12 pairs are already in the mapping from Chart I.
  - BNS 65 ← IPC 376AB and BNS 70 ← IPC 376DA each appear in only one chart.

### Run

```
docker compose up -d                                              # Postgres
cd backend && uv run fastapi dev main.py                          # API: /search
cd backend && uv run python ingestion/sources.py                  # sync extension sources
cd backend && uv run python -m api.services.compare IPC 302       # try the comparison lookup
```

---

## Before 2026-11-25: law corpus (first commit)

- Ingested the Constitution, BNS, BNSS, BSA and the Legal Services Authorities Act into provisions and chunks (`ingestion/processed/*/review.md` shows each run).
- Embedded with bge-m3 and loaded into Postgres by `backend/ingestion/load.py` (`db/corpus.sql`, `db/cache.sql`).
