# Tasks

What we do next, in order. When something is finished, record it in [session.md](session.md) and remove it here.

## Now
- [ ] **`/ask` (AI mode):** OpenRouter tool calling with two tools:
  - `search_law`: the hybrid search, limited to `in_ai` chunks.
  - `compare_old_new`: `api/services/compare.py`.

  Answers cite sections and book pages.

## Next
- [ ] `/search`: find sections by number ("BNS 103", "Art. 21") and put them first
- [ ] `/search`: old → new lookup ("IPC 302" → BNS 103) from `law_mapping`
- [ ] `/search`: a `type` field on results and a response model, before the frontend starts
- [ ] Supreme Court judgements: AWS dataset → extract text → LLM summary → `[[feed]]` in `sources.toml` → weekly cron
- [ ] Vector (HNSW) index on `source_chunks` once judgements are loaded
- [ ] Frontend

## Decisions needed
- [ ] Confirm that `/search` gets only the old → new lookup, with the comparison text staying AI-only
- [ ] Which judgements: from 1 July 2024 plus a landmark list (suggested), or more?
- [ ] Judgement summaries: LLM-written and labelled as such, and does someone review them?

## Later (nice-to-have)
- Snippets, typo tolerance, filters and pagination in `/search`
- An MCP server for outside AI apps
- `research_and_updates` (once the folder has content)
